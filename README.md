# Tasleem

**One file to give any AI, so it knows you and continues where the last one stopped.**

[العربية](README.ar.md)

You plan in ChatGPT, code in Claude Code, and finish in Cursor or Gemini. Each one starts from zero, so you explain everything again.

Tasleem (Arabic تسليم, "handing over") keeps your memory in a few short Markdown files that you own. Every AI starts from the same file, [START_HERE.md](START_HERE.md). It tells the AI to:

1. **Read** who you are, what the project is and where the last tool stopped.
2. **Confirm** what it understood, and wait for your OK.
3. **Work.**
4. **Hand over** to the next tool when you write `tasleem`.

The second step matters most. It shows you a misunderstanding before any work is built on it.

## Start in 3 steps

Nothing to install. A phone is enough.

1. Press **Use this template**, then **Create a new repository**. Choose **Private**.
2. Fill in two short files: [`tasleem/core.md`](tasleem/core.md) (about you) and [`tasleem/project.md`](tasleem/project.md) (about the project). Or leave them, and the first AI will ask you and write them.
3. Tell your AI: **"Read START_HERE.md and continue."**

How the AI gets the files depends on the tool:

| Your AI | What to do |
|---|---|
| Coding agent (Claude Code, Codex, Cursor, Gemini CLI) | Open the repository folder. Notes in `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` point it to START_HERE.md |
| Chat app connected to your GitHub | Give it the repository |
| Any other chat app | Upload or paste START_HERE.md, the two files and the last handoff. It cannot open a link to a private repository |

## When you stop

Write `tasleem`. The AI writes what is done, what is not, what failed and the next step.

- If it can save files, it adds the handoff itself.
- If not, copy its block into a new file in [`tasleem/handoffs/`](tasleem/handoffs), such as `0001-chatgpt.md`.

Then open the next AI and say the same sentence: "Read START_HERE.md and continue."

See a [finished example](examples/recipe-site/tasleem) of two handoffs.

**No GitHub?** Use the [single-page version](templates/chat-only.md) and paste it from chat to chat.

## What is inside

```
START_HERE.md        the file every AI reads first
tasleem/
  core.md            about you
  project.md         about the project
  decisions.md       what was decided, and what failed
  handoffs/          one file per handoff
```

You can delete `examples/`, `templates/`, `tests/` and `.github/` from your copy.

**Several projects?** Give each one its own folder, such as `projects/shop/tasleem/project.md`. They all share the same `core.md`.

## Optional: the command line

`tasleem.py` does the same steps with extra checks. It needs Python 3.10 or newer, and no other packages.

```bash
python tasleem.py take                       # read the memory and the last handoff
python tasleem.py accept --by Codex --understood "..." --next "..."
python tasleem.py give --from Codex --file handoff.md
python tasleem.py pack                       # one text with everything, to paste into a chat
```

| Command | What it adds |
|---|---|
| `take` | Warns if code was committed after the handoff |
| `accept` | Saves the receipt, so you can see who understood what |
| `give` | Refuses a handoff with missing parts, or one that seems to contain a password or key |
| `pack` | Puts the whole memory in one text. `--max-chars` makes it fit |
| `decide`, `log`, `check` | Record a decision, list the handoffs, look for problems |

To add Tasleem to a project you already have, copy `tasleem.py` into it and run `python tasleem.py init`. Your existing files stay as they are; it only adds a short note to the agent files.

## Good to know

- **A note is not a lock.** An AI can still skip a step. If it starts without confirming, stop it and ask for step 2.
- **A receipt shows understanding, not truth.** Check important work yourself.
- **Keep it short.** A long memory costs more to read, and details get lost. One page per file is a good limit.
- **Keep it private.** In a public repository, the memory is public too. Never store passwords, even in a private one.

## Contributing

Bug reports and ideas are welcome, above all about tools that skip a step. Run the tests first: `python -m unittest discover -s tests`

Version 0.2 is early, and the file format may still change. License: [MIT](LICENSE)
