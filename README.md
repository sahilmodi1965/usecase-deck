# usecase-deck

A skill for Claude Code and Codex: turn any AI system you run into a 16:9 deck that shows how it works, one real
task at a time. How to use it: [SKILL.md](SKILL.md).

## Install (once)

Clone it where your assistant looks for skills:

    # Codex
    git clone https://github.com/Stratos-Technologies-fzco/usecase-deck ~/.codex/skills/usecase-deck

    # Claude Code
    git clone https://github.com/Stratos-Technologies-fzco/usecase-deck ~/.claude/skills/usecase-deck

    python3 -m pip install pillow pypdf

Then, in any project, ask your assistant: "make a use-case deck for this system".

## Update

    python3 ~/.codex/skills/usecase-deck/bin/usecase_deck.py update

## Licence

Private to Stratos Technologies FZCO, licensed to invited users for their own systems. See [LICENSE](LICENSE).
