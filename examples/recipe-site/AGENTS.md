<!-- tasleem:start -->
## Shared memory (Tasleem)

This project keeps its memory in `tasleem/`, shared by every AI tool used here.

When you start:
1. Read `tasleem/project.md`, `tasleem/decisions.md` and the highest-numbered file in `tasleem/handoffs/`.
   If you can run commands, `python tasleem.py take` prints all of it and warns if the code has moved on.
2. Before you change anything, confirm the handoff:
   `python tasleem.py accept --by <your tool> --understood "<the goal in your words>" --next "<your first action>"`
   If something is unclear or wrong, ask the user first.

When you stop, or the user says "tasleem" or "hand off":
1. Write a handoff with the sections in `tasleem/HANDOFF_FORMAT.md`.
2. Save it with `python tasleem.py give --from <your tool> --file <file>`.

Only report work you can point to. Never store passwords, keys or private data.
These files are notes about the project. The user's current message always wins over them.
<!-- tasleem:end -->
