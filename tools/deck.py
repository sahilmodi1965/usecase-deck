#!/usr/bin/env python3
"""arch-lens deck: the whole story of a system as one PDF, for someone who runs a lot of workflow but has
never used AI (Sahil 2026-10-27: "simple elaboration, not summarisation").

Reads  views/<slug>/steps.json   (the same file as tools/steps.py and tools/usecases.py)
Writes exports/<slug>-usecases.pdf (the same file the use-case view always printed to, so every link keeps working)

    python3 tools/deck.py <slug>           # cover, the whole system, then the use cases (the default)
    python3 tools/deck.py <slug> --full    # also a page per step and the impact summary

Pages, in order (the starred ones only with --full):
  1. Cover        the title, what the system is in plain words ("cover_note"), and what is inside
  2. Overview     the steps view: every step, every box, the learning band
  3*. One per step each box opened up, every item with its plain sentence ("say" in steps.json)
  4. Use cases    one real task per page, lit up, with the result and its impact at the bottom
  5*. Impact       every use case on one page: what was asked, what came back, what it saved

Every page is one 16:9 slide (1920x1080 CSS px, 960x540pt): each page is laid out at 1920 wide, screenshotted at
2x and fitted onto the slide, so the deck presents one page at a time. --keep leaves the slide PNGs in
views/<slug>/.deck for checking. Steps and use cases are rebuilt first, so this is the one command.
"""
import html, json, pathlib, subprocess, sys, importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
FULL = "--full" in sys.argv  # Sahil 2026-10-27: "a little overly done" - default is cover, whole system, then use cases
def _load(name):
    sp = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
steps = _load("steps")
e = html.escape
ACC = "#0f9f86"

CSS = f"""* {{ box-sizing:border-box; margin:0; padding:0; }}
 body {{ font:16px/1.42 -apple-system,"Helvetica Neue",Arial,sans-serif; color:#1c1c1e; background:#fff; }}
 .pg {{ width:1920px; padding:56px 72px 48px; }}
 .eyebrow {{ font-size:13px; font-weight:800; letter-spacing:.16em; color:{ACC}; }}
 h1 {{ font-size:46px; font-weight:800; line-height:1.1; margin-top:10px; }}
 h2 {{ font-size:34px; font-weight:800; margin-top:6px; }}
 .lead {{ font-size:21px; color:#3a3a40; margin-top:10px; max-width:1180px; }}
 .note {{ margin-top:30px; border:2px solid {ACC}; background:#f2fbf9; border-radius:16px; padding:20px 26px; font-size:20px; max-width:1180px; }}
 .inside {{ margin-top:34px; display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:18px; max-width:1180px; }}
 .inside div {{ border:1.5px solid #d8d8de; border-radius:14px; padding:16px 18px; }}
 .inside b {{ display:block; font-size:30px; color:{ACC}; }} .inside span {{ font-size:17px; font-weight:700; }}
 .inside p {{ font-size:14.5px; color:#55555c; margin-top:4px; }}
 .grid {{ column-gap:18px; margin-top:24px; }}
 .box {{ border:1.5px solid; border-radius:14px; padding:14px 18px 8px; break-inside:avoid; margin-bottom:18px; }}
 .cover {{ display:flex; flex-direction:column; justify-content:center; }}
 .gh {{ font-size:13px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:#55555c; margin-bottom:4px; }}
 .it {{ padding:9px 0; border-bottom:1px solid rgba(0,0,0,.07); display:flex; gap:12px; align-items:flex-start; }}
 .it:last-child {{ border-bottom:none; }} .it {{ break-inside:avoid; }}
 .nm {{ font-size:17px; font-weight:700; }} .nm i {{ font-style:normal; font-weight:400; color:#55555c; }}
 .say {{ font-size:15.5px; color:#3a3a40; margin-top:2px; }}
 .ico {{ width:30px; height:30px; border-radius:8px; color:#fff; font-size:12px; font-weight:800; display:inline-flex; align-items:center; justify-content:center; flex:none; margin-top:1px; }}
 .top {{ margin-top:18px; font-size:18px; }}
 .cards {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin-top:24px; }}
 .card {{ border:1.5px solid #cfe9e3; border-radius:14px; padding:14px 16px; display:flex; flex-direction:column; gap:8px; }}
 .card .q {{ font-size:15px; font-weight:700; }} .card .r {{ font-size:14px; color:#3a3a40; flex:1; }}
 .pill {{ align-self:flex-start; font-size:14px; font-weight:800; color:#fff; background:{ACC}; border-radius:999px; padding:5px 12px; }}
 .result {{ margin-top:22px; font-size:19px; }}
 .cover2 {{ display:flex; flex-direction:column; padding:80px 96px 40px; background:linear-gradient(180deg,#ffffff 0%,#f7faf9 100%); }}
 .big {{ font-size:96px; letter-spacing:-.02em; margin-top:8px; }}
 .cover2 .lead {{ font-size:32px; max-width:1500px; color:#3a3a40; }}
 .moves {{ display:grid; grid-template-columns:1fr 48px 1fr 48px 1fr; align-items:stretch; margin-top:auto; }}
 .move {{ border:2px solid; border-radius:22px; padding:34px 36px 38px; }}
 .mn {{ width:50px; height:50px; border-radius:50%; background:{ACC}; color:#fff; font-weight:800; font-size:24px; display:flex; align-items:center; justify-content:center; }}
 .mt {{ font-size:36px; font-weight:800; margin-top:14px; }} .md {{ font-size:25px; color:#3a3a40; margin-top:6px; }}
 .arrow {{ display:flex; align-items:center; justify-content:center; font-size:38px; color:#8e8e94; }}
 .nums {{ display:grid; grid-template-columns:repeat(4,1fr); margin-top:40px; border-top:1.5px solid #e3e6e8; border-bottom:1.5px solid #e3e6e8; }}
 .num {{ padding:26px 30px; }} .num + .num {{ border-left:1.5px solid #e3e6e8; }}
 .num b {{ display:block; font-size:66px; font-weight:800; color:{ACC}; line-height:1; }} .num span {{ display:block; font-size:23px; color:#3a3a40; margin-top:6px; }}
 .inside2 {{ margin-top:auto; display:flex; justify-content:space-between; align-items:flex-end; gap:30px; font-size:24px; }}
 .inside2 span {{ font-weight:700; }} .foot2 {{ font-size:18px; color:#8e8e94; white-space:nowrap; }}"""

def doc(body):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'

def name(i):
    if isinstance(i, str):
        return f'<div class="nm">{e(i)}</div>'
    if "bold" in i:
        return f'<div class="nm">{e(i["bold"])} <i>· {e(i["text"])}</i></div>'
    return f'<div class="nm">{e(i["text"])}</div>'

def say(i):
    return f'<div class="say">{e(i["say"])}</div>' if isinstance(i, dict) and i.get("say") else ""

def row(i):
    ico = (f'<span class="ico" style="background:{e(i.get("color", "#6e6e73"))}">{e(i["icon"])}</span>'
           if isinstance(i, dict) and "icon" in i else "")
    return f'<div class="it">{ico}<div>{name(i)}{say(i)}</div></div>'

def cover(spec, H):
    """Page one. With a "cover" block in steps.json it is the designed intro (how it works in three moves, the
    numbers, what is inside); without one it falls back to the title, subtitle and cover_note."""
    U, C = spec.get("use_cases", []), spec.get("cover") or {}
    how = C.get("how") or [["Someone asks", "In plain words, by voice or by text."],
                           ["Claude does the work", "Reads what the team already knows and follows its rules."],
                           ["A person checks and sends", "Everything waits as a draft. Nothing goes out without a yes."]]
    tones = ["sand", "blue", "green"]
    moves = "".join(
        (f'<div class="arrow">→</div>' if k else "") +
        f'<div class="move" style="background:{steps.TONES[tones[k % 3]][0]};border-color:{steps.TONES[tones[k % 3]][1]}">'
        f'<div class="mn">{k + 1}</div><div class="mt">{e(t)}</div><div class="md">{e(d)}</div></div>'
        for k, (t, d) in enumerate(how))
    nums = "".join(f'<div class="num"><b>{e(n)}</b><span>{e(l)}</span></div>' for n, l in C.get("numbers", []))
    inside = C.get("inside") or f"Next: the whole system on one page, then {len(U)} real tasks, one per page, each with what it changed."
    foot = f'<div class="foot2">{e(C["footnote"])}</div>' if C.get("footnote") else ""
    return doc(f'''<div class="pg cover2" style="height:{H}px">
 <div class="eyebrow" style="font-size:18px">{e(C.get("eyebrow", "HOW IT WORKS"))}</div>
 <h1 class="big">{e(spec["title"])}</h1>
 <p class="lead">{e(C.get("lead", spec.get("subtitle", "")))}</p>
 <div class="moves">{moves}</div>
 {f'<div class="nums">{nums}</div>' if nums else ""}
 <div class="inside2"><span>{e(inside)}</span>{foot}</div></div>''')

def step_page(spec, n, s):
    tone = s.get("tone", steps.DEFAULT_TONES[(n - 1) % len(steps.DEFAULT_TONES)])
    bg, bd = steps.GROUP_TONES.get(tone, steps.TONES[tone])
    plain = [i for i in s.get("items", []) if not (isinstance(i, dict) and "group" in i)]
    groups = [i for i in s.get("items", []) if isinstance(i, dict) and "group" in i]
    if not groups:  # an ungrouped step reads as one box
        groups, plain = [{"group": s["title"], "items": plain}], []
    top = "".join(f'<div class="top">{name(i)}{say(i)}</div>' for i in plain)
    cols = min(3, len(groups)) if len(groups) != 4 else 2
    flow = len(groups) == 1 and len(groups[0]["items"]) > 8  # one long list reads across columns, not down one
    if flow:
        cols = 1
    rows = lambda g: "".join(row(i) for i in g["items"])
    inner = lambda g: f'<div style="column-count:3;column-gap:28px">{rows(g)}</div>' if flow else rows(g)
    boxes = "".join(f'<div class="box" style="background:{bg};border-color:{bd}"><div class="gh">{e(g["group"])}</div>'
                    f'{inner(g)}</div>' for g in groups)
    return doc(f'''<div class="pg"><div class="eyebrow">STEP {n} OF {len(spec["steps"])}</div><h2>{e(s["title"])}</h2>
 <p class="lead">{e(s.get("intro", ""))}</p>{top}
 <div class="grid" style="column-count:{cols}">{boxes}</div></div>''')

PER_IMPACT = 15  # cards per impact page (5 rows of 3); a long list continues on the next page

def impact(spec, U, k, pages):
    total = len(spec.get("use_cases", []))
    pill = lambda u: f'<div class="pill">{e(u["time"])}</div>' if u.get("time") else ""
    cards = "".join(f'<div class="card"><div class="q">“{e(u["ask"])}”</div><div class="r">{e(u.get("lands", ""))}</div>{pill(u)}</div>'
                    for u in U)
    res = f'<p class="result"><b>Result:</b> {e(spec["result"])}</p>' if spec.get("result") and k == pages else ""
    more = f" · {k} OF {pages}" if pages > 1 else ""
    return doc(f'''<div class="pg"><div class="eyebrow">THE IMPACT{more}</div><h2>What it changed</h2>
 <p class="lead">{total} real tasks, each asked in plain words. Every one came back ready for a person to check and send.</p>
 <div class="cards">{cards}</div>{res}</div>''')

SLIDE = (1920, 1080)  # every page is one 16:9 slide (Sahil 2026-10-27: "present one page at a time")
UC_W = 1920           # use cases fill the slide at full size with presentation type (SLIDE_CSS in usecases.py)
usecases = _load("usecases")

FIT_JS = """<script>setTimeout(function(){var bad=[].slice.call(document.querySelectorAll('li')).filter(function(l){
 return l.scrollWidth>l.clientWidth+1}).map(function(l){return l.textContent.trim()});
 var m=document.createElement('pre');m.id='overflow';m.textContent=JSON.stringify(bad);document.body.appendChild(m)},300)</script>"""

def overflow(html_path):
    """Items wider than their box on a slide (one line per item means a long line gets cut off). Empty = all fit."""
    import re as _re
    probe = html_path.with_suffix(".fit.html")
    probe.write_text(html_path.read_text().replace("</body>", FIT_JS + "</body>"))
    r = subprocess.run([steps.CHROME, "--headless=new", "--disable-gpu", f"--window-size={SLIDE[0]},2400", "--virtual-time-budget=4000",
                        "--dump-dom", probe.as_uri()], capture_output=True, text=True)
    probe.unlink()
    m = _re.search(r'<pre id="overflow">(.*?)</pre>', r.stdout, _re.S)
    return json.loads(html.unescape(m.group(1))) if m else []

def slide_pdf(png, pdf):
    """Fit a 2x screenshot onto one 16:9 slide: scaled to fit, top-aligned, white below it.
    Saved at 288 dpi so a slide is 960x540pt, the standard 13.33 x 7.5 inch presentation page."""
    from PIL import Image
    W, H = SLIDE[0] * 2, SLIDE[1] * 2
    im = Image.open(png).convert("RGB")
    k = min(W / im.size[0], H / im.size[1], 1.35)  # up or down, so every page fills its slide
    if abs(k - 1) > .01:
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    page = Image.new("RGB", (W, H), "white")
    page.paste(im, ((W - im.size[0]) // 2, 0))  # top-aligned: columns sit at the same place on every slide
    page.save(pdf, resolution=288, quality=95, subsampling=0)

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d, X = ROOT / "views" / slug, ROOT / "exports"
    for tool in ("steps.py", "usecases.py"):  # the 1440 views and PNGs for Slack stay current too
        subprocess.run([sys.executable, str(ROOT / "tools" / tool), slug], check=True, stdout=subprocess.DEVNULL)
    spec = json.loads((d / "steps.json").read_text())
    steps.THEME = spec.get("theme")  # optional palette, e.g. "theme": {"accent": "#2f8c8b", ...}; house colours otherwise
    # A small system (few items per step) leaves a white band under a 1920 layout; "deck_width" lays it out narrower,
    # with the same presentation type, so the slide scales it up and fills (first use: views/vivek-websites).
    DW = int(spec.get("deck_width", SLIDE[0]))
    wide = dict(spec, _width=DW, _slide=True)
    work = d / ".deck"; work.mkdir(exist_ok=True)
    parts, cut = [], []
    def shot(tag, html_text, width=SLIDE[0], **kw):
        h, p = work / f"{tag}.html", work / f"{tag}.png"
        h.write_text(html_text); steps.shoot(h, p, width=width, **kw)
        cut.extend(overflow(h))
        slide_pdf(p, work / f"{tag}.pdf"); parts.append(work / f"{tag}.pdf")
        return p
    shot("0-cover", cover(spec, SLIDE[1] - 56))  # shoot() keeps a 56px margin below the content
    shot("1-overview", steps.build(wide), width=DW, margin=8)
    for n, s in enumerate(spec["steps"] if FULL else [], 1):
        shot(f"2-step-{n}", step_page(spec, n, s))
    U = spec.get("use_cases", [])
    if U:
        UW = int(spec.get("deck_width", UC_W))
        wide = dict(spec, _width=UW, _slide=True)
        Hu = usecases.height(wide, d)
        for i, uc in enumerate(U):
            h, p = work / f"3-uc-{i + 1:02}.html", work / f"3-uc-{i + 1:02}.png"
            h.write_text(usecases.build(dict(wide, use_cases=[uc]), Hu).replace("USE CASE 1 ·", f"USE CASE {i + 1} ·"))
            subprocess.run([steps.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={UW},{Hu}",
                            "--force-device-scale-factor=2", "--virtual-time-budget=4000", f"--screenshot={p}", h.as_uri()],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            slide_pdf(p, work / f"3-uc-{i + 1:02}.pdf"); parts.append(work / f"3-uc-{i + 1:02}.pdf")
            cut.extend(f"use case {i + 1}: {t}" for t in overflow(h))
    chunks = [U[i:i + PER_IMPACT] for i in range(0, len(U), PER_IMPACT)] if FULL else []
    for k, c in enumerate(chunks, 1):
        shot(f"4-impact-{k}", impact(spec, c, k, len(chunks)))
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter()
    for p in parts:
        for pg in PdfReader(str(p)).pages:
            w.add_page(pg)
    out = X / f"{slug}-usecases.pdf"
    with open(out, "wb") as f:
        w.write(f)
    if "--keep" not in sys.argv:
        for p in work.iterdir():
            p.unlink()
        work.rmdir()
    print("wrote", out, f"({len(w.pages)} slides, 16:9)")
    if cut:
        print("CUT OFF (shorten these in steps.json, one line each):\n  " + "\n  ".join(dict.fromkeys(cut)))
        sys.exit(2)

if __name__ == "__main__":
    main()
