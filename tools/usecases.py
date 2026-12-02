#!/usr/bin/env python3
"""arch-lens use-case view: one task, start to finish, lit up on the steps diagram.

For each use case in views/<slug>/steps.json -> "use_cases", renders one page: the ask in a bubble,
the same step columns as the steps view with ONLY the items that task uses lit up, numbered
(1, 2, 3...) in flow order and joined by arrows, then what lands at the end and the time it saves.

Reads  views/<slug>/steps.json   (same file as tools/steps.py, plus "use_cases")
Writes views/<slug>/usecases.html          (one 1440-wide page per use case, height measured to fit; prints one per page)
       exports/<slug>-usecase-<n>.png       (2x, one per use case, for Slack/WhatsApp/decks)

    python3 tools/usecases.py <slug>
    python3 tools/usecases.py <slug> --no-png

use_cases shape (match item text exactly as written in steps; for {"bold":..} items match the bold name):
"use_cases": [
  {"ask": "Find publishers in the UAE with a strong US audience, and draft the outreach.",
   "lit": [["Sensor Tower","Pipedrive"], ["Find new publishers"], ["Intel","DD"], ["46-point check"], ["Pipedrive updated"]],
   "lands": "A shortlist ranked by US daily users, first emails drafted.",
   "time": "3 days -> 1 hour per 100 publishers"}
]
"""
import json, html, sys, subprocess, pathlib, importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec_mod = importlib.util.spec_from_file_location("steps", ROOT / "tools" / "steps.py")
steps = importlib.util.module_from_spec(spec_mod); spec_mod.loader.exec_module(steps)
e = html.escape
ACC = "#0f9f86"

def key(i):
    return i if isinstance(i, str) else (i.get("bold") or i.get("text"))

def knew(uc):
    """The learning loop on every task: the lessons from past edits that shaped this one ("learned" in the use case)."""
    if not uc.get("learned"):
        return ""
    return ('<div class="kn"><span class="lab2">↺ LESSONS IT ALREADY KNEW</span>'
            + "".join(f'<span class="chip">{e(x)}</span>' for x in uc["learned"]) + "</div>")

def page(spec, n, uc):
    num = 0
    cols = []
    for c, s in enumerate(spec["steps"]):
        tone = s.get("tone", steps.DEFAULT_TONES[c % len(steps.DEFAULT_TONES)])
        bg, bd = steps.TONES[tone]
        dark = tone == "dark"
        lit = set(uc["lit"][c]) if c < len(uc["lit"]) else set()
        def li(i):
            nonlocal num
            h = steps.item(i)
            if key(i) in lit:
                num += 1
                h = h.replace("<li", '<li data-on="1"', 1).replace(">", f'><span class="badge">{num}</span>', 1)
                h = h.replace('<li data-on="1"', '<li data-on="1" class="on"', 1) if 'class="' not in h.split(">")[0] else h.replace('class="', 'class="on ', 1)
            else:
                h = h.replace("<li", '<li class="off"', 1) if 'class="' not in h.split(">")[0] else h.replace('class="', 'class="off ', 1)
            return h
        cols.append(
            f'<div class="col" style="border:{"2.5px" if tone=="green" else "1.5px"} solid {bd}"><div class="head" style="background:{bg};{"color:#fff" if dark else ""}">'
            f'<div class="n"{" style=color:#c9c9cf" if dark else ""}>STEP {c+1}</div><div class="t">{e(s["title"])}</div></div>'
            f'<div class="body">{steps.body(s.get("items", []), tone, li)}</div></div>')
    return f'''<section class="uc">
 <div class="eyebrow">USE CASE {n} · ONE TASK, START TO FINISH</div>
 <div class="ask"><span class="who">{e(spec.get("asker", "THE ASK"))}</span><span class="bubble">“{e(uc["ask"])}”</span></div>
 <div class="flow" style="grid-template-columns:repeat({len(spec["steps"])},minmax(0,1fr))">{"".join(cols)}</div>
 {knew(uc)}
 <div class="lands"><div><div class="lab">THE RESULT</div><div class="txt">{e(uc.get("lands",""))}</div></div>{f'<div class="imp"><div class="lab">IMPACT</div><div class="time">{e(uc["time"])}</div></div>' if uc.get("time") else ""}</div>
 <div class="foot">{e(spec["title"])} · lit up = what this task uses</div>
</section>'''

# Presentation layout for a 1920-wide 16:9 slide: the columns, boxes and items come from steps.SLIDE_GRID, so they
# sit exactly where they sit on the overview slide.
SLIDE_CSS = steps.SLIDE_GRID + """
 section.uc { padding:22px 36px 0; }
 .eyebrow, .who { font-size:14px; } .bubble { font-size:30px; padding:12px 24px; } .flow { margin-top:13px; }
 .badge { width:21px; height:21px; font-size:11.5px; margin-right:7px; }
 .kn { margin-top:11px; gap:10px; } .lab2 { font-size:13px; } .chip { font-size:17px; padding:5px 14px; }
 .lands { margin-top:11px; padding:10px 22px; } .lab { font-size:13px; } .txt { font-size:22px; }
 .time { font-size:21px; padding:9px 20px; } .foot { left:36px; font-size:14px; }"""

JS = """<script>
function draw(){document.querySelectorAll('section.uc').forEach(function(sec){
 var R=sec.getBoundingClientRect(),L=[].slice.call(sec.querySelectorAll('li.on')),NS='http://www.w3.org/2000/svg',svg=document.createElementNS(NS,'svg');
 svg.setAttribute('class','arrows');svg.setAttribute('width',R.width);svg.setAttribute('height',R.height);
 svg.innerHTML='<defs><marker id="ah" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="ACC"/></marker></defs>';
 for(var k=0;k<L.length-1;k++){var a=L[k].getBoundingClientRect(),b=L[k+1].getBoundingClientRect(),ca=L[k].closest('.col'),cb=L[k+1].closest('.col'),d;
  if(ca!==cb||Math.abs(a.left-b.left)>40){var x1=a.right-R.left+2,y1=a.top+a.height/2-R.top,x2=b.left-R.left-4,y2=b.top+b.height/2-R.top,m=(x1+x2)/2;d='M'+x1+','+y1+' C'+m+','+y1+' '+m+','+y2+' '+x2+','+y2;}
  else{var x=a.left-R.left-6,y1=a.bottom-R.top-3,y2=b.top-R.top+3;d='M'+x+','+y1+' C'+(x-14)+','+(y1+6)+' '+(x-14)+','+(y2-6)+' '+x+','+y2;}
  var p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke','ACC');
  var across=ca!==cb||Math.abs(a.left-b.left)>40;p.setAttribute('stroke-width',across?'2.2':'1.6');if(!across)p.setAttribute('stroke-dasharray','3 3');p.setAttribute('marker-end','url(#ah)');svg.appendChild(p);}
 sec.appendChild(svg);});}
(document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(draw);
</script>""".replace("ACC", ACC)

def height(spec, d):
    """Page height that fits the tallest use case: render the wordiest one on a tall page and measure it."""
    from PIL import Image, ImageChops
    uc = max(spec["use_cases"], key=lambda u: len(u.get("lands", "")) + len(u["ask"]))
    tmp, png = d / ".probe.html", d / ".probe.png"
    tmp.write_text(build(dict(spec, use_cases=[uc]), 2400))
    W = spec.get("_width", 1440)
    subprocess.run([steps.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},2400",
                    "--force-device-scale-factor=1", "--virtual-time-budget=4000", f"--screenshot={png}", tmp.as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(png).convert("RGB").crop((0, 0, W, 2300))  # the footer sits at the page bottom; leave it out
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    tmp.unlink(); png.unlink()
    return (box[3] if box else 650) + 56

def build(spec, H=None):
    pages = "".join(page(spec, i + 1, u) for i, u in enumerate(spec["use_cases"]))
    H = H or spec.get("uc_height", 650)
    W = spec.get("_width", 1440)  # the deck lays use cases out at 1920 so each fits a 16:9 slide
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(spec["title"])} · use cases</title><style>
 * {{ box-sizing:border-box; margin:0; padding:0; }}
 body {{ font:15px/1.38 -apple-system,"Helvetica Neue",Arial,sans-serif; color:#1c1c1e; background:#fff; }}
 section.uc {{ width:{W}px; height:{H}px; padding:30px 36px 0; position:relative; overflow:hidden; page-break-after:always; }}
 .eyebrow {{ font-size:12px; font-weight:800; letter-spacing:.16em; color:{ACC}; }}
 .ask {{ display:flex; align-items:center; gap:16px; margin-top:8px; }}
 .who {{ font-size:12px; font-weight:800; letter-spacing:.14em; color:#55555c; white-space:nowrap; }}
 .bubble {{ font-size:24px; font-weight:700; border:2px solid {ACC}; background:#f2fbf9; border-radius:16px; padding:12px 20px; }}
 .flow {{ display:grid; gap:26px; margin-top:18px; }}
 .col {{ border-radius:14px; position:relative; background:#fff; }}
 .col:not(:last-child)::after {{ content:"→"; position:absolute; right:-21px; top:22px; font-size:20px; color:#8e8e94; }}
 .head {{ border-radius:12px 12px 0 0; padding:10px 12px 8px; }}
 .n {{ font-size:11px; font-weight:800; letter-spacing:.12em; color:#55555c; }} .t {{ font-size:16px; font-weight:800; margin-top:2px; }}
 .body {{ padding:6px 10px 10px; }} ul {{ list-style:none; }}
 li {{ font-size:12.5px; padding:2px 6px; margin:1px 0; border-radius:6px; }}
 li.src {{ display:flex; align-items:center; gap:7px; }}
 .ico {{ width:18px; height:18px; border-radius:5px; color:#fff; font-size:9px; font-weight:800; display:inline-flex; align-items:center; justify-content:center; flex:none; }}
 li.off {{ opacity:.25; }}
 .grp {{ border:1.2px solid; border-radius:8px; padding:3px 4px 2px; margin:5px 0 1px; }}
 .grp:first-child {{ margin-top:0; }}
 .gh {{ font-size:9.5px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:#8e8e94; padding:0 6px; }}
 li.on {{ background:#e6fbf6; outline:1.5px solid {ACC}; font-weight:600; }}
 .badge {{ display:inline-flex; align-items:center; justify-content:center; width:18px; height:18px; border-radius:50%; background:{ACC}; color:#fff; font-size:10px; font-weight:800; margin-right:6px; flex:none; }}
 .lands {{ margin-top:16px; display:grid; grid-template-columns:1fr auto; gap:20px; align-items:center; border:2px solid {ACC}; border-radius:14px; padding:12px 18px; background:#f2fbf9; }}
 .lab {{ font-size:11px; font-weight:800; letter-spacing:.14em; color:{ACC}; }} .txt {{ font-size:17px; margin-top:2px; }}
 .imp {{ text-align:right; }} .imp .lab {{ margin-bottom:4px; }}
 .time {{ font-size:16px; font-weight:800; color:#fff; background:{ACC}; border-radius:999px; padding:8px 16px; white-space:nowrap; }}
 .kn {{ margin-top:12px; display:flex; flex-wrap:wrap; align-items:center; gap:8px; }}
 .lab2 {{ font-size:11px; font-weight:800; letter-spacing:.14em; color:#2f6b3a; margin-right:6px; }}
 .chip {{ font-size:13px; background:#eff5f0; border:1.2px solid #cfe0d2; color:#1f4d2a; border-radius:999px; padding:4px 12px; }}
 .foot {{ position:absolute; left:36px; bottom:18px; font-size:12px; color:#8e8e94; }}
 .arrows {{ position:absolute; left:0; top:0; pointer-events:none; overflow:visible; }}
 {SLIDE_CSS if spec.get("_slide") or W >= 1800 else ""}
 @page {{ size:{W}px {H}px; margin:0; }}
 @media print {{ body {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }} }}
</style></head><body>{pages}{JS}</body></html>'''

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d = ROOT / "views" / slug
    spec = json.loads((d / "steps.json").read_text())
    spec["uc_height"] = H = height(spec, d)  # measured, never hand-tuned
    out = d / "usecases.html"
    out.write_text(build(spec)); print("wrote", out, f"({H}px pages)")
    if "--no-png" in sys.argv:
        return
    for i in range(len(spec["use_cases"])):
        tmp = d / f".uc{i}.html"
        one = dict(spec, use_cases=[spec["use_cases"][i]])
        tmp.write_text(build(one).replace("USE CASE 1 ·", f"USE CASE {i+1} ·"))
        png = ROOT / "exports" / f"{slug}-usecase-{i+1}.png"
        subprocess.run([steps.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size=1440,{H}",
                        "--force-device-scale-factor=2", "--virtual-time-budget=4000", f"--screenshot={png}", tmp.as_uri()],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tmp.unlink(); print("wrote", png)

if __name__ == "__main__":
    main()
