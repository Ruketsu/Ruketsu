"""Сборка профиля в стиле пиксельной RPG.

Запуск: python build.py newyear  или  python build.py classic
Стек правится в stack.json, тексты и проекты ниже. Скрипт рисует картинки обоих
видов в themes/ и кладёт выбранный вид в README.md и README.ru.md.
"""
import base64
import json
import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
STACK = json.loads((ROOT / "stack.json").read_text(encoding="utf-8"))
W = 860
M = 400  # ширина картинок для телефона
FONT = "'Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
BULBS = ["#ff5d6c", "#ffd166", "#5be09a", "#6cc8ff", "#d79bff"]

THEMES = {
    "classic": {"edge": "#a98bff", "mid": "#2a1f4d", "bg": "#07060f", "slot": "#120c26", "title": "#ff9cf0",
                "text": "#ffffff", "soft": "#b9addf", "manual": "#ff8ae2", "agents": "#6fb0ff", "ring": "C58CFF"},
    "newyear": {"edge": "#7fd4ff", "mid": "#143a4d", "bg": "#050b12", "slot": "#0a1822", "title": "#ffd166",
                "text": "#ffffff", "soft": "#a9cbe0", "manual": "#4fe3a0", "agents": "#ff6b81", "ring": "FFD166"},
}


def asset(name, mime):
    return f"data:{mime};base64," + base64.b64encode((ROOT / "assets" / name).read_bytes()).decode()


CAT, ZZZ = asset("cat.jpg", "image/jpeg"), asset("z.png", "image/png")

T = {
    "ru": {
        "name": "Амир Гайсин",
        "hero": "Персонаж",
        "greet": "С Новым 2027 годом!",
        "stats": [("Класс", "ML-инженер"), ("Оружие", "Python"), ("Магия", "LLM и RAG"),
                  ("Напарник", "ИИ-агент"), ("Гильдия", "Ruketsu"), ("Ищет", "стажировку")],
        "manual": "Навыки: без ИИ", "agents": "Навыки: с ИИ-агентами",
        "say": ["Пишу на Python: ML, данные, бэкенд. Работаю с LLM: RAG, векторный поиск,",
                "локальные модели. Вместе с ИИ-агентами делаю приложения для ПК и Android",
                "и инструменты для игровых серверов и турниров."],
        "quests": "Задания: проекты", "side": "Побочные задания: приватные проекты",
        "langs": "Инвентарь: языки в публичных проектах", "langs_m": "Инвентарь: языки", "trophies": "Трофеи",
        "lang": "[English]({en}) &nbsp;✦&nbsp; **Русский**",
    },
    "en": {
        "name": "Amir Gaisin",
        "hero": "Character",
        "greet": "Happy New Year 2027!",
        "stats": [("Class", "ML Engineer"), ("Weapon", "Python"), ("Magic", "LLM and RAG"),
                  ("Partner", "AI agent"), ("Guild", "Ruketsu"), ("Seeking", "internship")],
        "manual": "Skills: without AI", "agents": "Skills: with AI agents",
        "say": ["I write Python for ML, data and backends. I work with LLMs: RAG, vector search,",
                "local models. Together with AI agents I build desktop and Android apps",
                "and tools for game servers and tournaments."],
        "quests": "Quests: projects", "side": "Side quests: private projects",
        "langs": "Inventory: languages in public projects", "langs_m": "Inventory: languages", "trophies": "Trophies",
        "lang": "**English** &nbsp;✦&nbsp; [Русский]({ru})",
    },
}

# пиксельные значки заданий
ICONS = {
    "star": ("#c58cff", ["....##....", "....##....", "...#oo#...", "####oo####", ".#oooooo#.", "..#oooo#..", "..#oooo#..", ".#oo##oo#.", ".##....##."]),
    "party": ("#6fb0ff", ["..##...##.", "..##...##.", "..........", ".####.####", ".#oo#.#oo#", ".#oo#.#oo#", ".####.####", "..##...##."]),
    "book": ("#6fb0ff", ["..........", ".####.###.", "#ooo##ooo#", "#o##.#.#o#", "#ooo##ooo#", "#o##.#.#o#", "#ooo##ooo#", "#ooo##ooo#", ".########.", "..........."]),
    "note": ("#ff8ae2", ["...######.", "...#oooo#.", "...######.", "...#....#.", "...#....#.", "...#....#.", ".###..###.", "#oo#.#oo#.", "#oo#.#oo#.", ".##...##.."]),
    "chart": ("#a98bff", ["........##", "........##", "....##..##", "....##..##", "....##..##", ".##.##..##", ".##.##..##", ".##.##..##", "..........", "##########"]),
    "flask": ("#7ff0e0", ["..######..", "...#..#...", "...#..#...", "...#..#...", "..#....#..", ".#oooooo#.", "#oooooooo#", "#oooooooo#", "#oooooooo#", ".########."]),
}

# файл, значок, репозиторий, технологии, (заголовок и описание) ru и en
QUESTS = [
    ("rag", "book", None, ["Python", "Go", "Qdrant", "PostgreSQL", "Ollama", "Docker"],
     ("Локальная RAG-система", "Командное задание. ИИ-ассистент по документам компании, без облаков.",
      "Гибридный поиск, реранкер, ответы с цитатами, доступ по отделам."),
     ("Local RAG system", "Party quest. AI assistant for company documents, no cloud.",
      "Hybrid search, reranker, answers with quotes, per-department access.")),
    ("sonora", "note", "sonora", ["Rust", "Tauri 2", "Kotlin"],
     ("Sonora", "Плеер для Яндекс Музыки, VK Музыки, SoundCloud и своих файлов.",
      "Общие плейлисты, волна без интернета, живой питомец. Windows и Android."),
     ("Sonora", "Player for Yandex Music, VK Music, SoundCloud and local files.",
      "Shared playlists, offline mix, a dancing pet. Windows and Android.")),
    ("dota-meta", "chart", "dota-meta", ["TypeScript", "React", "Tauri 2"],
     ("Dota Meta", "Статистика Dota 2 по патчу и турнирам. Windows и Android.",
      "Разбор соперника, драфт, пул героев. Данные обновляются 4 раза в сутки."),
     ("Dota Meta", "Dota 2 patch and tournament stats. Windows and Android.",
      "Opponent report, draft, hero pool. Data updates 4 times a day.")),
    ("people-playground-ru", "flask", "people-playground-ru", ["C#", "Unity"],
     ("People Playground RU", "Русификатор People Playground 1.28: интерфейс, предметы, описания.",
      "Установщик сам находит игру в Steam."),
     ("People Playground RU", "Russian translation of People Playground 1.28.",
      "Interface, items, descriptions. Installer finds the game in Steam.")),
]
SIDE = [
    ("MC Panel", "панель Minecraft-сервера: моды, плагины, миры, бэкапы", "Minecraft server panel: mods, plugins, worlds, backups"),
    ("RCON DT2", "автосоздание лобби Dota 2 для турниров", "automatic Dota 2 lobbies for tournaments"),
    ("TuneBox", "плеер локальной музыки для Android", "local music player for Android"),
    ("New Year Pack", "новогодний ресурспак мобов для Minecraft", "holiday mob resource pack for Minecraft"),
]

# доля кода в публичных репозиториях без профиля, %, по данным GitHub на 26.12.2026
LANGS = [("TypeScript", 35, "#6fb0ff"), ("Kotlin", 35, "#c58cff"), ("Rust", 22, "#ff9b6b"),
         ("CSS", 5, "#ff8ae2"), ("C#", 1, "#4fe3a0"), ("Python", 1, "#ffd166")]
# значок, (заголовок и описание) ru и en
TROPHIES = [
    ("star", ("Sonora в релизе", "Плеер для ПК и Android"), ("Sonora released", "Player for PC and Android")),
    ("star", ("Dota Meta в релизе", "Данные обновляются сами"), ("Dota Meta released", "Data updates by itself")),
    ("party", ("Командный рейд", "RAG-система в команде"), ("Party raid", "RAG system built in a team")),
    ("flask", ("Русификатор выпущен", "People Playground 1.28"), ("Translation released", "People Playground 1.28")),
]

WALK = (".f{visibility:hidden;animation:f .64s linear infinite}.f0{visibility:visible}.f1{animation-delay:-.48s}"
        ".f2{animation-delay:-.32s}.f3{animation-delay:-.16s}"
        "@keyframes f{0%,24.9%{visibility:visible}25%,100%{visibility:hidden}}")
BLINK = ".c{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}"
GARLAND = ".b{animation:b 2.4s steps(2) infinite}@keyframes b{50%{opacity:.3}}"


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def text(x, y, s, size, fill, bold=False, anchor="start"):
    weight = ' font-weight="700"' if bold else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{weight}>{escape(s)}</text>'


def svg(h, body, label, css="", w=W):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" role="img" '
            f'aria-label="{escape(label)}" font-family="{FONT}" shape-rendering="crispEdges"><style>{GARLAND}{css}'
            f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n")


def neon(x, y, w, h, color, fill="none", r=8):
    """Светящаяся рамка: широкие прозрачные обводки под тонкой яркой."""
    o = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"/>' if fill != "none" else ""
    for sw, op in ((9, .1), (5, .22), (2, 1)):
        o += f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{op}"/>'
    return f'<g shape-rendering="auto">{o}</g>'


def lights(x, y, w, start=0):
    """Неоновая гирлянда по верхней рамке."""
    out, n = "", start
    for i in range(int(w // 30)):
        cx, cy, c = x + 14 + i * 30, y + (4 if i % 2 else 0), BULBS[n % 5]
        out += (f'<g class="b" style="animation-delay:-{n % 4 * .6:.1f}s"><circle cx="{cx:g}" cy="{cy:g}" r="8" fill="{c}" opacity=".18"/>'
                f'<circle cx="{cx:g}" cy="{cy:g}" r="5" fill="{c}" opacity=".35"/><circle cx="{cx:g}" cy="{cy:g}" r="2.6" fill="{c}"/></g>')
        n += 1
    return f'<g shape-rendering="auto">{out}</g>'


def snowcap(x, y, w, seed):
    """Сугробы на верхней кромке рамки."""
    r, sx, o = random.Random(seed), x, ""
    while sx < x + w - 8:
        sw = min(r.choice((16, 26, 38, 54)), x + w - sx)
        top = r.choice((3, 4, 6))
        o += f'<rect x="{sx:g}" y="{y - top:g}" width="{sw:g}" height="{top + r.choice((3, 5, 7))}" rx="3"/>'
        sx += sw - 3
    return f'<g shape-rendering="auto" fill="#eaf7ff">{o}</g>'


def flakes(w, h, n, seed=3):
    """Падающий снег поверх картинки."""
    r, o = random.Random(seed), ""
    for _ in range(n):
        d = r.uniform(9, 18)
        o += rect(r.randrange(8, w - 8), -4, 3, 3, "#ffffff", f' class="w" style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"')
    return o, f".w{{opacity:.45;animation:w linear infinite}}@keyframes w{{to{{transform:translate(14px,{h:g}px)}}}}@media (prefers-reduced-motion:reduce){{.w{{display:none}}}}"


def pixels(px, x0, y0, size):
    """Пиксели из словаря (x, y): цвет, соседние одного цвета сливаются в полоску."""
    o, seen = "", set()
    for x, y in sorted(px, key=lambda q: (q[1], q[0])):
        if (x, y) in seen:
            continue
        w = 1
        while px.get((x + w, y)) == px[x, y]:
            seen.add((x + w, y))
            w += 1
        o += rect(x0 + x * size, y0 + y * size, w * size, size, px[x, y])
    return o


def fir(x, base, tiers, seed):
    """Пышная пиксельная ёлка: ярусы веток, снег, гирлянда и звезда."""
    r, px, y = random.Random(seed), {}, 0
    for t in range(tiers):
        top, rows = 1 + t * 1.5, 6 + t
        for k in range(rows):
            half = round(top + k * (1 + t * .12))
            for a in range(-half, half + 1):
                shade = "#2fa873" if a < -half * .35 else "#1b7a54" if a < half * .4 else "#0f5239"
                px[a, y + k] = shade
            px[-half, y + k] = px[half, y + k] = "#63f0b0"
        for a in range(-half, half + 1):   # зубчатый низ яруса
            if a % 3 == 0:
                px[a, y + rows] = "#63f0b0" if abs(a) > half - 2 else "#1b7a54"
            elif a % 3 == 1 and t < tiers - 1:
                px[a, y + rows] = "#0a3a29"
        for a in (-half, -half + 1, -half + 2, half - 1, half):   # снег на концах веток
            px[a, y + rows - 1] = "#ffffff"
        px[-half + 1, y + rows - 2] = px[half - 1, y + rows - 2] = "#dff2ff"
        y += rows - 1
    h = y + 2
    for k in range(h, h + 3):
        for a in (-1, 0, 1):
            px[a, k] = "#8a5a34" if a < 1 else "#5f3c22"
    size, y0 = 1.5, base - (h + 3) * 1.5
    o = (f'<ellipse cx="{x}" cy="{y0 + h * .85:g}" rx="{h * .72:g}" ry="{h * .95:g}" fill="url(#fg)" shape-rendering="auto"/>'
         + pixels(px, x, y0, size))
    n = 0
    for k in range(5, h - 2, 4):   # огоньки гирлянды по диагонали
        inner = [a for a in range(-20, 21) if (a, k) in px]
        for a in range(inner[0] + 2, inner[-1] - 1, 5):
            c, yy = BULBS[n % 5], k + round((a - inner[0]) * .18)
            if (a, yy) in px:
                o += rect(x + a * size, y0 + yy * size, 3, 3, c, f' class="b" style="animation-delay:-{n % 4 * .6:.1f}s"')
            n += 1
    star = {(0, -4): 1, (-1, -3): 1, (0, -3): 1, (1, -3): 1, (-2, -2): 1, (-1, -2): 1, (0, -2): 1, (1, -2): 1, (2, -2): 1, (-1, -1): 1, (0, -1): 1, (1, -1): 1}
    return (o + f'<circle cx="{x + .75:g}" cy="{y0 - 3:g}" r="11" fill="url(#sg)" shape-rendering="auto"/>'
            + pixels({k: "#ffd166" for k in star}, x, y0, size))


GLOWS = "<defs>" + "".join(
    f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    for i, c, o in (("fg", "#4fe3a0", .45), ("hg", "#ff4d68", .5), ("sg", "#ffd166", .7))) + "</defs>"

# шапка надета на левое ухо кота
HAT_ROWS = ["......rrrrr.....", "....rrhhrrrrr...", "...rrhrrrrrrrd..", "..rrrrrrrrrrrd..", ".rrrdrrrrrrrrrd.",
            "wwwdrrhrrrrrrrd.", "wwwdrhrrrrrrrrdd", "swwdrrrrrrrrrrdd", "..wwwwwwwwwwwwww", "..wwwwwwwwwwwwws", "...ssssssssssss."]
HAT_COLORS = {"r": "#ff4d68", "h": "#ff9aa8", "d": "#b3243f", "w": "#ffffff", "s": "#c3d6ee"}
HAT = ('<g transform="rotate(-9 122 92)"><ellipse cx="121" cy="86" rx="27" ry="21" fill="url(#hg)" shape-rendering="auto"/>'
       + pixels({(i, j): HAT_COLORS[c] for j, row in enumerate(HAT_ROWS) for i, c in enumerate(row) if c != "."}, 105.5, 75, 1.9) + "</g>")


def box(th, x, y, w, h, title="", snowy=False, seed=1, lamps=True):
    out = neon(x + 1, y + 1, w - 2, h - 2, th["edge"], th["bg"])
    tw = len(title) * 9 + 24 if title else 0
    if snowy:
        sx = x + tw + 24 if title else x + 8
        out += (lights(sx - 6, y + 9, x + w - sx - 2, seed) if lamps else "") + snowcap(sx, y + 1, x + w - 8 - sx, seed)
    if title:
        out += rect(x + 18, y - 4, tw, 12, th["bg"]) + text(x + 18 + tw / 2, y + 6, title, 14, th["title"], True, "middle")
    return out


def item(i, lang):
    return i[lang] if isinstance(i, dict) else i


def skills(th, kind, lang, y, ny):
    x0, right = 290, 840
    body, yy = "", y + 30
    for row in STACK[kind]:
        body += text(x0, yy + 17, row[lang], 13, th[kind], True)
        x = x0 + 104
        for i in row["items"]:
            s = item(i, lang)
            w = round(len(s) * 7.8 + 16)
            if x + w > right:
                x, yy = x0 + 104, yy + 31
            body += rect(x, yy, w, 25, th[kind]) + rect(x + 2, yy + 2, w - 4, 21, th["slot"])
            body += text(x + w / 2, yy + 17, s, 13, th["text"], False, "middle")
            x += w + 6
        yy += 32
    h = yy - y + 10
    return box({**th, "edge": th[kind], "title": th[kind]}, 272, y, 584, h, T[lang][kind], ny, 5 if kind == "manual" else 9) + body, y + h


def portrait(theme):
    """Спящий неоновый кот: дышит, мерцает, над ним всплывают z."""
    th, ny = THEMES[theme], theme == "newyear"
    o = rect(22, 44, 216, 144, "#000000") + f'<g class="n"><image x="22" y="44" width="216" height="144" href="{CAT}"/>{HAT if ny else ""}</g>'
    for i in range(3):
        o += f'<image class="z" x="171" y="86" width="11" height="14" style="animation-delay:-{i * .9:.1f}s" href="{ZZZ}"/>'
    css = (".n{transform-origin:130px 149px;animation:n 3.4s ease-in-out infinite,m 6.8s steps(1) infinite}"
           "@keyframes n{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.035)}}"
           "@keyframes m{0%,100%{opacity:1}61%{opacity:.7}62.5%{opacity:1}64%{opacity:.78}65.5%{opacity:1}}"
           ".z{opacity:0;transform-origin:176px 93px;animation:z 2.7s linear infinite}"
           "@keyframes z{0%{opacity:0;transform:none}15%{opacity:1}70%{opacity:.9}100%{opacity:0;transform:translate(38px,-38px) scale(.6)}}"
           "@media (prefers-reduced-motion:reduce){.z{opacity:1}}")
    if ny:
        r = random.Random(7)
        for _ in range(12):
            d = r.uniform(6, 11)
            o += rect(28 + 3 * r.randrange(67), 47, 2, 2, "#cfd8ff", f' class="s" style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"')
        css += ".s{opacity:.8;animation:s linear infinite}@keyframes s{to{transform:translateY(136px)}}"
        o += '<path d="M22 188V176Q50 168 80 175T140 174T196 176T238 172V188Z" fill="#dff2ff" shape-rendering="auto"/>'
        o += GLOWS + fir(45, 181, 3, 1) + fir(211, 181, 4, 2) + lights(20, 53, 216)
    return o + neon(22, 44, 216, 144, th["edge"], r=5), css


def hero(theme, lang):
    th, t, ny = THEMES[theme], T[lang], theme == "newyear"
    a, y = skills(th, "manual", lang, 14, ny)
    b, bottom = skills(th, "agents", lang, y + 24, ny)
    o = box(th, 4, 14, 252, bottom - 14, t["hero"], ny, 2) + a + b
    pic, css = portrait(theme)
    o += pic
    o += text(130, 218, t["name"], 19, th["text"], True, "middle")
    y = 246
    if ny:
        o += text(130, 238, t["greet"], 13, th["title"], True, "middle")
        y = 268
    gap = min(27, (bottom - 18 - y) / (len(t["stats"]) - 1))
    for i, (k, v) in enumerate(t["stats"]):
        o += text(24, y + i * gap, k, 13, th["soft"]) + text(236, y + i * gap, v, 13, th["text"], True, "end")
    if ny:
        snow, extra = flakes(W, bottom, 26)
        o, css = o + snow, css + extra
    label = f'{t["name"]}. ' + ". ".join(f"{k}: {v}" for k, v in t["stats"])
    return svg(bottom + 4, o, label, css)


def dialog(theme, lang, lines, label):
    th, ny = THEMES[theme], theme == "newyear"
    h = 34 + len(lines) * 24
    o = box(th, 4, 10, 852, h, "", ny, 3 + len(lines))
    for i, s in enumerate(lines):
        o += text(28, 42 + i * 24, s, 15, th["text"])
    ax, ay = 826, h - 12
    o += f'<g class="c">{rect(ax, ay, 15, 3, th["title"])}{rect(ax + 3, ay + 3, 9, 3, th["title"])}{rect(ax + 6, ay + 6, 3, 3, th["title"])}</g>'
    return svg(h + 14, o, label, BLINK)


def badge(th, icon):
    color, rows = ICONS[icon]
    o = rect(20, 20, 60, 60, th["edge"]) + rect(23, 23, 54, 54, th["slot"])
    for j, row in enumerate(rows):
        for i, c in enumerate(row[:10]):
            if c != ".":
                o += rect(30 + i * 4, 30 + j * 4, 4, 4, color if c == "#" else "#fff3d8")
    return o


def quest(theme, lang, q):
    th = THEMES[theme]
    _, icon, repo, tech, ru, en = q
    name, l1, l2 = ru if lang == "ru" else en
    o = box(th, 4, 6, 852, 94, "", theme == "newyear", len(name), False)
    o += badge(th, icon)
    o += text(98, 36, name, 17, th["title"], True) + text(98, 60, l1, 13, th["text"]) + text(98, 80, l2, 13, th["soft"])
    x = 838
    for s in reversed(tech):
        w = round(len(s) * 7.2 + 14)
        x -= w
        o += rect(x, 19, w, 22, th["mid"]) + text(x + w / 2, 34, s, 12, th["text"], False, "middle")
        x -= 5
    if repo:
        o += f'<g class="c">{rect(826, 68, 3, 15, th["title"])}{rect(829, 71, 3, 9, th["title"])}{rect(832, 74, 3, 3, th["title"])}</g>'
    return svg(104, o, f"{name}. {l1} {l2}", BLINK)


def side(theme, lang):
    th, t = THEMES[theme], T[lang]
    h = 34 + len(SIDE) * 26
    o = box(th, 4, 14, 852, h, t["side"], theme == "newyear", 12)
    for i, (n, ru, en) in enumerate(SIDE):
        y = 48 + i * 26
        o += rect(24, y - 11, 12, 12, th["edge"]) + rect(26, y - 9, 8, 8, th["slot"])
        o += text(48, y, n, 14, th["text"], True) + text(188, y, ru if lang == "ru" else en, 13, th["soft"])
    return svg(h + 18, o, t["side"] + ". " + ". ".join(f"{n}: {ru if lang == 'ru' else en}" for n, ru, en in SIDE))


def wrap(s, n):
    """Перенос строки по n символов."""
    lines = [""]
    for word in s.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > n:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def slots(th, items, x0, y, right, size, color):
    """Рамки с названиями, переносятся по ширине."""
    o, x, lh = "", x0, size + 18
    for s in items:
        w = round(len(s) * size * .6 + 16)
        if x + w > right and x > x0:
            x, y = x0, y + lh
        o += rect(x, y, w, lh - 6, color) + rect(x + 2, y + 2, w - 4, lh - 10, th["slot"])
        o += text(x + w / 2, y + size + 4, s, size, th["text"], False, "middle")
        x += w + 7
    return o, y + lh


def hero_m(theme, lang):
    th, t, ny = THEMES[theme], T[lang], theme == "newyear"
    pic, css = portrait(theme)
    o = f'<g transform="translate(5 -12) scale(1.5)">{pic}</g>'
    o += text(200, 306, t["name"], 25, th["text"], True, "middle")
    y = 344
    if ny:
        o += text(200, 334, t["greet"], 18, th["title"], True, "middle")
        y = 372
    for k, v in t["stats"]:
        o += text(26, y, k, 18, th["soft"]) + text(374, y, v, 18, th["text"], True, "end")
        y += 31
    o = box(th, 4, 14, 392, y - 24, t["hero"], ny, 2) + o
    y += 20
    for kind, seed in (("manual", 5), ("agents", 9)):
        top, body = y, ""
        y += 44
        for row in STACK[kind]:
            body += text(22, y, row[lang], 17, th[kind], True)
            part, y = slots(th, [item(i, lang) for i in row["items"]], 22, y + 10, 380, 17, th[kind])
            body += part
            y += 22
        o += box({**th, "edge": th[kind], "title": th[kind]}, 4, top, 392, y - top - 16, t[kind], ny, seed) + body
        y += 14
    if ny:
        snow, extra = flakes(M, y - 22, 26)
        o, css = o + snow, css + extra
    return svg(y - 22, o, t["name"], css, M)


def dialog_m(theme, lang, s):
    th, ny = THEMES[theme], theme == "newyear"
    lines = wrap(s, 34)
    h = 36 + len(lines) * 27
    o = box(th, 4, 10, 392, h, "", ny, 3 + len(lines))
    for i, line in enumerate(lines):
        o += text(24, 45 + i * 27, line, 17, th["text"])
    return svg(h + 14, o, s, "", M)


def quest_m(theme, lang, q):
    th = THEMES[theme]
    name, l1, l2 = q[4] if lang == "ru" else q[5]
    o = badge(th, q[1])
    title = wrap(name, 23)
    for i, line in enumerate(title):
        o += text(96, (57 if len(title) == 1 else 44) + i * 25, line, 20, th["title"], True)
    y = 112
    for s, c in ((l1, th["text"]), (l2, th["soft"])):
        for line in wrap(s, 35):
            o += text(20, y, line, 17, c)
            y += 25
        y += 4
    part, y = slots(th, q[3], 20, y - 10, 380, 15, th["mid"])
    return svg(y + 14, box(th, 4, 6, 392, y + 2, "", theme == "newyear", len(name), False) + o + part, f"{name}. {l1} {l2}", "", M)


def side_m(theme, lang):
    th, t = THEMES[theme], T[lang]
    o, y = "", 54
    for n, ru, en in SIDE:
        o += rect(20, y - 13, 14, 14, th["edge"]) + rect(22, y - 11, 10, 10, th["slot"]) + text(44, y, n, 18, th["text"], True)
        y += 26
        for line in wrap(ru if lang == "ru" else en, 34):
            o += text(44 - 24, y, line, 16, th["soft"])
            y += 23
        y += 14
    return svg(y, box(th, 4, 14, 392, y - 30, t["side"], theme == "newyear", 12) + o, t["side"], "", M)


def inventory(theme, lang, mobile=False):
    """Полоски языков, самая длинная у первого."""
    th, t, w = THEMES[theme], T[lang], M if mobile else W
    o, y = "", 52
    for name, pct, color in LANGS:
        x, by, n = (22, y + 9, 27) if mobile else (150, y - 12, 47)
        on = max(1, round(pct / LANGS[0][1] * n))
        o += text(22 if mobile else 24, y, name, 17 if mobile else 15, color, True)
        o += text(w - 22, y, f"{pct}%", 16 if mobile else 14, th["soft"], False, "end")
        o += "".join(rect(x + i * 13, by, 10, 14, color if i < on else th["slot"]) for i in range(n))
        y += 48 if mobile else 28
    h = y - (26 if mobile else 22)
    label = t["langs"] + ". " + ", ".join(f"{n} {p}%" for n, p, _ in LANGS)
    return svg(h + 18, box(th, 4, 14, w - 8, h, t["langs_m" if mobile else "langs"], theme == "newyear", 6) + o, label, "", w)


def trophies(theme, lang, mobile=False):
    th, t, w = THEMES[theme], T[lang], M if mobile else W
    o = ""
    for i, (icon, ru, en) in enumerate(TROPHIES):
        name, line = ru if lang == "ru" else en
        x, y = (18, 40 + i * 96) if mobile else (18 + i % 2 * 418, 40 + i // 2 * 96)
        color, rows = ICONS[icon]
        o += (f'<rect x="{x}" y="{y}" width="{364 if mobile else 404}" height="84" rx="6" fill="{th["slot"]}" '
              f'stroke="{color}" stroke-width="1.5" shape-rendering="auto"/>')
        for j, row in enumerate(rows):
            for k, c in enumerate(row[:10]):
                if c != ".":
                    o += rect(x + 18 + k * 5, y + 18 + j * 5, 5, 5, color if c == "#" else "#fff3d8")
        o += text(x + 86, y + 37, name, 17 if mobile else 15, th["title"], True) + text(x + 86, y + 61, line, 15 if mobile else 13, th["text"])
    h = 30 + (len(TROPHIES) if mobile else (len(TROPHIES) + 1) // 2) * 96
    label = t["trophies"] + ". " + ". ".join(": ".join(ru if lang == "ru" else en) for _, ru, en in TROPHIES)
    return svg(h + 18, box(th, 4, 14, w - 8, h, t["trophies"], theme == "newyear", 8) + o, label, "", w)


def readme(theme, lang, base, links):
    t, ring = T[lang], THEMES[theme]["ring"]

    def img(name, alt):
        return (f'<picture><source media="(max-width: 600px)" srcset="{base}{name}.{lang}.m.svg">'
                f'<img src="{base}{name}.{lang}.svg" width="100%" alt="{escape(alt)}"></picture>')

    def stack_alt(kind):
        rows = (f'{r[lang]}: {", ".join(item(i, lang) for i in r["items"])}' for r in STACK[kind])
        return f'{t[kind]}. {". ".join(rows)}'

    quests = []
    for q in QUESTS:
        name, l1, l2 = q[4] if lang == "ru" else q[5]
        pic = img(f"quest-{q[0]}", f'{name}. {l1} {l2} {", ".join(q[3])}')
        quests.append(f'<a href="https://github.com/Ruketsu/{q[2]}">{pic}</a>' if q[2] else pic)
    badges = "\n".join(
        f'<a href="https://github.com/Ruketsu/{q[2]}/releases"><img alt="{q[4][0]}" src="https://img.shields.io/github/v/release/Ruketsu/{q[2]}'
        f'?include_prereleases&amp;style=flat-square&amp;label={q[4][0].replace(" ", "%20")}&amp;color={ring}"/></a>'
        for q in QUESTS if q[2])
    hero_alt = f'{t["name"]}. ' + ". ".join(f"{k}: {v}" for k, v in t["stats"])
    nl = "\n\n"
    return f"""{img("hero", f'{hero_alt}. {stack_alt("manual")}. {stack_alt("agents")}')}

{img("about", " ".join(t["say"]))}

<div align="center">

{t["lang"].format(**links)}

</div>

## {"🎁" if theme == "newyear" else "📜"} {t["quests"]}

{nl.join(quests)}

<div align="center">

{badges}

</div>

{img("side", t["side"] + ". " + ". ".join(f"{n}: {ru if lang == 'ru' else en}" for n, ru, en in SIDE))}

{img("trophies", t["trophies"] + ". " + ". ".join(": ".join(ru if lang == "ru" else en) for _, ru, en in TROPHIES))}

{img("inventory", t["langs"] + ". " + ", ".join(f"{n} {p}%" for n, p, _ in LANGS))}
"""


def write(path, content):
    path.write_text(content, encoding="utf-8", newline="\n")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in THEMES:
        sys.exit("Укажи вид: python build.py newyear | classic")
    blob = "https://github.com/Ruketsu/Ruketsu/blob/main/"
    links = {"en": "README.md", "ru": "README.ru.md"}
    for theme in THEMES:
        out = ROOT / "themes" / theme
        out.mkdir(parents=True, exist_ok=True)
        for lang, name in links.items():
            t = T[lang]
            write(out / f"hero.{lang}.svg", hero(theme, lang))
            write(out / f"about.{lang}.svg", dialog(theme, lang, t["say"], " ".join(t["say"])))
            write(out / f"side.{lang}.svg", side(theme, lang))
            write(out / f"hero.{lang}.m.svg", hero_m(theme, lang))
            write(out / f"about.{lang}.m.svg", dialog_m(theme, lang, " ".join(t["say"])))
            write(out / f"side.{lang}.m.svg", side_m(theme, lang))
            for name_, draw in (("inventory", inventory), ("trophies", trophies)):
                write(out / f"{name_}.{lang}.svg", draw(theme, lang))
                write(out / f"{name_}.{lang}.m.svg", draw(theme, lang, True))
            for q in QUESTS:
                write(out / f"quest-{q[0]}.{lang}.m.svg", quest_m(theme, lang, q))
                write(out / f"quest-{q[0]}.{lang}.svg", quest(theme, lang, q))
            write(out / name, readme(theme, lang, "", links))
            if theme == sys.argv[1]:
                write(ROOT / name, readme(theme, lang, f"themes/{theme}/", {k: blob + v for k, v in links.items()}))
    print("OK:", sys.argv[1])


main()
