"""Membuat semua SVG profil. Di GitHub Actions data diambil langsung dari API GitHub."""
import base64, json, os, random, urllib.request
from html import escape
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open("data.json"))
C = json.load(open("config.json", encoding="utf-8"))
USER = "AW2606"
random.seed(26)

def fetch():
    token = os.environ.get("GH_TOKEN")
    if not token:
        return
    q = """query($u:String!){user(login:$u){avatarUrl(size:104) followers{totalCount}following{totalCount}
    repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount nodes{nameWithOwner primaryLanguage{name color}}}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": os.environ.get("GH_USER", USER)}}).encode(),
        {"Authorization": "bearer " + token})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    c = u["contributionsCollection"]["contributionCalendar"]
    lv = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)
    for r in u["repositories"]["nodes"]:
        p = r["primaryLanguage"] or {}
        D["repo"][r["nameWithOwner"]] = [p.get("name", ""), p.get("color") or "#8b949e"]
    D["foto"] = base64.b64encode(urllib.request.urlopen(u["avatarUrl"]).read()).decode()
    D.update(total=c["totalContributions"], followers=u["followers"]["totalCount"],
             following=u["following"]["totalCount"], repos=u["repositories"]["totalCount"],
             cal=[[lv[d["contributionLevel"]] for d in w["contributionDays"]] for w in c["weeks"]])
    json.dump(D, open("data.json", "w"), separators=(",", ":"))

ACCENT = {
    "merah": (["#4c1014", "#8e1519", "#d1242f", "#ff5a52"], ["#ffc1bc", "#ff8182", "#cf222e", "#82071e"]),
    "hijau": (["#0e4429", "#006d32", "#26a641", "#39d353"], ["#9be9a8", "#40c463", "#30a14e", "#216e39"]),
    "biru": (["#0c2d6b", "#1158c7", "#388bfd", "#79c0ff"], ["#b6e3ff", "#54aeff", "#0969da", "#0a3069"]),
    "ungu": (["#31135e", "#6e40c9", "#a371f7", "#d2a8ff"], ["#e2c5ff", "#c297ff", "#8250df", "#512a97"]),
    "emas": (["#4d2d00", "#9e6a03", "#d29922", "#f2cc60"], ["#fae17d", "#d4a72c", "#9a6700", "#633c01"]),
}
dark, light = ACCENT.get(C["warna"], ACCENT["merah"])
THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", text="#e6edf3", mute="#8b949e", lv=["#161b22"] + dark),
    "light": dict(bg="#ffffff", line="#d0d7de", text="#1f2328", mute="#59636e", lv=["#ebedf0"] + light),
}
FONT = {w[0]: ' '.join(w[1+i*5:6+i*5] for i in range(7)) for w in '''A01110100011000111111100011000110001 B11110100011000111110100011000111110 C01110100011000010000100001000101110 D11110100011000110001100011000111110 E11111100001000011110100001000011111 F11111100001000011110100001000010000 G01110100011000010111100011000101110 H10001100011000111111100011000110001 I11111001000010000100001000010011111 J00111000100001000010000101001001100 K10001100101010011000101001001010001 L10000100001000010000100001000011111 M10001110111010110101100011000110001 N10001110011010110011100011000110001 O01110100011000110001100011000101110 P11110100011000111110100001000010000 Q01110100011000110001101011001001101 R11110100011000111110101001001010001 S01111100001000001110000010000111110 T11111001000010000100001000010000100 U10001100011000110001100011000101110 V10001100011000110001100010101000100 W10001100011000110101101011101110001 X10001100010101000100010101000110001 Y10001100010101000100001000010000100 Z11111000010001000100010001000011111'''.split()}
FONT[' '] = ' '.join(['00000']*7)
W = 1000

def sq(x, y, s, fill, delay=None, cls="p"):
    a = f' class="{cls}" style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{s*.2:.1f}" fill="{fill}"{a}/>'

def txt(x, y, s, fill, size=14, extra="", delay=None):
    a = f' class="r" style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}{a}>{escape(s)}</text>'

def save(name, theme, h, body, w=W):
    t = THEMES[theme]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<style>text{{font-family:ui-monospace,SFMono-Regular,Consolas,'DejaVu Sans Mono',monospace}}
.p{{animation:p 12s ease-out infinite both;transform-box:fill-box;transform-origin:center}}
@keyframes p{{0%{{opacity:0;transform:scale(0)}}6%{{opacity:1;transform:scale(1.35)}}9%,90%{{opacity:1;transform:scale(1)}}96%,100%{{opacity:0;transform:scale(0)}}}}
.r{{animation:r 12s ease-out infinite both}}
@keyframes r{{0%{{opacity:0;transform:translateX(-14px)}}7%,90%{{opacity:1;transform:none}}96%,100%{{opacity:0}}}}
.n{{animation:in .6s ease-out both,wave 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes in{{from{{transform:scale(0)}}to{{transform:scale(1)}}}}
@keyframes wave{{0%,70%,100%{{filter:none}}80%{{filter:brightness(1.9)}}}}
@media (prefers-reduced-motion:reduce){{.p,.r,.n{{animation:none}}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['line']}"/>
{body}</svg>'''
    open(f"assets/{name}-{theme}.svg", "w", encoding="utf-8").write(svg)

def title(t, name, cmd):
    return sq(28, 26, 12, t["lv"][3]) + txt(50, 37, name, t["text"], 17, 'font-weight="bold"') + txt(60 + len(name)*11, 37, cmd, t["mute"], 14)

def typing(t, x, y, lines):
    out, n = [], len(lines)
    for i, line in enumerate(lines):
        w, a, dur = len(line)*11.6 + 20, i/n, n*4
        k = f"0;{a:.4f};{a + .35/n:.4f};{a + .9/n:.4f};{a + .999/n:.4f};1"
        out.append(f'<clipPath id="c{i}"><rect x="{x}" y="{y-22}" height="30" width="0"><animate attributeName="width" dur="{dur}s" repeatCount="indefinite" keyTimes="{k}" values="0;0;{w};{w};0;0"/></rect></clipPath>')
        out.append(f'<g clip-path="url(#c{i})">' + txt(x, y, "> " + line + "_", t["text"], 19) + "</g>")
    return "".join(out)

def hero(th, t):
    b = []
    if D.get("foto"):
        kind = "png" if D["foto"].startswith("iVBOR") else "jpeg"
        gaps = "".join(f"M{34 + i*6} 34v312M34 {34 + i*6}h312" for i in range(1, 52))
        b.append(f'<clipPath id="pp"><circle cx="190" cy="190" r="156"/></clipPath><g clip-path="url(#pp)">'
                 f'<image x="34" y="34" width="312" height="312" preserveAspectRatio="xMidYMid slice" style="image-rendering:pixelated" href="data:image/{kind};base64,{D["foto"]}"/>'
                 f'<path d="{gaps}" stroke="{t["bg"]}" stroke-width=".7"/></g>')
    else:
        for y, row in enumerate(D["avatar"]):
            for x, c in enumerate(row):
                if c:
                    b.append(sq(34 + x*6, 34 + y*6, 5.3, c, (x + y)*.016 + random.random()*.25, "n"))
    b.append(f'<rect x="34" y="34" width="312" height="3" fill="{t["lv"][4]}" opacity=".7"><animate attributeName="y" values="34;343;34" dur="5s" repeatCount="indefinite"/></rect>')
    words = [w.upper() for w in C["nama"]][:2]
    cell = min(13.6, 570 / max(len(w)*6 - 1 for w in words))
    for line, word in enumerate(words):
        for i, ch in enumerate(word):
            for r, row in enumerate(FONT.get(ch, FONT[" "]).split()):
                for c, bit in enumerate(row):
                    if bit == "1":
                        col = t["lv"][random.choice([2, 3, 3, 4, 4])]
                        b.append(sq(390 + (i*6 + c)*cell, 48 + line*112 + r*cell, round(cell - 2, 1), col, .5 + (i*6 + c)*.04 + line*.5, "n"))
    b.append(typing(t, 390, 300, C["tagline"]))
    b.append(txt(390, 334, '"' + C["motto"] + '"', t["mute"], 15))
    save("hero", th, 380, "".join(b))

def about(th, t):
    rows = [("a1f26e0", "(HEAD -> main) ", "terus belajar dan membangun"),
            ("9c4d2b7", "", "ikut mengerjakan GCS UAV 2026"),
            ("7e81a3f", "", "membangun waskita & posyandu dengan TypeScript"),
            ("4b0c9d5", "", "menyusun adhitya-portfolio"),
            ("1d5f8a2", "", "menulis Novel dengan HTML"),
            ("0000001", "", "init: Adhitya Warman")]
    b = [title(t, "about", "git log --graph"), f'<line x1="36" y1="72" x2="36" y2="242" stroke="{t["lv"][2]}" stroke-width="2"/>']
    for i, (h, head, msg) in enumerate(rows):
        y, d = 72 + i*34, .3 + i*.35
        b.append(sq(30, y - 6, 12, t["lv"][4 if i == 0 else 3], d))
        b.append(f'<text x="60" y="{y+5}" font-size="15" class="r" style="animation-delay:{d:.2f}s" xml:space="preserve"><tspan fill="{t["mute"]}">{h} </tspan><tspan fill="{t["lv"][3]}" font-weight="bold">{escape(head)}</tspan><tspan fill="{t["text"]}">{escape(msg)}</tspan></text>')
    save("about", th, 270, "".join(b))

def activity(th, t):
    b = [title(t, "activity", "setahun terakhir")]
    for i, (k, v) in enumerate([("kontribusi", D["total"]), ("repositori", D["repos"]), ("followers", D["followers"]), ("following", D["following"])]):
        x = 30 + i*240
        b.append(txt(x, 98, str(v), t["lv"][3], 40, 'font-weight="bold"', delay=.2 + i*.2))
        b.append(txt(x, 122, k, t["mute"], 14, delay=.3 + i*.2))
    cal, path, n = D["cal"][-53:], [], 0
    total = sum(len(w) for w in cal)
    dur, run = 20, .85
    for c, week in enumerate(cal):
        for r in (range(len(week)) if c % 2 == 0 else reversed(range(len(week)))):
            x, y, col = 30 + c*17.8, 150 + r*17.8, t["lv"][week[r]]
            eat = ""
            if week[r]:
                eat = f'<animate attributeName="fill" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" values="{col};{t["lv"][0]}" keyTimes="0;{max(n/(total-1)*run, .001):.4f}"/>'
            b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="14" height="14" rx="3" fill="{col}">{eat}</rect>')
            path.append(f"{x+7:.1f},{y+7:.1f}")
            n += 1
    step = dur*run/(total-1)
    for k in reversed(range(6)):
        s = 16 - k*1.4
        b.append(f'<rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="4" fill="{t["text"] if k == 0 else t["lv"][4]}"><animateMotion dur="{dur}s" repeatCount="indefinite" begin="-{dur - k*step:.3f}s" path="M{" L".join(path)}" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{run};1"/></rect>')
    save("activity", th, 300, "".join(b))

def stack(th, t):
    b = [title(t, "stack", "ls ~/skills")]
    items = C["skill"]
    for i, n in enumerate(items):
        x, y = 30 + (i % 4)*238, 66 + (i // 4)*52
        b.append(f'<g class="r" style="animation-delay:{.2+i*.12:.2f}s"><rect x="{x}" y="{y}" width="226" height="38" rx="8" fill="none" stroke="{t["line"]}"/>')
        b.append("".join(sq(x + 14 + (k % 2)*9, y + 11 + (k // 2)*9, 7, t["lv"][2 + (k + i) % 3]) for k in range(4)))
        b.append(txt(x + 44, y + 24, n, t["text"], 15) + "</g>")
    y = 66 + ((len(items) + 3) // 4)*52 + 14
    count = {}
    for key, (lang, col) in D["repo"].items():
        if lang and key.startswith(USER + "/"):
            count[(lang, col)] = count.get((lang, col), 0) + 1
    top = sorted(count.items(), key=lambda kv: -kv[1])[:6]
    total, x = sum(v for _, v in top) or 1, 30
    for i, ((lang, col), v) in enumerate(top):
        w = 940*v/total
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w-3, 2):.1f}" height="12" rx="3" fill="{col}"><animate attributeName="width" from="0" to="{max(w-3, 2):.1f}" dur="1.2s" fill="freeze"/></rect>')
        lx = 30 + i*158
        b.append(f'<circle cx="{lx+5}" cy="{y+34}" r="5" fill="{col}"/>' + txt(lx + 16, y + 39, f"{lang} {v*100/total:.0f}%", t["mute"], 13))
        x += w
    save("stack", th, y + 60, "".join(b))

def projects_list():
    out = []
    for line in open("proyek.txt", encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line if "/" in line else f"{USER}/{line}")
    return out

def projects(th, t):
    for i, key in enumerate(projects_list()):
        owner, n = key.split("/")
        lang, col = D["repo"].get(key, ["", "#8b949e"])
        short = n if len(n) <= 22 else n[:21] + "…"
        b = [txt(24, 42, short, t["lv"][3], 19, 'font-weight="bold"'), txt(24, 70, f"github.com/{owner}", t["mute"], 14),
             f'<circle cx="30" cy="98" r="6" fill="{col}"/>', txt(44, 103, lang or "Lainnya", t["text"], 14)]
        for c in range(9):
            for r in range(3):
                b.append(sq(340 + c*15, 70 + r*15, 12, t["lv"][random.choice([0, 0, 1, 2, 3, 4])], (c + r)*.09 + i*.15))
        save(f"project-{n}", th, 128, "".join(b), w=495)

def pic(n, w="100%"):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{n}-dark.svg"><img src="assets/{n}-light.svg" width="{w}" alt="{n}"></picture>'

def readme():
    cards = "\n".join(f'<a href="https://github.com/{k}">{pic("project-" + k.split("/")[1], "49%")}</a>' for k in projects_list())
    parts = "\n\n".join(pic(n) for n in ("hero", "about", "activity", "stack"))
    open("README.md", "w", encoding="utf-8").write(f'<div align="center">\n\n{parts}\n\n{cards}\n\n</div>\n')

fetch()
os.makedirs("assets", exist_ok=True)
for old in os.listdir("assets"):
    if old.startswith("project-"):
        os.remove("assets/" + old)
for th, t in THEMES.items():
    for f in (hero, about, activity, stack, projects):
        f(th, t)
readme()
