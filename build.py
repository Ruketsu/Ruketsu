"""Сборка профиля. Запуск: python build.py newyear  или  python build.py classic

Стек правится в stack.json, тексты и проекты ниже. Скрипт рисует картинки обоих
видов в themes/ и кладёт выбранный вид в README.md и README.ru.md.
Нужен Pillow (только для измерения ширины надписей).
"""
import json
import math
import random
import sys
from html import escape
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).parent
STACK = json.loads((ROOT / "stack.json").read_text(encoding="utf-8"))
W = 860
FONT = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
try:
    MEASURE = ImageFont.truetype("segoeui.ttf", 15)
except OSError:
    MEASURE = ImageFont.load_default(15)

BULBS = ["#ff5d6c", "#ffd166", "#5be09a", "#6cc8ff", "#d79bff"]

THEMES = {
    "classic": {
        "bg": "#0f1220",
        "manual": {"accent": "#a5a8ff", "border": "#4a4286", "pill": "#1a1a33", "text": "#ddd3ff"},
        "agents": {"accent": "#f08cc0", "border": "#7a3a62", "pill": "#2a1628", "text": "#ffd6ea"},
        "ring": "DB61A2",
        "icons": {"about": "🌸", "stack": "🛠", "projects": "🚀", "stats": "📊"},
    },
    "newyear": {
        "bg": "#0d1628",
        "manual": {"accent": "#7fe0b0", "border": "#2f6b58", "pill": "#12302f", "text": "#dcfff0"},
        "agents": {"accent": "#ff9a9a", "border": "#7d3a4a", "pill": "#331a2b", "text": "#ffe3e0"},
        "ring": "FFD166",
        "icons": {"about": "❄️", "stack": "🎄", "projects": "🎁", "stats": "✨"},
    },
}

T = {
    "ru": {
        "name": "Амир Гайсин",
        "role": "Ruketsu · ML-специалист · Python · LLM",
        "greet": "С Новым 2027 годом!",
        "snake": "Змейка ест квадратики вкладов на GitHub",
        "about": "Обо мне", "stack": "Стек", "projects": "Проекты", "stats": "Статистика",
        "bullets": [
            "Пишу на **Python**: ML, данные, бэкенд",
            "Работаю с **LLM**: RAG, векторный поиск, локальные модели",
            "Вместе с **ИИ-агентами** делаю приложения для ПК и Android",
            "Делаю инструменты для **игровых серверов** и турниров",
        ],
        "manual": ("Без ИИ", "пишу сам"),
        "agents": ("С ИИ-агентами", "ставлю задачу, веду агента, проверяю результат"),
        "private": "Приватные проекты",
        "foot": "Открыт к стажировкам и частичной занятости",
        "lang": "[English]({en}) &nbsp;✦&nbsp; **Русский**",
    },
    "en": {
        "name": "Amir Gaisin",
        "role": "Ruketsu · ML Specialist · Python · LLM",
        "greet": "Happy New Year 2027!",
        "snake": "Snake eating my GitHub contributions",
        "about": "About", "stack": "Stack", "projects": "Projects", "stats": "Stats",
        "bullets": [
            "Writing **Python** for ML, data and backends",
            "Working with **LLMs**: RAG, vector search, local models",
            "Building desktop and Android apps together with **AI agents**",
            "Making tools for **game servers** and tournaments",
        ],
        "manual": ("Without AI", "written by hand"),
        "agents": ("With AI agents", "I set the task, steer the agent, check the result"),
        "private": "Private projects",
        "foot": "Open to internships and part-time roles",
        "lang": "**English** &nbsp;✦&nbsp; [Русский]({ru})",
    },
}

FEATURED = {
    "tech": ["Python", "Go", "Qdrant", "PostgreSQL", "Ollama", "Docker"],
    "ru": ("Локальная RAG-система", "командный проект, приватный",
           "ИИ-ассистент по документам компании. Работает на своём сервере без облаков и внешних API.",
           ["Гибридный поиск: векторы bge-m3 и BM25, затем реранкер", "Ответы с цитатами из документов",
            "Доступ к документам по отделам и журнал запросов", "Проверка качества на наборе контрольных вопросов"]),
    "en": ("Local RAG system", "team project, private",
           "AI assistant for company documents. Runs on the company's own server with no cloud or external APIs.",
           ["Hybrid search: bge-m3 vectors and BM25, then a reranker", "Answers with quotes from the documents",
            "Per-department document access and an audit log", "Quality checked against a set of test questions"]),
}
PUBLIC = [
    ("Sonora", "🎧", "sonora", ["Rust", "Tauri 2", "Kotlin"],
     "Плеер для Яндекс Музыки, VK Музыки, SoundCloud и своих файлов. Windows и Android.",
     ["Общие плейлисты из всех сервисов", "Замена недоступных треков", "Волна без интернета", "Живой питомец, который танцует в такт"],
     "Player for Yandex Music, VK Music, SoundCloud and local files. Windows and Android.",
     ["Shared playlists across all services", "Replaces unavailable tracks", "Endless mix that works offline", "A pet that dances to the beat"]),
    ("Dota Meta", "📈", "dota-meta", ["TypeScript", "React", "Tauri 2"],
     "Статистика Dota 2 по патчу и турнирам. Windows и Android.",
     ["Подготовка к матчу: разбор соперника, драфт, пул героев", "Поиск и избранное", "Расписание, группы и сетки турниров", "Данные собирает GitHub Actions 4 раза в сутки"],
     "Dota 2 patch and tournament stats. Windows and Android.",
     ["Match prep: opponent report, draft, hero pool", "Search and favourites", "Tournament schedule, groups and brackets", "GitHub Actions collects data 4 times a day"]),
    ("People Playground RU", "🧪", "people-playground-ru", ["C#", "Unity"],
     "Русификатор People Playground 1.28.",
     ["Интерфейс, предметы и описания", "Работает без BepInEx", "Установщик сам находит игру в Steam"],
     "Russian translation of People Playground 1.28.",
     ["Interface, items and descriptions", "Works without BepInEx", "Installer finds the game in Steam"]),
]
PRIVATE = [
    ("MC Panel 1.2.1", "панель Minecraft-сервера: мастер создания, моды и плагины, статусы всех серверов, миры и бэкапы",
     "Minecraft server panel: setup wizard, mods and plugins, live status of every server, worlds and backups"),
    ("RCON DT2 0.3.0", "автосоздание лобби Dota 2 для турниров: монетка, судьи, трансляция, сетка в Challonge",
     "automatic Dota 2 tournament lobbies: coin toss, referees, broadcast, Challonge brackets"),
    ("TuneBox 0.1.0", "плеер локальной музыки для Android на Flutter",
     "local music player for Android built with Flutter"),
    ("New Year Pack", "новогодний ресурспак мобов и шлемов для Minecraft, с плагином для Paper",
     "holiday mob and helmet resource pack for Minecraft, with a Paper plugin"),
]


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(label)}" font-family="{FONT}">\n<style>{css}'
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>\n"
            f"{body}\n</svg>\n")


def garland(w, y, spans, sag):
    """Провод с мигающими лампочками."""
    step = w / spans
    wire, bulbs = f"M0 {y}", ""
    n = 0
    for s in range(spans):
        x0 = s * step
        wire += f" Q{x0 + step / 2:.1f} {y + sag * 2} {x0 + step:.1f} {y}"
        for t in (.12, .31, .5, .69, .88):
            bx, by = x0 + step * t, y + 4 * sag * t * (1 - t)
            c = BULBS[n % len(BULBS)]
            bulbs += (f'<g class="b" style="animation-delay:-{n % 4 * .6:.1f}s">'
                      f'<circle cx="{bx:.1f}" cy="{by + 7:.1f}" r="9" fill="{c}" opacity=".22"/>'
                      f'<ellipse cx="{bx:.1f}" cy="{by + 7:.1f}" rx="3.4" ry="4.8" fill="{c}"/></g>'
                      f'<rect x="{bx - 1.8:.1f}" y="{by:.1f}" width="3.6" height="3.4" fill="#3c4a63"/>')
            n += 1
    return f'<path d="{wire}" fill="none" stroke="#3c4a63" stroke-width="1.6"/>{bulbs}'


GARLAND_CSS = ".b{animation:b 2.4s ease-in-out infinite}@keyframes b{50%{opacity:.35}}"


def snow(w, h, count, seed):
    r = random.Random(seed)
    out = ""
    for _ in range(count):
        d = r.uniform(7, 15)
        out += (f'<circle class="s" cx="{r.uniform(0, w):.0f}" cy="-6" r="{r.uniform(1, 2.8):.1f}" '
                f'style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"/>')
    css = (".s{fill:#fff;opacity:.8;animation:s linear infinite}"
           f"@keyframes s{{50%{{transform:translate(14px,{h / 2:.0f}px)}}to{{transform:translate(-6px,{h + 12}px)}}}}")
    return out, css


def fir(x, base, h, color, lit=False):
    out = f'<rect x="{x - h * .04:.1f}" y="{base - h * .1:.1f}" width="{h * .08:.1f}" height="{h * .14:.1f}" fill="#4a3030"/>'
    for top, bottom, half in ((.45, .06, .32), (.72, .32, .25), (1, .58, .17)):
        out += (f'<path d="M{x} {base - h * top:.1f}L{x + h * half:.1f} {base - h * bottom:.1f}'
                f'Q{x} {base - h * (bottom - .07):.1f} {x - h * half:.1f} {base - h * bottom:.1f}Z" fill="{color}"/>')
    if lit:
        spots = [(-.17, .14), (.02, .11), (.19, .15), (-.09, .25), (.11, .27), (-.11, .4), (.05, .42), (.13, .4), (-.04, .55), (.07, .64), (-.02, .77)]
        for i, (dx, dy) in enumerate(spots):
            out += (f'<circle class="b" style="animation-delay:-{i % 4 * .6:.1f}s" cx="{x + h * dx:.1f}" '
                    f'cy="{base - h * dy:.1f}" r="3.2" fill="{BULBS[i % 5]}"/>')
        pts = ""
        for i in range(10):
            rad = 10 if i % 2 == 0 else 4.2
            a = math.pi * i / 5 - math.pi / 2
            pts += f"{x + rad * math.cos(a):.1f},{base - h - 2 + rad * math.sin(a):.1f} "
        out += f'<circle cx="{x}" cy="{base - h - 2}" r="20" fill="#ffd166" opacity=".2"/><polygon points="{pts.strip()}" fill="#ffd166"/>'
    return out


def header(theme, t):
    h = 240
    name, role = escape(t["name"]), escape(t["role"])
    clip = f'<clipPath id="c"><rect width="{W}" height="{h}" rx="18"/></clipPath>'
    if theme == "newyear":
        r = random.Random(3)
        stars = "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(30, 150):.0f}" r="{r.uniform(.5, 1.3):.1f}" fill="#fff" opacity="{r.uniform(.3, .8):.1f}"/>' for _ in range(55))
        flakes, css = snow(W, h, 60, 1)
        back = "".join(fir(x, b, s, "#1c3f4c") for x, b, s in
                       ((40, 206, 66), (175, 200, 50), (228, 200, 62), (640, 200, 58), (690, 200, 46), (835, 206, 70)))
        body = (f'<defs>{clip}<linearGradient id="g" x2="0" y2="1"><stop stop-color="#0a1024"/><stop offset=".6" stop-color="#1b2450"/>'
                '<stop offset="1" stop-color="#4b3a78"/></linearGradient></defs><g clip-path="url(#c)">'
                f'<rect width="{W}" height="{h}" fill="url(#g)"/>{stars}'
                '<circle cx="655" cy="76" r="44" fill="#fff3d0" opacity=".08"/><circle cx="655" cy="76" r="24" fill="#fff3d0"/>'
                '<circle cx="647" cy="70" r="4" fill="#e6d6a8"/><circle cx="663" cy="83" r="5.5" fill="#e6d6a8"/>'
                f'{back}<path d="M0 205Q210 178 430 201T860 196V240H0Z" fill="#b9cbea"/>'
                f'{fir(110, 222, 118, "#1f7a55", True)}{fir(752, 222, 134, "#1f7a55", True)}'
                '<path d="M0 220Q200 203 430 219T860 212V240H0Z" fill="#f2f7ff"/>'
                f'{flakes}{garland(W, 8, 5, 13)}'
                f'<text x="430" y="82" text-anchor="middle" font-size="18" font-weight="600" fill="#ffd166">{escape(t["greet"])}</text>'
                f'<text x="430" y="130" text-anchor="middle" font-size="44" font-weight="700" fill="#fff">{name}</text>'
                f'<text x="430" y="161" text-anchor="middle" font-size="18" fill="#d5e2ff">{role}</text></g>')
        css += GARLAND_CSS
    else:
        wave = "Q107 {0} 215 {1}T430 {1}T645 {1}T860 {1}T1075 {1}T1290 {1}T1505 {1}T1720 {1}V240H0Z"
        body = (f'<defs>{clip}<linearGradient id="g" x2="1" y2="1"><stop stop-color="#141126"/><stop offset="1" stop-color="#241236"/></linearGradient>'
                '<linearGradient id="w"><stop stop-color="#db61a2"/><stop offset=".5" stop-color="#6e40c9"/><stop offset="1" stop-color="#db61a2"/></linearGradient>'
                '<radialGradient id="r"><stop stop-color="#db61a2" stop-opacity=".4"/><stop offset="1" stop-color="#db61a2" stop-opacity="0"/></radialGradient>'
                '<radialGradient id="v"><stop stop-color="#6e40c9" stop-opacity=".55"/><stop offset="1" stop-color="#6e40c9" stop-opacity="0"/></radialGradient></defs>'
                f'<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="url(#g)"/>'
                '<circle cx="120" cy="40" r="210" fill="url(#v)"/><circle cx="760" cy="70" r="220" fill="url(#r)"/>'
                f'<path class="w" d="M0 196{wave.format(172, 196)}" fill="url(#w)" opacity=".35"/>'
                f'<path class="w w2" d="M0 210{wave.format(230, 210)}" fill="url(#w)" opacity=".75"/>'
                f'<text x="430" y="104" text-anchor="middle" font-size="46" font-weight="700" fill="#fff">{name}</text>'
                f'<text x="430" y="140" text-anchor="middle" font-size="19" fill="#e3d4ff">{role}</text></g>')
        css = ".w{animation:w 16s linear infinite}.w2{animation-duration:11s}@keyframes w{to{transform:translateX(-860px)}}"
    return svg(W, h, body, f'{t["name"]}. {t["role"]}', css)


def item(i, lang):
    return i[lang] if isinstance(i, dict) else i


def card(theme, kind, lang):
    th, c, (title, sub) = THEMES[theme], THEMES[theme][kind], T[lang][kind]
    ny = theme == "newyear"
    top = 24 if ny else 0
    y = top + 84
    rows = ""
    for row in STACK[kind]:
        rows += (f'<text x="28" y="{y + 21}" font-size="13" font-weight="700" letter-spacing="1.4" '
                 f'fill="{c["accent"]}">{escape(row[lang].upper())}</text>')
        x = 170
        for i in row["items"]:
            s = item(i, lang)
            w = round(MEASURE.getlength(s)) + 32
            if x + w > W - 24:
                x, y = 170, y + 42
            rows += (f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="{c["pill"]}" stroke="{c["border"]}"/>'
                     f'<text x="{x + w / 2}" y="{y + 21}" text-anchor="middle" font-size="15" fill="{c["text"]}">{escape(s)}</text>')
            x += w + 9
        y += 44
    h = y + 14
    body = (f'<rect x="1" y="{top + 1}" width="{W - 2}" height="{h - top - 2}" rx="18" fill="{th["bg"]}" stroke="{c["border"]}" stroke-width="1.5"/>'
            f'<text x="28" y="{top + 46}" font-size="22" font-weight="700" fill="#fff">{escape(title)}'
            f'<tspan dx="12" font-size="15" font-weight="400" fill="{c["accent"]}">{escape(sub)}</tspan></text>{rows}')
    css = ""
    if ny:
        # снежная шапка на верхней кромке и гирлянда под ней
        edge, x = "", 856
        for i, seg in enumerate((60, 84, 48, 96, 70, 110, 54, 88, 66, 100, 76)):
            x = max(4, x - seg)
            edge += f"Q{x + seg / 2:.0f} {top + (15, 8, 12)[i % 3]} {x} {top + 5}"
        cap = (f'<path d="M4 {top + 5}Q2 {top - 8} 28 {top - 8}Q130 {top - 15} 250 {top - 8}Q370 {top - 14} 480 {top - 8}'
               f'Q600 {top - 15} 710 {top - 8}Q790 {top - 13} 832 {top - 8}Q858 {top - 8} 856 {top + 5}{edge}Z" fill="#f2f7ff"/>')
        lights = f'<g transform="translate(560 {top + 6})">{garland(272, 0, 2, 13)}</g>'
        body += lights + cap
        css = GARLAND_CSS
    return svg(W, h, body, title, css)


def footer(theme, t):
    h = 76
    if theme == "newyear":
        flakes, css = snow(W, h, 30, 8)
        body = ('<defs><clipPath id="c"><rect width="860" height="76" rx="18"/></clipPath></defs><g clip-path="url(#c)">'
                f'<rect width="{W}" height="{h}" fill="#141d3d"/>{fir(60, 66, 44, "#1f7a55")}{fir(98, 68, 32, "#1c5f4c")}'
                f'{fir(800, 66, 44, "#1f7a55")}{fir(762, 68, 32, "#1c5f4c")}'
                f'<path d="M0 64Q215 52 430 63T860 60V76H0Z" fill="#f2f7ff"/>{flakes}')
        y, col = 37, "#ffe9b8"
    else:
        css = ""
        body = ('<defs><linearGradient id="g"><stop stop-color="#6e40c9"/><stop offset="1" stop-color="#db61a2"/></linearGradient></defs><g>'
                f'<rect width="{W}" height="{h}" rx="18" fill="#17122a"/><rect x="330" y="58" width="200" height="3" rx="1.5" fill="url(#g)"/>')
        y, col = 40, "#e3d4ff"
    body += f'<text x="430" y="{y}" text-anchor="middle" font-size="17" fill="{col}">{escape(t["foot"])}</text></g>'
    return svg(W, h, body, t["foot"], css)


def readme(theme, lang, base, links):
    t, ic, ring = T[lang], THEMES[theme]["icons"], THEMES[theme]["ring"]
    ru = lang == "ru"

    def img(name, alt):
        return f'<img src="{base}{name}.{lang}.svg" width="100%" alt="{escape(alt)}"/>'

    def alt(kind):
        rows = (f'{r[lang]}: {", ".join(item(i, lang) for i in r["items"])}' for r in STACK[kind])
        return f'{t[kind][0]}. {". ".join(rows)}'

    cells = "".join(
        f'<td width="33%" valign="top">\n\n### {e} [{n}](https://github.com/Ruketsu/{repo})\n'
        f'{" ".join(f"`{x}`" for x in tech)}\n\n{r if ru else en}\n\n'
        + "\n".join(f"- {x}" for x in (rl if ru else el))
        + f'\n\n<a href="https://github.com/Ruketsu/{repo}/releases"><img alt="{n}: release" src="https://img.shields.io/github/v/release/'
        f'Ruketsu/{repo}?include_prereleases&amp;label={"версия" if ru else "release"}&amp;color={ring}"/></a>\n\n</td>\n'
        for n, e, repo, tech, r, rl, en, el in PUBLIC)
    f_name, f_note, f_text, f_list = FEATURED[lang]
    featured = (f'<td colspan="3" valign="top">\n\n### 🧠 {f_name}\n{" ".join(f"`{x}`" for x in FEATURED["tech"])}'
                f' · {f_note}\n\n{f_text}\n\n' + "\n".join(f"- {x}" for x in f_list) + "\n\n</td>\n")
    private = "\n".join(f"- **{n}**: {r if ru else en}" for n, r, en in PRIVATE)
    bullets = "\n".join(f"- {b}" for b in t["bullets"])
    streak = (f"https://streak-stats.demolab.com?user=Ruketsu&theme=github-dark-blue&hide_border=true&background=0d1117"
              f"&locale={lang}&ring={ring}&fire={ring}&currStreakLabel={ring}").replace("&", "&amp;")
    return f"""{img("header", f'{t["name"]}. {t["role"]}')}

<div align="center">

{t["lang"].format(**links)}

</div>

## {ic["about"]} {t["about"]}

{bullets}

## {ic["stack"]} {t["stack"]}

{img("manual", alt("manual"))}

{img("agents", alt("agents"))}

## {ic["projects"]} {t["projects"]}

<table>
<tr>
{featured}</tr>
<tr>
{cells}</tr>
</table>

**🔒 {t["private"]}**

{private}

## {ic["stats"]} {t["stats"]}

<img src="https://raw.githubusercontent.com/Ruketsu/Ruketsu/output/snake-{theme}.svg" width="100%" alt="{t["snake"]}"/>

<div align="center">

<img src="{streak}" alt="{t["stats"]}"/>

</div>

{img("footer", t["foot"])}
"""


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in THEMES:
        sys.exit("Укажи вид: python build.py newyear | classic")
    blob = "https://github.com/Ruketsu/Ruketsu/blob/main/"
    for theme in THEMES:
        out = ROOT / "themes" / theme
        out.mkdir(parents=True, exist_ok=True)
        links = {"en": "README.md", "ru": "README.ru.md"}
        for lang, name in links.items():
            write(out / f"header.{lang}.svg", header(theme, T[lang]))
            write(out / f"footer.{lang}.svg", footer(theme, T[lang]))
            for kind in ("manual", "agents"):
                write(out / f"{kind}.{lang}.svg", card(theme, kind, lang))
            write(out / name, readme(theme, lang, "", links))
            if theme == sys.argv[1]:
                write(ROOT / name, readme(theme, lang, f"themes/{theme}/", {k: blob + v for k, v in links.items()}))
    print("Готово, выбран вид:", sys.argv[1])


main()
