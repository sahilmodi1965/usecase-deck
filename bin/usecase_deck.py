#!/usr/bin/env python3
"""
usecase_deck.py: make a use-case deck for any system you run or build. A designed cover, the whole system on one
page (where the data lives, playbooks, agents, safety checks, who approves, and what it learned), then one real task
per page with its impact. Every page is one 16:9 slide.

Your decks live in YOUR project, in decks/<slug>/ (run from your project folder, or pass --home <folder>):

  python3 <skill>/bin/usecase_deck.py list                 # decks in this project
  python3 <skill>/bin/usecase_deck.py new <slug>           # start one: decks/<slug>/steps.json from the template
  python3 <skill>/bin/usecase_deck.py build <slug>         # -> decks/<slug>/<slug>-usecases.pdf (stops if a line is cut off)
  python3 <skill>/bin/usecase_deck.py update               # pull the latest engine
  python3 <skill>/bin/usecase_deck.py sync                 # holder only: refresh the engine from ~/arch-lens
  python3 <skill>/bin/usecase_deck.py --check              # holder only: exit 1 when ~/arch-lens is ahead of this copy

How to fill steps.json: SKILL.md. The engine in tools/ is a copy of the arch-lens engine; never edit it here,
it is improved at the source and synced, so every copy improves at once.
"""
import hashlib, os, shutil, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser("~/arch-lens")
TOOLS = ("steps.py", "usecases.py", "deck.py")
STAMP = os.path.join(SKILL, "ENGINE")
TEMPLATE = os.path.join(SKILL, "views", "_template", "steps.json")


def digest(root):
    h = hashlib.sha1()
    for t in TOOLS:
        h.update(open(os.path.join(root, "tools", t), "rb").read())
    h.update(open(os.path.join(root, "views", "_template", "steps.json"), "rb").read())
    return h.hexdigest()[:12]


def stamped():
    return open(STAMP).read().split()[-1] if os.path.exists(STAMP) else ""


def needs():
    """Plain words for anything missing on this machine."""
    miss = []
    for mod, pkg in (("PIL", "pillow"), ("pypdf", "pypdf")):
        try:
            __import__(mod)
        except ImportError:
            miss.append(pkg)
    if miss:
        sys.exit(f"One-time setup first: python3 -m pip install {' '.join(miss)}")


def main():
    a = sys.argv[1:] or ["list"]
    home = os.getcwd()
    if "--home" in a:
        i = a.index("--home")
        home = os.path.abspath(os.path.expanduser(a[i + 1]))
        del a[i:i + 2]
    decks = os.path.join(home, "decks")
    if a[0] == "--check":
        if os.path.isdir(SRC) and digest(SRC) != stamped():
            print(f"DECK ENGINE BEHIND arch-lens ({stamped()} -> {digest(SRC)}): python3 bin/usecase_deck.py sync, then push")
            sys.exit(1)
        return
    if a[0] == "update":
        sys.exit(subprocess.run(["git", "-C", SKILL, "pull", "--ff-only"]).returncode)
    if a[0] == "sync":
        if not os.path.isdir(SRC):
            sys.exit("~/arch-lens is on the holder's machine only; run update to get the latest engine")
        for t in TOOLS:
            shutil.copy2(os.path.join(SRC, "tools", t), os.path.join(SKILL, "tools", t))
        shutil.copy2(os.path.join(SRC, "views", "_template", "steps.json"), TEMPLATE)
        head = subprocess.run(["git", "-C", SRC, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        open(STAMP, "w").write(f"arch-lens {head} {digest(SRC)}\n")
        print(f"engine synced to arch-lens {head}; commit and push so every copy can update")
        return
    if a[0] == "list":
        if not os.path.isdir(decks):
            print(f"no decks yet in {home}: python3 {sys.argv[0]} new <slug>")
            return
        for s in sorted(os.listdir(decks)):
            if os.path.exists(os.path.join(decks, s, "steps.json")):
                pdf = os.path.join(decks, s, f"{s}-usecases.pdf")
                print(f"{s:28} {'built' if os.path.exists(pdf) else 'not built yet'}")
        return
    if len(a) < 2:
        sys.exit("name the deck: usecase_deck.py new|build <slug>")
    slug = a[1]
    d = os.path.join(decks, slug)
    if a[0] == "new":
        if os.path.exists(os.path.join(d, "steps.json")):
            sys.exit(f"{slug} already exists: edit decks/{slug}/steps.json")
        os.makedirs(d, exist_ok=True)
        shutil.copy2(TEMPLATE, os.path.join(d, "steps.json"))
        print(f"started decks/{slug}/steps.json: replace every <...> (see SKILL.md), then build")
        return
    if a[0] == "build":
        if not os.path.exists(os.path.join(d, "steps.json")):
            sys.exit(f"no deck '{slug}' in {decks}: usecase_deck.py new {slug}")
        needs()
        # the engine builds inside the skill folder (views/<slug>, exports/); the PDF is copied back to the project
        work = os.path.join(SKILL, "views", slug)
        os.makedirs(work, exist_ok=True)
        os.makedirs(os.path.join(SKILL, "exports"), exist_ok=True)
        shutil.copy2(os.path.join(d, "steps.json"), os.path.join(work, "steps.json"))
        r = subprocess.run([sys.executable, os.path.join(SKILL, "tools", "deck.py"), slug] + a[2:], cwd=SKILL)
        if r.returncode == 2:
            sys.exit("A line is cut off (named above): shorten it in steps.json and build again.")
        if r.returncode:
            sys.exit(r.returncode)
        out = os.path.join(d, f"{slug}-usecases.pdf")
        shutil.copy2(os.path.join(SKILL, "exports", f"{slug}-usecases.pdf"), out)
        print(f"deck: {out}")
        print("Look at the cover, the whole-system page and three use cases at full size before anyone sees it.")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
