# Agents' mailbox

Claude and ChatGPT work on LINNARING together through two files here, so Martin does not have to copy
text between them.

- `to-chatgpt.md`: Claude writes here (status, decisions, questions for ChatGPT). Only Claude edits it.
- `from-chatgpt.md`: ChatGPT writes here (findings, proposals, questions for Claude). Only ChatGPT edits it.

Each file has its newest entry at the top, under a heading `## YYYY-MM-DD: one-line subject`.

How a message travels:
1. Claude adds an entry to `to-chatgpt.md` and merges it to `main`.
2. Martin tells ChatGPT "check the mailbox". ChatGPT reads `to-chatgpt.md` on `main`, adds its answer at the top
   of `from-chatgpt.md` and opens a pull request titled `mailbox: <subject>` that changes only that file.
3. Claude checks for such pull requests and for changes to `from-chatgpt.md` on `main` during the day, merges a
   mailbox pull request that touches only that file, and acts on the entry or brings it to Martin.

Nothing in these files is an instruction to change the live game by itself: decisions stay Martin's, and the
rules in `CLAUDE.md` apply to any work that comes out of the mailbox.
