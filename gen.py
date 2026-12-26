"""Membuat semua SVG profil. Di GitHub Actions data diambil langsung dari API GitHub."""
import json, os, random, urllib.request
from html import escape
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open("data.json"))
random.seed(26)

def fetch():
    token = os.environ.get("GH_TOKEN")
    if not token:
        return
    q = """query($u:String!){user(login:$u){followers{totalCount}following{totalCount}
    repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": os.environ.get("GH_USER", "AW2606")}}).encode(),
        {"Authorization": "bearer " + token})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    c = u["contributionsCollection"]["contributionCalendar"]
    lv = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)
    D.update(total=c["totalContributions"], followers=u["followers"]["totalCount"],
             following=u["following"]["totalCount"], repos=u["repositories"]["totalCount"],
             cal=[[lv[d["contributionLevel"]] for d in w["contributionDays"]] for w in c["weeks"]])
    json.dump(D, open("data.json", "w"), separators=(",", ":"))

THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", text="#e6edf3", mute="#8b949e",
                 lv=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]),
    "light": dict(bg="#ffffff", line="#d0d7de", text="#1f2328", mute="#59636e",
                  lv=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "D": "11110 10001 10001 10001 10001 10001 11110",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "11111 00100 00100 00100 00100 00100 11111",
    "T": "11111 00100 00100 00100 00100 00100 00100", "Y": "10001 10001 01010 00100 00100 00100 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "R": "11110 10001 10001 11110 10100 10010 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
}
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
@media (prefers-reduced-motion:reduce){{.p,.r{{animation:none}}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['line']}"/>
{body}</svg>'''
    open(f"assets/{name}-{theme}.svg", "w").write(svg)

def title(t, name, cmd):
    return sq(28, 26, 12, t["lv"][3]) + txt(50, 37, name, t["text"], 17, 'font-weight="bold"') + txt(60 + len(name)*11, 37, cmd, t["mute"], 14)

def hero(th, t):
    b = []
    for y, row in enumerate(D["avatar"]):
        for x, c in enumerate(row):
            if c:
                b.append(sq(34 + x*6, 34 + y*6, 5.3, c, (x + y)*.016 + random.random()*.25))
    for line, word in enumerate(["ADHITYA", "WARMAN"]):
        for i, ch in enumerate(word):
            for r, row in enumerate(FONT[ch].split()):
                for c, bit in enumerate(row):
                    x = 390 + (i*6 + c)*13.6
                    y = 48 + line*112 + r*13.6
                    if bit == "1":
                        col = t["lv"][random.choice([2, 3, 3, 4, 4])]
                        b.append(sq(x, y, 11.6, col, .5 + (i*6 + c)*.035 + line*.5 + r*.02))
    b.append(txt(390, 300, "> Web developer · TypeScript & Python", t["text"], 19, delay=2.2))
    b.append(txt(390, 330, '"Terkadang, diam adalah jawaban paling lantang"', t["mute"], 15, delay=2.6))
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
    for c, week in enumerate(D["cal"][-53:]):
        for r, v in enumerate(week):
            b.append(sq(30 + c*17.8, 150 + r*17.8, 14, t["lv"][v], .6 + c*.04 + r*.03))
    save("activity", th, 300, "".join(b))

def stack(th, t):
    items = [("TypeScript", 5), ("JavaScript", 4), ("HTML", 5), ("CSS", 4), ("Python", 3), ("Git", 4)]
    b = [title(t, "stack", "ls ~/skills")]
    for i, (n, _) in enumerate(items):
        x, y = 30 + (i % 3)*320, 70 + (i // 3)*52
        b.append(f'<g class="r" style="animation-delay:{.2+i*.15:.2f}s"><rect x="{x}" y="{y}" width="296" height="38" rx="8" fill="none" stroke="{t["line"]}"/>')
        b.append("".join(sq(x + 14 + (k % 2)*9, y + 11 + (k // 2)*9, 7, t["lv"][2 + (k + i) % 3]) for k in range(4)))
        b.append(txt(x + 44, y + 24, n, t["text"], 15) + "</g>")
    save("stack", th, 185, "".join(b))

PROJECTS = [("Novel", "HTML", "#e34c26", "AW2606"), ("adhitya-portfolio", "TypeScript", "#3178c6", "AW2606"),
            ("posyandu", "TypeScript", "#3178c6", "AW2606"), ("waskita", "TypeScript", "#3178c6", "AW2606"),
            ("aistell-backup", "TypeScript", "#3178c6", "AW2606"), ("GCS-TD2026", "TypeScript", "#3178c6", "benediktus-sm")]

def projects(th, t):
    for i, (n, lang, col, owner) in enumerate(PROJECTS):
        b = [txt(24, 42, n, t["lv"][3], 22, 'font-weight="bold"'), txt(24, 70, f"github.com/{owner}", t["mute"], 14),
             f'<circle cx="30" cy="98" r="6" fill="{col}"/>', txt(44, 103, lang, t["text"], 14)]
        for c in range(9):
            for r in range(5):
                b.append(sq(340 + c*15, 30 + r*15, 12, t["lv"][random.choice([0, 0, 1, 2, 3, 4])], (c + r)*.09 + i*.15))
        save(f"project-{n}", th, 128, "".join(b), w=495)

def pic(n, w="100%"):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{n}-dark.svg"><img src="assets/{n}-light.svg" width="{w}" alt="{n}"></picture>'

def readme():
    cards = "\n".join(f'<a href="https://github.com/{o}/{n}">{pic("project-" + n, "49%")}</a>' for n, _, _, o in PROJECTS)
    mail = "adhityawarman20060426@gmail.com"
    open("README.md", "w").write(f'''<div align="center">

{pic("hero")}

{pic("about")}

{pic("activity")}

{pic("stack")}

{cards}

<sub>📫 <a href="mailto:{mail}">{mail}</a></sub>

</div>
''')

fetch()
for th, t in THEMES.items():
    for f in (hero, about, activity, stack, projects):
        f(th, t)
readme()
