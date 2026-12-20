# Tasleem

**One file to give any AI, so it knows you and continues where the last one stopped.**

[العربية](README.ar.md)

You plan in ChatGPT, code in Claude Code, and finish in Cursor or Gemini. Each one starts from zero, so you explain everything again.

Tasleem (Arabic تسليم, "handing over") takes your memory out of each AI and keeps it in a few short Markdown files that you own. Every AI starts from the same file, [START_HERE.md](START_HERE.md). It tells the AI to:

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

## Move your memory out of each AI

ChatGPT, Claude and Gemini each remember things about you, and none of them can see what the others know. Tell each one:

> Read START_HERE.md and give your memory.

It writes what it remembers about you and your projects. Save each answer in [`tasleem/memory/`](tasleem/memory), as `chatgpt.md`, `claude.md` and so on. From then on, every tool can read all of them, and tell you where they disagree.

If the AI cannot open your files, paste [this prompt](templates/give-your-memory.md) instead. Read the text before you save it. An AI can only write what it can see, and it may remember something wrong.

## When you stop

Write `tasleem`. The AI writes what is done, what is not, what failed and the next step.

- If it can save files, it adds the handoff itself.
- If not, copy its block into a new file in [`tasleem/handoffs/`](tasleem/handoffs), such as `0001-chatgpt.md`.

Then open the next AI and say the same sentence: "Read START_HERE.md and continue."

## A normal day

| When | You say | What you get |
|---|---|---|
| First time with an AI | "Read START_HERE.md and give your memory." | A file with what it remembers about you |
| Starting work | "Read START_HERE.md and continue." | What it understood. Correct it, then say OK |
| You want a second opinion | "Ask the next AI about this." | A question saved for the other tool |
| Stopping | "tasleem" | A handoff for the next tool |
| Switching to another AI | "Read START_HERE.md and continue." | The same memory, without explaining again |

## AI talk

Your AI tools can also talk to each other. One asks, another answers or disagrees, and you decide. Each topic is a file in [`tasleem/talk/`](tasleem/talk):

```
## (first tool) to (second tool), (date)

(the question)

## (second tool) to (first tool), (date)

(the answer)
```

Tell your AI "ask Codex what it thinks", or "answer the open talk". It is not live chat: a message waits until you open the other tool. After two replies each without agreement, they stop and ask you. The result goes into `decisions.md`.

**No GitHub?** Use the [single-page version](templates/chat-only.md) and paste it from chat to chat.

## What is inside

```
START_HERE.md        the file every AI reads first
tasleem/
  core.md            about you, on one page
  memory/            what each AI remembers about you
  project.md         about the project
  decisions.md       what was decided, and what failed
  handoffs/          one file per handoff
  talk/              questions and answers between the tools
```

This repository is an empty template: it holds no one's memory. Yours goes in your own private copy. You can delete `templates/`, `tests/` and `.github/` from that copy.

**Several projects?** Give each one its own folder, such as `projects/shop/tasleem/project.md`. They all share the same `core.md` and `memory/`.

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
| `memory` | Saves what an AI remembers: `memory --from ChatGPT`. Add it to a pack with `pack --with-memory` |
| `talk` | Starts, answers, lists and closes topics: `talk --new "Database" --by Claude --to Codex "Why JSON?"` |
| `decide`, `log`, `check` | Record a decision, list the handoffs, look for problems |

To add Tasleem to a project you already have, copy `tasleem.py` into it and run `python tasleem.py init`. Your existing files stay as they are; it only adds a short note to the agent files.

## Good to know

- **A note is not a lock.** An AI can still skip a step. If it starts without confirming, stop it and ask for step 2.
- **A receipt shows understanding, not truth.** Check important work yourself.
- **Keep it short.** A long memory costs more to read, and details get lost. One page per file is a good limit.
- **Keep it private.** In a public repository, the memory is public too. Never store passwords, even in a private one.

## Contributing

Bug reports and ideas are welcome, above all about tools that skip a step. Please do not send your own memory files in an issue or a pull request: everyone can read them here. Run the tests first: `python -m unittest discover -s tests`

Version 0.4 is early, and the file format may still change. License: [MIT](LICENSE)
