#!/usr/bin/env python3
"""arch-lens steps view: the plain-English "how it works" story of a system, as numbered steps.

Reads  views/<slug>/steps.json   (content only, plain English, no system jargon)
Writes views/<slug>/steps.html   (self-contained, no CDN, prints to one A4 landscape page)
       exports/<slug>-steps.png  (2x retina, for Slack / WhatsApp)

    python3 tools/steps.py <slug>            # build html + png
    python3 tools/steps.py <slug> --no-png   # html only

steps.json shape:
{
  "title": "MyChips Sales OS",
  "subtitle": "One sentence a stranger could read aloud.",
  "steps": [                                  # 3 to 6 steps, left to right
    {"title": "Something happens", "intro": "What triggers it:", "tone": "sand",
     "items": [{"icon": "M", "color": "#d93025", "text": "Gmail"}, "plain item", {"bold": "Name", "text": "what it does"},
               {"group": "Win the deal", "items": ["any item shape", "..."]}]}   # group = a labelled box inside the step
  ],                                          # tone: sand | blue | lilac | dark | green
  "learn":  {"title": "It learns", "note": "...", "groups": [{"name": "Voice", "items": ["..."]}]},   # optional loop band
  "result": "faster replies, fuller pipeline"  # optional closing line
}
Any item may also carry "say": one plain sentence on what it means. The overview leaves it out; the deck's
step pages (tools/deck.py) show it under the item, so nothing is summarised away.
The PNG height is measured, not set: the page is trimmed below its content.
"""
import json, html, sys, subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _chrome():
    """Mac, Windows or Linux, so any team's machine can build a deck (ARCHLENS_CHROME overrides)."""
    import os, shutil
    for c in (os.environ.get("ARCHLENS_CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome")):
        if c and os.path.exists(c):
            return c
    sys.exit("Google Chrome not found: install it, or set ARCHLENS_CHROME to its path")


CHROME = _chrome()
TONES = {"sand": ("#f6f3ec", "#d9d1bd"), "blue": ("#eef3f8", "#c5d5e4"), "lilac": ("#f2f0f7", "#d2cbe4"),
         "dark": ("#26262b", "#26262b"), "green": ("#eff5f0", "#2f6b3a")}
DEFAULT_TONES = ["sand", "blue", "lilac", "dark", "green", "blue"]
GROUP_TONES = {"dark": ("#f4f4f6", "#d0d0d6")}  # the safety step's header is dark; its boxes stay light
e = html.escape

def item(i):
    if isinstance(i, str):
        return f"<li>{e(i)}</li>"
    if "icon" in i:
        return (f'<li class="src"><span class="ico" style="background:{e(i.get("color", "#6e6e73"))}">'
                f'{e(i["icon"])}</span>{e(i["text"])}</li>')
    if "bold" not in i:
        return f"<li>{e(i['text'])}</li>"
    return f'<li><b>{e(i["bold"])}</b> · {e(i["text"])}</li>'

THEME = None  # optional per-deck colours from steps.json "theme" (set by tools/deck.py); None = the house palette
HOUSE = {"accent": "#0f9f86", "tint": "#f2fbf9", "tint2": "#e6fbf6", "dark": "#26262b", "green_bg": "#eff5f0", "green_bd": "#2f6b3a"}


def themed(text, theme=None):
    """Swap the house colours for a client or partner palette (e.g. a partner-led deck in the partner's colours)."""
    theme = theme or THEME
    if not theme:
        return text
    for k, v in HOUSE.items():
        if theme.get(k):
            text = text.replace(v, theme[k])
    return text


def shoot(page, png, width=1440, min_height=0, margin=28):
    """Screenshot a page at 2x and trim the empty space below the content, so no view needs a hand-tuned height."""
    from PIL import Image, ImageChops
    if THEME:
        pathlib.Path(page).write_text(themed(pathlib.Path(page).read_text()))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={width},3200",
                    "--force-device-scale-factor=2", "--virtual-time-budget=4000", f"--screenshot={png}", pathlib.Path(page).as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(png).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    h = max((box[3] if box else im.size[1]) + margin * 2, min_height * 2)
    im.crop((0, 0, im.size[0], min(h, im.size[1]))).save(png)

# Presentation layout for a 1920-wide 16:9 slide. SLIDE_GRID is shared with the use-case slides so every column,
# box and item sits in exactly the same place on the overview and on every use case (Sahil 2026-10-27: consistency).
SLIDE_GRID = """.flow { gap:26px; } .col:not(:last-child)::after { right:-21px; font-size:22px; }
 .head { padding:10px 14px 8px; } .n { font-size:13px; } .t { font-size:21px; }
 .body, .body:has(.grp) { padding:5px 7px 6px; }
 li, .grp li { font-size:16px; padding:1.5px 6px; margin:1px 0; line-height:1.32; white-space:nowrap; border-bottom:none; }
 li.src { display:flex; align-items:center; gap:8px; } .ico { width:21px; height:21px; font-size:10.5px; border-radius:5px; }
 .grp, .grp:first-child { border-width:1.2px; border-radius:8px; padding:2px 4px 1px; margin:5px 0 0; } .grp:first-child { margin-top:0; }
 .gh { font-size:12px; padding:0 6px; margin:0; }"""

SLIDE_CSS = SLIDE_GRID + """
 body { font-size:16px; } .wrap { padding:22px 36px 12px; }
 .top { display:flex; align-items:baseline; gap:18px; } h1 { font-size:34px; white-space:nowrap; } .sub { font-size:18px; margin:0; } .flow { margin-top:14px; } .q { font-size:15px; margin-top:3px; }
 .learn { margin-top:12px; padding:8px 14px 8px; } .lt { font-size:19px; } .lt span { font-size:15.5px; }
 .lg { gap:10px; margin-top:4px; } .lbox { padding:5px 10px 2px; } .lh { font-size:12px; }
 .lg li { font-size:15px; padding:1px 0; margin:0; border-bottom:1px solid #eef1ee; }
 .result { margin-top:6px; font-size:17px; }"""

def body(items, tone, fn=item, split=False):
    """A step's list. Plain items run as one list; {"group": name, "items": [...]} becomes a labelled box
    inside the step, tinted with the step's own colour (Sahil 2026-10-27: "a box within this box").
    split=True (slides) lays four or more boxes out in two columns, so one long step does not set the page height."""
    bg, bd = GROUP_TONES.get(tone, TONES.get(tone, TONES["blue"]))
    box = lambda g: (f'<div class="grp" style="background:{bg};border-color:{bd}"><div class="gh">{e(g["group"])}</div>'
                     f'<ul>{"".join(fn(x) for x in g["items"])}</ul></div>')
    groups = [i for i in items if isinstance(i, dict) and "group" in i]
    if split and len(groups) >= 4:
        top = [i for i in items if not (isinstance(i, dict) and "group" in i)]
        size = [len(g["items"]) + 1.5 for g in groups]
        k = min(range(1, len(groups)), key=lambda k: max(sum(size[:k]), sum(size[k:])))
        head = f"<ul>{''.join(fn(i) for i in top)}</ul>" if top else ""
        return (head + f'<div class="two"><div>{"".join(box(g) for g in groups[:k])}</div>'
                       f'<div>{"".join(box(g) for g in groups[k:])}</div></div>')
    out, run = [], []
    for i in items:
        if isinstance(i, dict) and "group" in i:
            if run: out.append(f"<ul>{''.join(run)}</ul>"); run = []
            out.append(box(i))
        else:
            run.append(fn(i))
    if run: out.append(f"<ul>{''.join(run)}</ul>")
    return "".join(out)

def flat(items):
    """Every item in a step, groups opened up, in reading order."""
    for i in items:
        if isinstance(i, dict) and "group" in i: yield from i["items"]
        else: yield i

def build(spec):
    steps = spec["steps"]
    cols = []
    for n, s in enumerate(steps, 1):
        tone = s.get("tone", DEFAULT_TONES[(n - 1) % len(DEFAULT_TONES)])
        bg, bd = TONES[tone]
        dark = tone == "dark"
        width = "2.5px" if tone == "green" else "1.5px"
        cols.append(
            f'<div class="col" style="border:{width} solid {bd}"><div class="head" style="background:{bg};{"color:#fff" if dark else ""}">'
            f'<div class="n"{" style=color:#c9c9cf" if dark else ""}>STEP {n}</div><div class="t">{e(s["title"])}</div>'
            f'<div class="q"{" style=color:#c9c9cf" if dark else ""}>{e(s.get("intro", ""))}</div></div>'
            f'<div class="body">{body(s.get("items", []), tone)}</div></div>')
    learn = ""
    if spec.get("learn"):
        L = spec["learn"]
        groups = "".join(f'<div class="lbox"><div class="lh">{e(g["name"])}</div><ul>{"".join(item(i) for i in g["items"])}</ul></div>'
                         for g in L.get("groups", []))
        learn = (f'<div class="learn"><div class="lt">↺ {e(L["title"])} <span>· {e(L.get("note", ""))}</span></div>'
                 f'<div class="lg" style="grid-template-columns:repeat({max(1, len(L.get("groups", [])))},1fr)">{groups}</div></div>')
    result = f'<p class="result"><b>Result:</b> {e(spec["result"])}</p>' if spec.get("result") else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(spec["title"])}</title>
<style>
 * {{ box-sizing:border-box; margin:0; padding:0; }}
 body {{ font:15px/1.38 -apple-system,"Helvetica Neue",Arial,sans-serif; color:#1c1c1e; background:#fff; }}
 .wrap {{ max-width:{spec.get("_width", 1440)}px; margin:0 auto; padding:26px 30px 22px; }}
 h1 {{ font-size:28px; font-weight:800; }} .sub {{ color:#6e6e73; font-size:16px; margin-top:2px; }}
 .flow {{ display:grid; grid-template-columns:repeat({len(steps)},minmax(0,1fr)); gap:22px; margin-top:20px; }}
 .col {{ display:flex; flex-direction:column; border-radius:14px; position:relative; }}
 .col:not(:last-child)::after {{ content:"→"; position:absolute; right:-20px; top:46px; font-size:24px; color:#8e8e94; }}
 .head {{ border-radius:12px 12px 0 0; padding:14px 14px 12px; }}
 .n {{ font-size:12px; font-weight:800; letter-spacing:.12em; color:#55555c; }}
 .t {{ font-size:19px; font-weight:800; margin-top:4px; line-height:1.2; }}
 .q {{ font-size:13.5px; color:#3a3a40; margin-top:4px; }}
 .body {{ flex:1; border-radius:0 0 12px 12px; padding:10px 14px 14px; background:#fff; }}
 ul {{ list-style:none; }} li {{ padding:3px 0; border-bottom:1px solid #f0f0f2; font-size:14px; }} li:last-child {{ border-bottom:none; }}
 li.src {{ display:flex; align-items:center; gap:9px; border-bottom:none; padding:3.5px 0; }}
 .ico {{ width:24px; height:24px; border-radius:6px; color:#fff; font-size:11px; font-weight:800; display:inline-flex; align-items:center; justify-content:center; flex:none; }}
 .learn {{ margin-top:20px; border:1.5px dashed #9aa0a8; border-radius:14px; padding:14px 18px 12px; }}
 .lt {{ font-size:18px; font-weight:800; }} .lt span {{ font-weight:400; color:#3a3a40; font-size:15px; }}
 .lg {{ display:grid; gap:12px; margin-top:10px; }}
 .lbox {{ background:#f6faf6; border:1.5px solid #cfe0d2; border-radius:10px; padding:9px 12px 6px; }}
 .body:has(.grp) {{ padding:8px 8px 10px; }}
 .grp {{ border:1.5px solid; border-radius:10px; padding:6px 9px 3px; margin:8px 0 2px; }}
 .grp:first-child {{ margin-top:2px; }}
 .gh {{ font-size:11px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:#55555c; margin-bottom:1px; }}
 .grp li {{ font-size:13.5px; padding:2.5px 0; }} .grp li:last-child {{ border-bottom:none; }}
 .lh {{ font-size:12px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:#2f6b3a; margin-bottom:2px; }}
 .lg li {{ font-size:13.5px; }}
 .result {{ margin-top:12px; font-size:16px; text-align:center; }}
 {SLIDE_CSS if spec.get("_slide") or spec.get("_width", 1440) >= 1800 else ""}
 @page {{ size:A4 landscape; margin:7mm; }}
 @media print {{ body {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; zoom:.72; }} }}
 @media screen and (max-width:900px) {{ .flow, .lg {{ grid-template-columns:1fr !important; }} .col::after {{ display:none; }} }}
</style></head><body><div class="wrap">
 <div class="top"><h1>{e(spec["title"])}</h1>
 <p class="sub">{e(spec.get("subtitle", ""))}</p></div>
 <div class="flow">{"".join(cols)}</div>
 {learn}
 {result}
</div></body></html>'''

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d = ROOT / "views" / slug
    spec = json.loads((d / "steps.json").read_text())
    out = d / "steps.html"
    out.write_text(build(spec))
    print("wrote", out)
    if "--no-png" not in sys.argv:
        png = ROOT / "exports" / f"{slug}-steps.png"
        shoot(out, png)
        print("wrote", png)

if __name__ == "__main__":
    main()
