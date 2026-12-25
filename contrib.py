"""Пиксельный кот гуляет по сетке вкладов и сбивает квадратики.

python contrib.py grid.json папка  ->  cat-classic.svg и cat-newyear.svg
grid.json это ответ GraphQL API GitHub, см. .github/workflows/cat.yml
"""
import json
import random
import sys
from pathlib import Path

W, H = 860, 212
CELL, X0, Y0 = 15, 32, 82  # шаг сетки и её левый верхний угол
PX = 3                     # размер пикселя кота
LOOP = 20                  # секунд на проход туда и обратно
THEMES = {
    "classic": {"empty": "#1c1b36", "scarf": "#8b5cf6",
                "levels": ["#46307d", "#6e40c9", "#a05fd6", "#f08cc0"]},
    "newyear": {"empty": "#172742", "scarf": "#e2384d",
                "levels": ["#1f5a48", "#2f9468", "#5be09a", "#ffd166"]},
}
LEVELS = {"FIRST_QUARTILE": 0, "SECOND_QUARTILE": 1, "THIRD_QUARTILE": 2, "FOURTH_QUARTILE": 3}

COLORS = {"o": "#4a2814", "f": "#f5a850", "d": "#d57f30", "w": "#fff0d8", "p": "#f27f8b",
          "e": "#22130b", "r": "#e2384d", "h": "#ffffff"}
HEAD = [".o.......o.", "ofo.....ofo", "offoooooffo", "offfdfdfffo", "offfffffffo",
        "offefffeffo", "offefffeffo", "opfwwpwwfpo", "offwwwwwffo", ".ooooooooo."]
BODY = ["..oooooooooooo..", ".offdffdffdffff.", "offfdffdffdfffff", "offffdffdfffffff",
        "offfffffffffffff", "offwwwwwwwwwffff", ".oooooooooooooo."]
TAILS = [[".oo", "offo", "offo", "odfo", "offo", ".offo", ".ooffo", "...ooo"],
         ["...oo", "..offo", "..offo", ".odfo", ".offo", ".offo", ".ooffo", "...ooo"]]
HAT = ["..rrr..", "hrrrrr.", "hhrrrrr", ".rrrrrr", "hhhhhhh"]
# сдвиг ближних и дальних лап и какая пара поднята
STEPS = [(-1, 1, None), (0, 0, "far"), (1, -1, None), (0, 0, "near")]


def frame(n, theme):
    """Кадр шага: пиксели собираются в словарь, затем в полоски."""
    px = {}

    def blit(rows, x, y):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != ".":
                    px[x + i, y + j] = c

    near, far, lifted = STEPS[n]
    bob = 1 if lifted else 0
    for xs, shift, fur, name in (((9, 17), far, "d", "far"), ((5, 13), near, "f", "near")):
        for x in xs:
            up = 1 if lifted == name else 0
            blit([f"o{fur}o"] * (3 - up) + ["owwo"], x + shift, 12)
    blit(TAILS[n // 2], 0, 1 - bob)
    blit(BODY, 4, 6 - bob)
    blit(["ssssssss", ".ss", ".ss"], 15, 10 - bob)
    blit(HEAD, 15, -bob)
    if theme == "newyear":
        blit(HAT, 17, -2 - bob)
    colors = {**COLORS, "s": THEMES[theme]["scarf"]}
    out, seen = "", set()
    for x, y in sorted(px, key=lambda p: (p[1], p[0])):
        if (x, y) in seen:
            continue
        w = 1
        while px.get((x + w, y)) == px[x, y]:
            seen.add((x + w, y))
            w += 1
        out += f'<rect x="{(x - 13) * PX}" y="{(y - 16) * PX}" width="{w * PX}" height="{PX}" fill="{colors[px[x, y]]}"/>'
    return f'<g class="f f{n}">{out}</g>'


def draw(weeks, theme, W=W, X0=X0):
    t, r = THEMES[theme], random.Random(2)
    y, far = Y0 - 2, W + 50
    steps = (W + 100) // PX
    css = (
        ".f{visibility:hidden;animation:f .64s linear infinite}.f0{visibility:visible}"
        ".f1{animation-delay:-.48s}.f2{animation-delay:-.32s}.f3{animation-delay:-.16s}"
        "@keyframes f{0%,24.9%{visibility:visible}25%,100%{visibility:hidden}}"
        f".cat{{transform:translate({W // 2}px,{y}px);animation:c {LOOP}s steps({steps}) infinite}}"
        f"@keyframes c{{0%{{transform:translate(-50px,{y}px)}}48%{{transform:translate({far}px,{y}px)}}"
        f"48.01%{{transform:translate({far}px,{y}px) scaleX(-1)}}98%,100%{{transform:translate(-50px,{y}px) scaleX(-1)}}}}"
        f".q{{animation:{LOOP}s infinite}}")
    base = top = ""
    for w, days in enumerate(weeks):
        x = X0 + w * CELL
        for d, level in days:
            cy = Y0 + d * CELL
            base += f'<rect x="{x}" y="{cy}" width="12" height="12" class="n"/>'
            if level is not None:
                top += (f'<rect class="q w{w}" x="{x}" y="{cy}" width="12" height="12" fill="{t["levels"][level]}" '
                        f'style="--x:{r.randint(-8, 8) * PX}px;--y:{H - cy + 6}px;animation-delay:{d * .06:.2f}s"/>')
        if any(level is not None for _, level in days):
            a, b = 48 * (x + 56) / (W + 100), 98 - 50 * (x + 56) / (W + 100)
            css += (f".w{w}{{animation-name:k{w}}}@keyframes k{w}{{0%,{a:.1f}%{{transform:none;opacity:1;animation-timing-function:steps(3)}}"
                    f"{a + 1:.1f}%{{transform:translateY(-9px);opacity:1;animation-timing-function:steps(12)}}"
                    f"{a + 4:.1f}%{{transform:translate(var(--x),var(--y));opacity:1}}{a + 4.1:.1f}%{{transform:none;opacity:0}}"
                    f"{b:.1f}%{{transform:none;opacity:0;animation-timing-function:steps(2)}}{b + 1:.1f}%,100%{{transform:none;opacity:1}}}}")
    snow = ""
    if theme == "newyear":
        css += f".s{{fill:#fff;opacity:.75;animation:s steps(75) infinite}}@keyframes s{{to{{transform:translate(12px,{H + 10}px)}}}}"
        for _ in range(34):
            d = r.uniform(8, 15)
            snow += (f'<rect class="s" x="{r.randrange(0, W, PX)}" y="-4" width="{PX}" height="{PX}" '
                     f'style="animation-duration:{d:.1f}s;animation-delay:-{r.uniform(0, d):.1f}s"/>')
    css += f".n{{fill:{t['empty']}}}@media (prefers-color-scheme:light){{.n{{fill:#e6eaf2}}.s{{fill:#9db7e4}}}}"
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}.s{display:none}}"
    cat = "".join(frame(n, theme) for n in range(4))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Пиксельный кот гуляет по сетке вкладов"><style>{css}</style>'
            f'<g shape-rendering="crispEdges">'
            f'{base}{top}{snow}<g class="cat">{cat}</g></g></svg>\n')


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["weekday"], LEVELS.get(d["contributionLevel"])) for d in w["contributionDays"]] for w in cal["weeks"]]
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (out / f"cat-{theme}.svg").write_text(draw(weeks, theme), encoding="utf-8", newline="\n")
        # для телефона: последние полгода, квадратики крупнее
        (out / f"cat-{theme}.m.svg").write_text(draw(weeks[-24:], theme, 400, 21), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
