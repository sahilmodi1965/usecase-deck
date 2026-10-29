---
name: usecase-deck
description: Make a use-case deck that shows how an AI system works, one real task at a time. Use when asked to "make a use-case deck", "show how my system works", "explain this system to someone who has never used AI", or to present a chief of staff, brain or agent setup to a client, manager or team. Output is a 16:9 PDF: a designed cover, the whole system on one page, then one page per real task with its impact.
---

# Use-case decks: show how a system works, one real task at a time

**Who it is for:** someone who runs a lot of workflow and has never used AI. By the last page they should know
what the system reads, what it follows, who does each job, what stops mistakes, who approves, what it learned,
and what changed. Elaborate, never summarise.

The engine lives in this skill folder. The decks live in the project you are working in, under `decks/<slug>/`.
`<skill>` below means this folder (the one holding this file).

## Make one

1. **Read the real system first:** its CLAUDE.md or AGENTS.md, agents, playbooks, tools, memory or lessons, and
   the work it actually sent. Nothing invented.
2. From the project folder: `python3 <skill>/bin/usecase_deck.py new <slug>`, then fill `decks/<slug>/steps.json`,
   replacing every `<...>`:
   - **Cover:** what it does end to end in one sentence, the three moves (the owner asks, the AI does the work,
     a person checks and sends), and four real counts (playbooks, agents, safety checks, lessons).
   - **Five steps:** Where the data lives (every place it reads from and writes to) · `<Owner>'s playbooks` ·
     `<Owner>'s agents` · Safety checks · `<Owner>` approves and sends. Long steps go in labelled boxes by
     category. Every item gets one plain `say` sentence: what it does for the person.
   - **It learns:** real lessons from the system's corrections or memory, grouped by theme, 5 per group.
   - **8 to 13 use cases**, best first: the ask as the owner said it, the path it took (`lit`, item text exactly
     as written in the steps), the lessons it used (`learned`), what came back (`lands`) and a real measure of
     time (only a time someone actually measured; otherwise a plain description).
3. `python3 <skill>/bin/usecase_deck.py build <slug>` → `decks/<slug>/<slug>-usecases.pdf`. If a line is cut
   off it names it; shorten the line in steps.json, never the type. `--full` adds a page per step and an
   impact summary.
4. **Look at the cover, the whole-system page and three use cases at full size** before anyone sees it.

## Plain words, always

- Name things after what they are to the owner ("Neil's playbooks", "Neil's agents"), never a metaphor.
- No system words a non-technical reader would trip on: router, preflight, gate, orchestrator, pipeline.
  Say what it does for the outcome: "Never pitch a client who already said no", not "Parked-deal gate".
- Every item on one line; if it does not fit, say it shorter.

## Never

- **Real client names in a deck shown outside the client.** Made-up names only (Acme Health, Globex, Initech,
  Umbrella Foundation), partners and introducers by role, and say so in the cover footnote.
- **Prices, fees or anyone's pay** anywhere in a deck.
- **Editing `<skill>/tools/`.** It is a copy of the engine, improved at the source and shipped to every copy.
  Get the latest with `python3 <skill>/bin/usecase_deck.py update`.

## Needs

Python 3, Google Chrome, and once: `python3 -m pip install pillow pypdf`. Chrome is found on Mac, Windows or
Linux; set `ARCHLENS_CHROME` to its path if it lives somewhere else.
