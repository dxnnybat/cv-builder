#!/usr/bin/env python3
"""cv-builder: answer a few questions, get a clean two-column CV as HTML and PDF.

  python3 cv.py init              ask the questions, save my-cv.json
  python3 cv.py build my-cv.json  make my-cv.html and my-cv.pdf next to it

Python 3.8+, no packages. The PDF is made with Chrome/Chromium/Edge if one is installed;
otherwise open the .html and use Print > Save as PDF.
"""
import html, json, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box; margin: 0 }
body { font: 9.2pt/1.55 Inter, -apple-system, "Helvetica Neue", Arial, sans-serif; color: #111; background: #fff;
  -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 210mm; min-height: 297mm; padding: 16mm 16mm 14mm; display: grid; grid-template-columns: 52mm 1fr; column-gap: 12mm; align-items: start }
a { color: inherit; text-decoration: none; border-bottom: 1px solid #c8c8c8 }
.muted { color: #8a8a8a }
h2 { font-size: 9.2pt; font-weight: 500; margin: 0 0 4mm }
aside section, main section { margin-bottom: 9mm }
.name { font-weight: 500 }
.status { display: flex; gap: 2mm; align-items: baseline; margin-top: 5mm }
.dot { width: 5pt; height: 5pt; border-radius: 50%; background: #3fb950; flex: none; transform: translateY(-.5pt) }
.rows { display: grid; grid-template-columns: auto 1fr; column-gap: 5mm; row-gap: 1.6mm }
.rows .k { color: #8a8a8a }
main p + p { margin-top: 3mm }
.item { display: grid; grid-template-columns: 26mm 1fr; column-gap: 4mm; margin-bottom: 5mm; break-inside: avoid }
.item .y { color: #8a8a8a }
.item .t { color: #111 }
.item .d { color: #8a8a8a; margin-top: 1mm }
"""

def e(s):
    return html.escape(str(s or ""), quote=True)

def link(text, url):
    return f'<a href="{e(url)}">{e(text)}</a>' if url else e(text)

def render(cv):
    side = [f'<section><div class="name">{e(cv.get("name"))}</div>',
            f'<div class="muted">{e(cv.get("role"))}</div>']
    if cv.get("website"):
        site = cv["website"]
        side.append(f'<div style="margin-top:1mm">{link(site.replace("https://", "").replace("http://", "").rstrip("/"), site if site.startswith("http") else "https://" + site)}</div>')
    if cv.get("status"):
        loc = f'<div class="muted">{e(cv.get("location"))}</div>' if cv.get("location") else ""
        side.append(f'<div class="status"><span class="dot"></span><div>{e(cv["status"])}{loc}</div></div>')
    side.append("</section>")
    if cv.get("languages"):
        rows = "".join(f'<span class="k">{e(l.get("name"))}</span><span>{e(l.get("level"))}</span>' for l in cv["languages"])
        side.append(f'<section><h2>Languages</h2><div class="rows">{rows}</div></section>')
    if cv.get("contact"):
        rows = "".join(f'<span class="k">{e(c.get("label"))}</span><span>{link(c.get("value"), c.get("url"))}</span>' for c in cv["contact"])
        side.append(f'<section><h2>Contact</h2><div class="rows">{rows}</div></section>')

    main = []
    if cv.get("about"):
        main.append('<section><h2>About</h2>' + "".join(f"<p>{e(p)}</p>" for p in cv["about"]) + "</section>")
    for sec in cv.get("sections", []):
        items = "".join(
            f'<div class="item"><div class="y">{e(i.get("years"))}</div><div><div class="t">{link(i.get("title"), i.get("url"))}</div>'
            + (f'<div class="d">{e(i.get("text"))}</div>' if i.get("text") else "") + "</div></div>"
            for i in sec.get("items", []))
        main.append(f'<section><h2>{e(sec.get("title"))}</h2>{items}</section>')

    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(cv.get("name"))} – CV</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>'
            f'<div class="page"><aside>{"".join(side)}</aside><main>{"".join(main)}</main></div></body></html>')

def find_browser():
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    paths = {
        "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
                   "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"],
        "Windows": [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"],
    }.get(platform.system(), [])
    return next((p for p in paths if os.path.exists(p)), None)

def to_pdf(html_path, pdf_path):
    browser = find_browser()
    if not browser:
        return False
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={profile}",
                        f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()],
                       check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Path(pdf_path).exists()

def build(src):
    src = Path(src)
    cv = json.loads(src.read_text(encoding="utf-8"))
    out_html, out_pdf = src.with_suffix(".html"), src.with_suffix(".pdf")
    out_html.write_text(render(cv), encoding="utf-8")
    print(f"wrote {out_html}")
    if to_pdf(out_html, out_pdf):
        print(f"wrote {out_pdf}")
    else:
        print("No Chrome/Chromium/Edge found: open the .html and use Print > Save as PDF.")

# ---------- the questionnaire ----------
def ask(question, default=""):
    hint = f" [{default}]" if default else ""
    answer = input(f"{question}{hint}: ").strip()
    return answer or default

def ask_list(title, fields):
    """Ask for items until the first field is left empty. fields = [(key, question), ...]"""
    print(f"\n{title} (leave the first answer empty to finish)")
    items = []
    while True:
        item = {}
        for i, (key, question) in enumerate(fields):
            item[key] = ask(f"  {question}")
            if i == 0 and not item[key]:
                return items
        items.append(item)

def init():
    print("Answer the questions. Press Enter to skip any of them.\n")
    cv = {"name": ask("Your name"), "role": ask("What you do (e.g. Product designer)"), "website": ask("Website"),
          "status": ask("Status line (e.g. Open to work)"), "location": ask("Location and work mode (e.g. Berlin, remote or hybrid)")}
    print("\nAbout you: one to three short paragraphs. Empty line to finish.")
    cv["about"] = []
    while True:
        p = ask("  Paragraph")
        if not p:
            break
        cv["about"].append(p)
    cv["languages"] = ask_list("Languages", [("name", "Language"), ("level", "Level (e.g. Native, B2)")])
    cv["contact"] = ask_list("Contact lines", [("label", "Label (e.g. Email)"), ("value", "Value"), ("url", "Link (optional, e.g. mailto:you@mail.com)")])
    cv["sections"] = []
    for title, noun in (("Projects", "project"), ("Work Experience", "job"), ("Education", "school or course")):
        items = ask_list(title, [("title", f"Name of the {noun}"), ("years", "Years (e.g. 2024 - Now)"), ("text", "One or two sentences"), ("url", "Link (optional)")])
        if items:
            cv["sections"].append({"title": title, "items": items})
    path = Path(ask("\nSave as", "my-cv.json"))
    path.write_text(json.dumps(cv, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {path}. Edit it by hand any time, then run:  python3 cv.py build {path}")
    if ask("Build it now? (y/n)", "y").lower().startswith("y"):
        build(path)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "init":
        init()
    elif cmd == "build" and len(sys.argv) > 2:
        build(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(0 if cmd in ("", "-h", "--help") else 2)
