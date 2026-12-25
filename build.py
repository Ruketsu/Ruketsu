"""Сборка профиля в стиле пиксельной RPG.

Запуск: python build.py newyear  или  python build.py classic
Стек правится в stack.json, тексты и проекты ниже. Скрипт рисует картинки обоих
видов в themes/ и кладёт выбранный вид в README.md и README.ru.md.
"""
import json
import random
import sys
from html import escape
from pathlib import Path

from contrib import frame

ROOT = Path(__file__).parent
STACK = json.loads((ROOT / "stack.json").read_text(encoding="utf-8"))
W = 860
M = 400  # ширина картинок для телефона
FONT = "'Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"
BULBS = ["#ff5d6c", "#ffd166", "#5be09a", "#6cc8ff", "#d79bff"]

THEMES = {
    "classic": {"edge": "#f4e4c1", "mid": "#4b3563", "bg": "#241a33", "slot": "#1a1226", "title": "#ffd166",
                "text": "#ffffff", "soft": "#cdbbe6", "manual": "#8b7cf0", "agents": "#e06aa8", "ring": "DB61A2"},
    "newyear": {"edge": "#eaf2ff", "mid": "#2f4670", "bg": "#131f3a", "slot": "#0d162b", "title": "#ffd166",
                "text": "#ffffff", "soft": "#b9c9e8", "manual": "#3fae7c", "agents": "#f2707f", "ring": "FFD166"},
}

T = {
    "ru": {
        "name": "Амир Гайсин",
        "hero": "Персонаж",
        "greet": "С Новым 2027 годом!",
        "stats": [("Класс", "ML-специалист"), ("Оружие", "Python"), ("Магия", "LLM и RAG"),
                  ("Напарник", "ИИ-агент"), ("Гильдия", "Ruketsu"), ("Ищет", "стажировку")],
        "manual": "Навыки: без ИИ", "agents": "Навыки: с ИИ-агентами",
        "say": ["Пишу на Python: ML, данные, бэкенд. Работаю с LLM: RAG, векторный поиск,",
                "локальные модели. Вместе с ИИ-агентами делаю приложения для ПК и Android",
                "и инструменты для игровых серверов и турниров."],
        "quests": "Задания: проекты", "side": "Побочные задания: приватные проекты", "score": "Достижения: статистика",
        "foot": "Открыт к стажировкам и частичной занятости. Принять в отряд?",
        "cat": "Пиксельный кот сбивает квадратики вкладов на GitHub",
        "lang": "[English]({en}) &nbsp;✦&nbsp; **Русский**",
    },
    "en": {
        "name": "Amir Gaisin",
        "hero": "Character",
        "greet": "Happy New Year 2027!",
        "stats": [("Class", "ML Specialist"), ("Weapon", "Python"), ("Magic", "LLM and RAG"),
                  ("Partner", "AI agent"), ("Guild", "Ruketsu"), ("Seeking", "internship")],
        "manual": "Skills: without AI", "agents": "Skills: with AI agents",
        "say": ["I write Python for ML, data and backends. I work with LLMs: RAG, vector search,",
                "local models. Together with AI agents I build desktop and Android apps",
                "and tools for game servers and tournaments."],
        "quests": "Quests: projects", "side": "Side quests: private projects", "score": "Achievements: stats",
        "foot": "Open to internships and part-time roles. Invite to the party?",
        "cat": "Pixel cat knocking down my GitHub contributions",
        "lang": "**English** &nbsp;✦&nbsp; [Русский]({ru})",
    },
}

# пиксельные значки заданий
ICONS = {
    "book": ("#6cc8ff", ["..........", ".####.###.", "#ooo##ooo#", "#o##.#.#o#", "#ooo##ooo#", "#o##.#.#o#", "#ooo##ooo#", "#ooo##ooo#", ".########.", "..........."]),
    "note": ("#f08cc0", ["...######.", "...#oooo#.", "...######.", "...#....#.", "...#....#.", "...#....#.", ".###..###.", "#oo#.#oo#.", "#oo#.#oo#.", ".##...##.."]),
    "chart": ("#ff7b6b", ["........##", "........##", "....##..##", "....##..##", "....##..##", ".##.##..##", ".##.##..##", ".##.##..##", "..........", "##########"]),
    "flask": ("#5be09a", ["..######..", "...#..#...", "...#..#...", "...#..#...", "..#....#..", ".#oooooo#.", "#oooooooo#", "#oooooooo#", "#oooooooo#", ".########."]),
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
            f'aria-label="{escape(label)}" font-family="{FONT}" shape-rendering="crispEdges"><style>{css}'
            f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n")


def lights(x, y, w, start=0):
    """Пиксельная гирлянда под верхней рамкой."""
    out, n = "", start
    for i in range(int(w // 28)):
        bx, by = x + 12 + i * 28, y + (3 if i % 2 else 0)
        c = BULBS[n % 5]
        out += rect(bx, by, 6, 3, "#4a5f86") + f'<g class="b" style="animation-delay:-{n % 4 * .6:.1f}s">{rect(bx, by + 3, 6, 6, c)}{rect(bx, by + 3, 3, 3, "#ffffff", " opacity=\".6\"")}</g>'
        n += 1
    return out


def box(th, x, y, w, h, title="", snowy=False, seed=1):
    out = rect(x + 3, y, w - 6, h, th["edge"]) + rect(x, y + 3, w, h - 6, th["edge"])
    out += rect(x + 3, y + 3, w - 6, h - 6, th["mid"]) + rect(x + 6, y + 6, w - 12, h - 12, th["bg"])
    if snowy:
        # снег на верхней кромке ступеньками
        r, sx = random.Random(seed), x + 6
        while sx < x + w - 12:
            sw = min(r.choice((12, 18, 24, 33)), x + w - 6 - sx)
            top = r.choice((3, 6))
            out += rect(sx, y - top, sw, top + r.choice((3, 6, 9)), "#ffffff")
            sx += sw
    if title:
        tw = len(title) * 9 + 24
        out += rect(x + 18, y - 9, tw, 24, th["edge"]) + rect(x + 21, y - 6, tw - 6, 18, th["bg"])
        out += text(x + 18 + tw / 2, y + 8, title, 14, th["title"], True, "middle")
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
    return box(th, 272, y, 584, h, T[lang][kind], ny, 5 if kind == "manual" else 9) + body, y + h


def portrait(theme):
    """Сцена с котом."""
    th, ny = THEMES[theme], theme == "newyear"
    sky = "#0a1024" if ny else "#1b1230"
    o = rect(22, 44, 216, 144, th["mid"]) + rect(25, 47, 210, 138, sky)
    r = random.Random(7)
    for _ in range(16):
        o += rect(25 + 3 * r.randrange(70), 47 + 3 * r.randrange(28), 3, 3, "#ffffff", f' opacity="{r.uniform(.25, .8):.2f}"')
    css = WALK
    if ny:
        for x, h in ((44, 12), (204, 15)):
            for k in range(h):
                wd = 3 * (1 + 2 * (k // 2 if k < 6 else k // 2 - 1))
                o += rect(x + 1.5 - wd / 2, 164 - (h - k) * 4, wd, 4, "#1f7a55")
            o += rect(x - 1.5, 160, 6, 9, "#5a3a2a") + rect(x - 1.5, 158 - h * 4, 6, 6, "#ffd166", ' class="b"')
        o += lights(25, 47, 210)
        for k in range(14):
            d = r.uniform(4, 8)
            o += rect(28 + 3 * r.randrange(67), 47, 3, 3, "#ffffff", f' class="s" style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"')
        css += GARLAND + ".s{animation:s steps(38) infinite}@keyframes s{to{transform:translateY(116px)}}"
    o += rect(25, 164, 210, 21, "#e8f0ff" if ny else "#4a7a4a") + rect(25, 170, 210, 15, "#c3d3ee" if ny else "#3a6340")
    cat = "".join(frame(n, theme) for n in range(4))
    o += f'<g transform="translate(130 170) scale(1.500)">{cat}</g>'
    return o, css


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
    o = box(th, 4, 4, 852, 96)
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
        o += box(th, 4, top, 392, y - top - 16, t[kind], ny, seed) + body
        y += 14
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
    return svg(y + 14, box(th, 4, 4, 392, y + 4) + o + part, f"{name}. {l1} {l2}", "", M)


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
    streak = (f"https://streak-stats.demolab.com?user=Ruketsu&theme=github-dark-blue&hide_border=true&background=0d1117"
              f"&locale={lang}&ring={ring}&fire={ring}&currStreakLabel={ring}").replace("&", "&amp;")
    hero_alt = f'{t["name"]}. ' + ". ".join(f"{k}: {v}" for k, v in t["stats"])
    nl = "\n\n"
    cat = f"https://raw.githubusercontent.com/Ruketsu/Ruketsu/output/cat-{theme}"
    return f"""{img("hero", f'{hero_alt}. {stack_alt("manual")}. {stack_alt("agents")}')}

{img("about", " ".join(t["say"]))}

<div align="center">

{t["lang"].format(**links)}

</div>

## 📜 {t["quests"]}

{nl.join(quests)}

<div align="center">

{badges}

</div>

{img("side", t["side"] + ". " + ". ".join(f"{n}: {ru if lang == 'ru' else en}" for n, ru, en in SIDE))}

## 🏆 {t["score"]}

<picture><source media="(max-width: 600px)" srcset="{cat}.m.svg"><img src="{cat}.svg" width="100%" alt="{t["cat"]}"></picture>

<div align="center">

<img src="{streak}" alt="{t["score"]}"/>

</div>

{img("footer", t["foot"])}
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
            write(out / f"footer.{lang}.svg", dialog(theme, lang, [t["foot"]], t["foot"]))
            write(out / f"side.{lang}.svg", side(theme, lang))
            write(out / f"hero.{lang}.m.svg", hero_m(theme, lang))
            write(out / f"about.{lang}.m.svg", dialog_m(theme, lang, " ".join(t["say"])))
            write(out / f"footer.{lang}.m.svg", dialog_m(theme, lang, t["foot"]))
            write(out / f"side.{lang}.m.svg", side_m(theme, lang))
            for q in QUESTS:
                write(out / f"quest-{q[0]}.{lang}.m.svg", quest_m(theme, lang, q))
                write(out / f"quest-{q[0]}.{lang}.svg", quest(theme, lang, q))
            write(out / name, readme(theme, lang, "", links))
            if theme == sys.argv[1]:
                write(ROOT / name, readme(theme, lang, f"themes/{theme}/", {k: blob + v for k, v in links.items()}))
    print("OK:", sys.argv[1])


main()
