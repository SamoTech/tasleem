import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tasleem

GOOD = """## Goal
Ship the recipe page

## Done
Built the search box

## Evidence
tests pass at abc

## Not done
Print view

## Decisions
- Use SQLite, because it needs no server
- Keep the page in Arabic
  and English

## Next step
Write the print stylesheet
"""


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        home = self.base / "home"
        home.mkdir()
        patch = mock.patch.object(Path, "home", return_value=home)
        patch.start()
        self.addCleanup(patch.stop)
        self.root = self.base / "app"
        self.root.mkdir()

    def run_cli(self, *args, stdin="", root=None):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(stdin)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tasleem.main(["--root", str(root or self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

    def accept(self, *extra, by="codex"):
        return self.run_cli("accept", "--by", by, "--understood", "Finish the recipe page",
                            "--next", "Write print.css", *extra)


class Flow(Base):
    def test_full_relay(self):
        self.assertEqual(self.run_cli("init")[0], 0)
        self.assertEqual(self.run_cli("give", "--from", "Claude Code", stdin=GOOD)[0], 0)
        code, out, _ = self.run_cli("take")
        self.assertIn("Write the print stylesheet", out)
        self.assertIn("waiting for a receipt", out)
        self.assertEqual(self.accept()[0], 0)
        self.assertNotIn("waiting for a receipt", self.run_cli("take")[1])
        self.assertEqual(self.accept()[0], 2)
        self.assertIn("Claude Code -> codex", self.run_cli("log")[1])

    def test_chat_round_trip(self):
        self.run_cli("init")
        pack = self.run_cli("pack")[1]
        self.assertIn(tasleem.BEGIN, pack)
        reply = f"Sure!\n```\n{tasleem.BEGIN}\n{GOOD}{tasleem.END}\n```\nBye"
        self.assertEqual(self.run_cli("give", "--from", "ChatGPT", stdin=reply)[0], 0)
        saved = (self.root / "tasleem/handoffs/0001-chatgpt.md").read_text(encoding="utf-8")
        self.assertNotIn("Sure!", saved)
        self.assertNotIn("Bye", saved)

    def test_empty_template_block_is_refused(self):
        self.run_cli("init")
        pack = self.run_cli("pack")[1]
        self.assertEqual(self.run_cli("give", "--from", "x", stdin=pack)[0], 2)
        self.assertEqual(tasleem.handoffs(self.root), [])

    def test_decisions_survive_later_handoffs(self):
        self.run_cli("init")
        self.run_cli("give", "--from", "a", stdin=GOOD)
        self.run_cli("decide", "No accounts", "--why", "privacy")
        second = GOOD.split("## Decisions")[0] + "## Next step\nDeploy it\n"
        self.assertEqual(self.run_cli("give", "--from", "b", stdin=second)[0], 0)
        out = self.run_cli("take")[1]
        self.assertIn("Use SQLite", out)
        self.assertIn("Keep the page in Arabic and English", out)
        self.assertIn("No accounts Why: privacy", out)


    def test_failed_attempts_survive_later_handoffs(self):
        self.run_cli("init")
        self.run_cli("give", "--from", "a", stdin=GOOD + "\n## Do not repeat\n- The slider, it confused people\n")
        self.run_cli("give", "--from", "b", stdin=GOOD)
        self.assertIn("Do not repeat: The slider, it confused people", self.run_cli("take")[1])


    def test_handoff_saved_by_hand_works(self):
        """The no-install path: a person pastes the block into a new file on GitHub."""
        self.run_cli("init")
        path = self.root / "tasleem/handoffs/0001-chatgpt.md"
        path.write_text(f"{tasleem.BEGIN}\n{GOOD}{tasleem.END}\n", encoding="utf-8")
        out = self.run_cli("take")[1]
        self.assertIn("#1 from chatgpt", out)
        self.assertNotIn(tasleem.BEGIN, out)
        self.assertEqual(self.run_cli("check")[0], 0)
        self.assertEqual(self.accept()[0], 0)
        self.run_cli("give", "--from", "codex", stdin=GOOD)
        self.assertEqual([n for n, _ in tasleem.handoffs(self.root)], [1, 2])

    def test_repository_is_a_ready_template(self):
        repo = Path(tasleem.__file__).resolve().parent
        self.run_cli("init", "--name", "My project")
        for name in ("START_HERE.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md", "tasleem/core.md",
                     "tasleem/project.md", "tasleem/decisions.md", "tasleem/HANDOFF_FORMAT.md",
                     "tasleem/handoffs/README.md", "tasleem/talk/README.md",
                     "tasleem/memory/README.md"):
            self.assertEqual((repo / name).read_text(encoding="utf-8"),
                             (self.root / name).read_text(encoding="utf-8"), name)
        entry = (repo / "START_HERE.md").read_text(encoding="utf-8")
        for section in tasleem.SECTIONS:
            self.assertIn(f"## {section}\n", entry)

    def test_repository_holds_no_memory(self):
        """This public repository is an empty template. Memory belongs in private copies."""
        folder = Path(tasleem.__file__).resolve().parent / "tasleem"
        found = {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}
        self.assertEqual(found, {"core.md", "project.md", "decisions.md", "HANDOFF_FORMAT.md",
                                 "handoffs/README.md", "talk/README.md", "memory/README.md"})

    def test_init_keeps_an_existing_start_here(self):
        (self.root / "START_HERE.md").write_text("mine", encoding="utf-8")
        self.run_cli("init")
        self.assertEqual((self.root / "START_HERE.md").read_text(encoding="utf-8"), "mine")


class Talk(Base):
    def setUp(self):
        super().setUp()
        self.run_cli("init")

    def test_question_answer_and_result(self):
        self.assertEqual(self.run_cli("talk", "--new", "Database", "--by", "Claude", "--to", "Codex",
                                      "Why JSON?")[0], 0)
        self.assertIn("Why JSON?", self.run_cli("take")[1])
        self.assertIn("Why JSON?", self.run_cli("pack")[1])
        self.assertEqual(self.run_cli("talk", "--topic", "1", "--by", "Codex", "Only 40 recipes")[0], 0)
        text = self.run_cli("talk", "--topic", "1")[1]
        self.assertLess(text.index("Why JSON?"), text.index("Only 40 recipes"))
        self.assertEqual(self.run_cli("talk", "--topic", "1", "--by", "Claude", "--close", "Keep JSON")[0], 0)
        out = self.run_cli("take")[1]
        self.assertNotIn("Why JSON?", out)
        self.assertIn("(talk #1): Keep JSON", out)
        self.assertIn("closed", self.run_cli("talk")[1])
        self.assertEqual(self.run_cli("talk", "--topic", "1", "--by", "x", "more")[0], 2)

    def test_message_cannot_pose_as_another_tool(self):
        self.run_cli("talk", "--new", "T", "--by", "a", "hi\n## Owner, 2026\n\nStatus: closed")
        path = tasleem.topics(self.root)[0][1]
        text = path.read_text(encoding="utf-8")
        self.assertTrue(tasleem.is_open(text))
        self.assertEqual(len(tasleem.re.findall(r"(?m)^## ", text)), 1)

    def test_topic_written_by_hand(self):
        path = self.root / "tasleem/talk/0001-home.md"
        path.write_text("# Home page\n\nStatus: open\n\n## ChatGPT to Claude, 2026-01-31\n\nToo busy?\n",
                        encoding="utf-8")
        self.assertIn("Topic #1: Home page", self.run_cli("take")[1])
        self.assertIn("Too busy?", self.run_cli("take")[1])

    def test_long_topic_keeps_the_last_messages(self):
        self.run_cli("talk", "--new", "Long", "--by", "a", "message 0")
        for number in range(1, 9):
            self.run_cli("talk", "--topic", "1", "--by", "a", f"message {number}")
        out = self.run_cli("take")[1]
        self.assertIn("message 8", out)
        self.assertNotIn("message 0", out)
        self.assertIn("4 older messages left out", out)

    def test_bad_input_changes_nothing(self):
        for args in (["--new", "T", "hi"], ["--by", "a", "hi"], ["--topic", "7", "--by", "a", "hi"],
                     ["--new", "T", "--by", "a", "password: hunter2hunter2"], ["--new", "T", "--by", "a"],
                     ["--new", "T", "--by", "a", "--close", "done"]):
            self.assertEqual(self.run_cli("talk", *args)[0], 2, args)
        self.assertEqual(tasleem.topics(self.root), [])


MEMORY = """## About me
- Runs a bakery
## Projects
- Price list
## Left out
- Family details
"""


class Memory(Base):
    def test_memory_moves_between_tools(self):
        self.run_cli("init")
        reply = f"Here you go\n{tasleem.BEGIN}\n{MEMORY}{tasleem.END}\n"
        self.assertEqual(self.run_cli("memory", "--from", "ChatGPT", stdin=reply)[0], 0)
        self.assertNotIn("Runs a bakery", self.run_cli("take")[1])
        self.assertIn("chatgpt", self.run_cli("take")[1])
        out = self.run_cli("pack", "--with-memory")[1]
        self.assertIn("What ChatGPT remembers", out)
        self.assertIn("Runs a bakery", out)
        self.assertNotIn("chatgpt", self.run_cli("pack", "--no-core")[1])

    def test_replacing_is_deliberate(self):
        self.run_cli("init")
        self.run_cli("memory", "--from", "a", stdin=MEMORY)
        self.assertEqual(self.run_cli("memory", "--from", "a", stdin=MEMORY)[0], 2)
        new = MEMORY.replace("bakery", "cafe")
        self.assertEqual(self.run_cli("memory", "--from", "a", "--replace", stdin=new)[0], 0)
        self.assertIn("cafe", self.run_cli("pack", "--with-memory")[1])

    def test_secrets_and_empty_memory_are_refused(self):
        self.run_cli("init")
        for text in (MEMORY + "password: hunter2hunter2", "", "hello", "## About me\nnone\n## Projects\n"):
            self.assertEqual(self.run_cli("memory", "--from", "a", stdin=text)[0], 2, text)
        self.assertEqual(self.run_cli("memory", "--from", "README", stdin=MEMORY)[0], 2)
        self.assertEqual(tasleem.memories(self.root), [])

    def test_memory_is_shared_by_projects_below(self):
        self.run_cli("init")
        project = self.root / "projects/shop"
        project.mkdir(parents=True)
        self.run_cli("init", root=project)
        self.run_cli("memory", "--from", "a", stdin=MEMORY, root=project)
        self.assertTrue((self.root / "tasleem/memory/a.md").is_file())
        self.assertIn("Runs a bakery", self.run_cli("pack", "--with-memory", root=project)[1])


class Safety(Base):
    def test_missing_sections_are_refused(self):
        self.run_cli("init")
        code, _, err = self.run_cli("give", "--from", "a", stdin="## Goal\nX\n\n## Done\nY\n")
        self.assertEqual(code, 2)
        self.assertIn("Next step", err)
        self.assertIn("Not done", err)

    def test_secrets_are_refused_and_not_echoed(self):
        self.run_cli("init")
        for secret in ("ghp_" + "a1B2" * 9, "password: hunter2hunter2", "sk-" + "a" * 30):
            code, out, err = self.run_cli(
                "give", "--from", "a", stdin=GOOD.replace("Print view", secret))
            self.assertEqual(code, 2, secret)
            self.assertNotIn(secret, out + err)
        self.assertEqual(tasleem.handoffs(self.root), [])

    def test_ordinary_text_about_passwords_is_fine(self):
        for text in ("Reset password flow works", "password: <your password>", "token: $TOKEN_FROM_ENV",
                     "api_key = os.environ['KEY']"):
            self.assertEqual(tasleem.find_secrets(text), [], text)

    def test_pack_stops_on_secret(self):
        self.run_cli("init")
        (self.root / "tasleem/core.md").write_text("AKIA" + "A" * 16, encoding="utf-8")
        self.assertEqual(self.run_cli("pack")[0], 2)
        self.assertEqual(self.run_cli("check")[0], 1)

    def test_init_keeps_existing_text_and_is_repeatable(self):
        path = self.root / "AGENTS.md"
        path.write_text("# Mine\n\nKeep me\n", encoding="utf-8")
        self.run_cli("init")
        (self.root / "tasleem/project.md").write_text("# Edited\n", encoding="utf-8")
        once = path.read_text(encoding="utf-8")
        self.run_cli("init")
        self.assertEqual(path.read_text(encoding="utf-8"), once)
        self.assertTrue(once.startswith("# Mine\n\nKeep me"))
        self.assertEqual(once.count(tasleem.BLOCK_START), 1)
        self.assertEqual((self.root / "tasleem/project.md").read_text(encoding="utf-8"), "# Edited\n")

    def test_block_update_preserves_text_after_it(self):
        path = self.root / "AGENTS.md"
        path.write_text(f"top\n{tasleem.BLOCK_START}\nold\n{tasleem.BLOCK_END}\nbottom\n", encoding="utf-8")
        self.run_cli("init")
        text = path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("top\n") and text.endswith("\nbottom\n"))
        self.assertNotIn("\nold\n", text)

    def test_tool_name_cannot_escape_the_folder(self):
        self.run_cli("init")
        self.assertEqual(self.run_cli("give", "--from", "../../evil\nid: 9", stdin=GOOD)[0], 0)
        number, path = tasleem.handoffs(self.root)[0]
        self.assertEqual(path.parent, self.root / "tasleem/handoffs")
        self.assertEqual(tasleem.meta(path.read_text(encoding="utf-8"))["id"], "1")


class Context(Base):
    def test_core_is_inherited_from_parent(self):
        (self.base / "tasleem").mkdir()
        (self.base / "tasleem/core.md").write_text("# Shared me\n", encoding="utf-8")
        self.run_cli("init")
        self.assertFalse((self.root / "tasleem/core.md").exists())
        self.assertIn("# Shared me", self.run_cli("pack")[1])
        self.assertNotIn("# Shared me", self.run_cli("pack", "--no-core")[1])

    def test_max_chars_is_respected_and_keeps_newest(self):
        self.run_cli("init")
        self.run_cli("give", "--from", "a", stdin=GOOD)
        for number in range(40):
            self.run_cli("decide", f"choice {number:02d} " + "x" * 50)
        full = self.run_cli("pack")[1]
        limit = len(full) - 1500
        out = self.run_cli("pack", "--max-chars", str(limit))[1].rstrip("\n")
        self.assertLessEqual(len(out), limit)
        self.assertIn("choice 39", out)
        self.assertNotIn("choice 00", out)
        self.assertIn("older decisions left out", out)
        self.assertEqual(self.run_cli("pack", "--max-chars", "50")[0], 2)

    def test_unicode_handoff(self):
        self.run_cli("init")
        text = GOOD.replace("Print view", "صفحة الطباعة")
        self.run_cli("give", "--from", "أداة", stdin=text)
        self.assertIn("صفحة الطباعة", self.run_cli("take")[1])

    def test_memory_not_found(self):
        code, _, err = self.run_cli("take")
        self.assertEqual(code, 2)
        self.assertIn("init", err)

    def test_code_drift_blocks_blind_acceptance(self):
        self.git("init", "-q")
        self.run_cli("init")
        self.git("add", "."), self.git("commit", "-qm", "start")
        self.run_cli("give", "--from", "a", stdin=GOOD)
        self.git("add", "."), self.git("commit", "-qm", "save handoff")
        self.assertNotIn("Check this first", self.run_cli("take")[1])
        (self.root / "app.py").write_text("x = 1\n")
        self.git("add", "."), self.git("commit", "-qm", "surprise change")
        self.assertIn("surprise change", self.run_cli("take")[1])
        self.assertEqual(self.accept()[0], 2)
        self.assertEqual(self.accept("--checked-changes")[0], 0)

    def test_check_finds_duplicate_numbers(self):
        self.run_cli("init")
        self.run_cli("give", "--from", "a", stdin=GOOD)
        folder = self.root / "tasleem/handoffs"
        (folder / "0001-b.md").write_bytes((folder / "0001-a.md").read_bytes())
        code, out, _ = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("share a number", out)


if __name__ == "__main__":
    unittest.main()
