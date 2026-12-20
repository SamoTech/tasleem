# Tasleem

**Long-term memory that moves with you from one AI tool to the next.**

[العربية](README.ar.md)

You plan in ChatGPT, code in Claude Code, and finish in Cursor or Gemini. Each one starts from zero, so you explain everything again.

Tasleem (Arabic تسليم, "handing over") keeps the memory in a folder of plain Markdown files that you own. When one tool stops, it writes a handoff. The next tool has to say what it understood before it starts. That receipt is how you catch a misunderstanding early.

- Works with coding agents, and with chat apps that cannot open your files.
- One Python file. No server, no account, no extra packages.
- Plain Markdown, so you can read it, edit it and keep it in Git.

## Try it without installing anything

Copy [templates/chat-only.md](templates/chat-only.md) into any AI chat, fill in the top, and work as usual. At the end, write `tasleem`. The chat replies with one block. Paste that block into the next AI chat with the same template.

## Install

You need Python 3.10 or newer. Put [`tasleem.py`](tasleem.py) in your project folder, then run:

```bash
python tasleem.py init
```

This creates a `tasleem/` folder and adds a short note to `AGENTS.md`, `CLAUDE.md` and `GEMINI.md`, so your tools know the memory is there. Text you already have in those files stays.

Now fill in two short files:

- `tasleem/core.md`: who you are and how you like to work.
- `tasleem/project.md`: what this project is and what must not change.

## The handoff

**1. The first tool gives.** It writes what is done, what is not, what failed and the next step.

```bash
python tasleem.py give --from "Claude Code" --file handoff.md
```

**2. The next tool takes.** It reads the memory. If code was committed after the handoff, it sees a warning with the list of commits.

```bash
python tasleem.py take
```

**3. It confirms.** Only then should it start work.

```bash
python tasleem.py accept --by Codex \
  --understood "Finish the recipe page; only the print view is left" \
  --next "Write print.css"
```

Tools that can run commands can do all three themselves. Just tell them "hand off" or "take over".

### With a chat app (ChatGPT, Gemini, Claude on your phone)

```bash
python tasleem.py pack
```

Paste the result into the chat. When you finish, write `tasleem` in the chat, copy the block it gives you, then run this and paste:

```bash
python tasleem.py give --from ChatGPT
```

## Commands

| Command | What it does |
|---|---|
| `init` | Creates the memory and tells your tools about it |
| `pack` | Prints one text to paste into a chat. `--max-chars` makes it fit, `--no-core` leaves out the personal part |
| `give` | Saves a handoff |
| `take` | Shows the memory and the last handoff |
| `accept` | Saves the receipt |
| `decide` | Records one decision, with `--why` |
| `log` | Lists handoffs and who accepted them |
| `check` | Looks for passwords, broken handoffs and stale memory |

## What is in the folder

```
tasleem/
  core.md            about you, the same for every project
  project.md         about this project
  decisions.md       every decision and failed attempt, with its date and source
  handoffs/          one file per handoff
  receipts/          who accepted it and what they understood
  HANDOFF_FORMAT.md  the sections of a handoff
```

**Several projects?** Keep one `tasleem/core.md` in a parent folder or in your home folder. Projects below it use it automatically.

See a [finished example](examples/recipe-site/tasleem).

## Which tools see the memory

| Tool | How |
|---|---|
| Codex, Cursor and others that read `AGENTS.md` | `init` adds the note |
| Claude Code | `CLAUDE.md` |
| Gemini CLI | `GEMINI.md` |
| GitHub Copilot | Reads `AGENTS.md` in many setups. If yours does not: `init --tools copilot` |
| Any chat app | `pack`, then paste |

## Good to know

- **A note is not a lock.** The instruction files ask a tool to follow the handoff. A tool can still ignore them, so `log` shows you handoffs that nobody accepted.
- **A receipt shows understanding, not truth.** Check important work yourself.
- **Passwords:** `give`, `pack` and `check` stop when they see common kinds of keys and passwords. They cannot catch every secret.
- **Public repository?** Then the memory is public too. Keep private notes in a private place, or add `tasleem/` to `.gitignore`.
- **Two tools at once:** if both give a handoff on different Git branches, `check` tells you about the clash after the merge.

## Contributing

Bug reports and ideas are welcome. Please run the tests first:

```bash
python -m unittest discover -s tests
```

Version 0.1 is early, and the file format may still change.

## License

[MIT](LICENSE)
