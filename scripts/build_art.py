"""Paints the truck, the boards and every quote as plain SVG outlines.

Run on Windows after changing a quote or the design (needs: pip install fonttools).
The daily update does not need this; it only uses art/template.svg and art/lettering.json.
"""
import json
import math
import zlib
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from quotes import QUOTES

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "art"
ART.mkdir(exist_ok=True)

RED, PINK, YELLOW = "#C4162E", "#EE3F7C", "#FFC21A"
GREEN, BLUE, CREAM, INK = "#13884F", "#14357A", "#FFF4D6", "#1B1033"
SKY = "#19A7C9"


class Face:
    def __init__(self, file):
        self.font = TTFont(f"C:/Windows/Fonts/{file}")
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def path(self, text, size, x, y, anchor="middle"):
        if anchor == "middle":
            x -= self.width(text, size) / 2
        s = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".removesuffix(".0"))
        for c in text:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
            x += g.width * s
        return pen.getCommands()


SIGN = Face("COOPBL.TTF")   # big painted lettering
PLAIN = Face("GILB____.TTF")  # small lettering


def painted(d, fill, shade, depth=6, outline=INK, stroke=5):
    """Sign-painter lettering: dark outline, solid drop side, flat face."""
    side = "".join(f'<use href="#{{id}}" x="{i}" y="{i}"/>' for i in range(1, depth + 1))
    pid = f"p{zlib.crc32(d.encode())}"
    return (
        f'<defs><path id="{pid}" d="{d}"/></defs>'
        f'<g fill="{outline}" stroke="{outline}" stroke-width="{stroke}" stroke-linejoin="round">'
        f'<use href="#{pid}"/><use href="#{pid}" x="{depth}" y="{depth}"/></g>'
        f'<g fill="{shade}">{side.replace("{id}", pid)}</g><use href="#{pid}" fill="{fill}"/>'
    )


def flower(x, y, r, petal, tip, heart=YELLOW, n=8):
    out = [f'<g transform="translate({x:.1f} {y:.1f})">']
    for i in range(n):
        out.append(
            f'<g transform="rotate({360 / n * i:.1f})">'
            f'<ellipse cy="{-r * .6:.1f}" rx="{r * .27:.1f}" ry="{r * .42:.1f}" fill="{petal}"/>'
            f'<ellipse cy="{-r * .72:.1f}" rx="{r * .12:.1f}" ry="{r * .22:.1f}" fill="{tip}"/></g>'
        )
    out.append(f'<circle r="{r * .28:.1f}" fill="{heart}"/><circle r="{r * .12:.1f}" fill="{RED}"/></g>')
    return "".join(out)


def leaf(x, y, length, angle, fill=GREEN):
    w = length * .3
    return (
        f'<path transform="translate({x:.1f} {y:.1f}) rotate({angle})" fill="{fill}" '
        f'd="M0 0Q{length / 2:.1f} {-w:.1f} {length} 0Q{length / 2:.1f} {w:.1f} 0 0Z"/>'
    )


def spray(x, y, sx, sy, scale=1.0, petal=PINK, tip=CREAM):
    """Corner bouquet. sx/sy flip it so all four corners face inward."""
    parts = [leaf(26, 26, 74, a) for a in (-4, 24, 66, 94)]
    parts += [leaf(26, 26, 52, 45, SKY)]
    parts.append(flower(26, 26, 36, petal, tip))
    parts += [f'<circle cx="{cx}" cy="{cy}" r="6" fill="{YELLOW}"/>' for cx, cy in ((108, 18), (18, 108))]
    return f'<g transform="translate({x} {y}) scale({sx * scale} {sy * scale})">{"".join(parts)}</g>'


def tape(x, y, w, h, n):
    """Reflective 'chamak patti' strip of diamonds."""
    step = w / n
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{RED}"/>']
    for i in range(n):
        cx, cy = x + step * (i + .5), y + h / 2
        a, b = step * .46, h * .4
        fill = (YELLOW, CREAM, SKY)[i % 3]
        out.append(f'<path fill="{fill}" d="M{cx - a:.1f} {cy}L{cx:.1f} {cy - b:.1f}L{cx + a:.1f} {cy}L{cx:.1f} {cy + b:.1f}Z"/>')
    return "".join(out)


STYLE = """<style>
.sway{animation:sway 3.6s ease-in-out infinite alternate}
.lamp{animation:lamp 1.8s ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}
@keyframes lamp{from{opacity:.25}to{opacity:1}}
@media (prefers-reduced-motion:reduce){.sway,.lamp{animation:none}}
</style>"""


def svg(w, h, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{label}">{STYLE}{body}</svg>\n'
    )


def truck():
    o = []
    add = o.append
    edge = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round"'

    # wheels and mudflaps, behind the body
    add(f'<ellipse cx="500" cy="846" rx="450" ry="16" fill="{INK}" opacity=".28"/>')
    for x in (112, 738):
        add(f'<rect x="{x}" y="690" width="150" height="154" rx="26" fill="#2A2438" {edge}/>')
        add("".join(f'<path d="M{x + 12} {y}h126" stroke="#51496A" stroke-width="5"/>' for y in range(806, 840, 11)))
        add(f'<path d="M{x - 8} 680h166v106q-83 26-166 0Z" fill="{GREEN}" {edge}/>')
        add(f'<path d="M{x + 5} 690h140v88q-70 20-140 0Z" fill="none" stroke="{YELLOW}" stroke-width="4"/>')
    add(f'<path d="{PLAIN.path("Bahawalpur", 23, 187, 750)}" fill="{CREAM}"/>')
    add(f'<path d="{PLAIN.path("Pakistan", 23, 813, 750)}" fill="{CREAM}"/>')

    # chains with heart pendants
    for i, x in enumerate((318, 372, 628, 682)):
        col = (PINK, YELLOW, YELLOW, PINK)[i]
        links = "".join(f'<ellipse cy="{y}" rx="4" ry="7" fill="none" stroke="#B9B4C9" stroke-width="3"/>' for y in range(6, 60, 11))
        add(
            f'<g transform="translate({x} 694)"><g class="sway" style="animation-delay:-{i * .7:.1f}s">{links}'
            f'<path d="M0 94C-30 74-20 54 0 68C20 54 30 74 0 94Z" fill="{col}" stroke="{INK}" stroke-width="3"/></g></g>'
        )

    # body
    add(f'<rect x="66" y="196" width="868" height="440" fill="{YELLOW}" {edge}/>')

    # side posts
    for x in (80, 846):
        add(f'<rect x="{x}" y="250" width="74" height="290" fill="{GREEN}" stroke="{INK}" stroke-width="4"/>')
        for k, y in enumerate((298, 395, 492)):
            add(f'<path d="M{x + 37} {y - 46}L{x + 71} {y}L{x + 37} {y + 46}L{x + 3} {y}Z" fill="{(PINK, BLUE, PINK)[k]}"/>')
            add(flower(x + 37, y, 27, CREAM, (RED, PINK, RED)[k]))

    # quote panel
    add(f'<rect x="168" y="250" width="664" height="290" rx="6" fill="{RED}" stroke="{INK}" stroke-width="4"/>')
    dots = [(182 + i * 636 / 36, y) for i in range(37) for y in (263, 527)]
    dots += [(x, 263 + i * 264 / 15) for i in range(1, 15) for x in (182, 818)]
    add(f'<g fill="{CREAM}">' + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5"/>' for a, b in dots) + "</g>")
    add(f'<path d="M232 276H768Q768 312 806 312V478Q768 478 768 514H232Q232 478 194 478V312Q232 312 232 276Z" fill="{BLUE}" stroke="{YELLOW}" stroke-width="5"/>')
    for x, y, sx, sy in ((180, 262, 1, 1), (820, 262, -1, 1), (180, 528, 1, -1), (820, 528, -1, -1)):
        add(spray(x, y, sx, sy, .72))
    add("<!--QUOTE-->")

    # tailgate
    add(f'<rect x="80" y="552" width="840" height="72" fill="{SKY}" stroke="{INK}" stroke-width="4"/>')
    add(f'<rect x="90" y="561" width="820" height="54" fill="none" stroke="{CREAM}" stroke-width="3"/>')
    for x, s in ((122, 1), (878, -1)):
        add(leaf(x, 588, 50, 0 if s > 0 else 180, BLUE) + flower(x, 588, 26, RED, CREAM))
    add(painted(SIGN.path("Websites, Flutter apps, WordPress", 34, 500, 599), CREAM, BLUE, 3, stroke=4))

    # crown
    top = lambda x: 26 + ((x - 500) / 478) ** 2 * 78
    for i in range(27):
        x = 34 + i * 932 / 26
        add(f'<circle cx="{x:.1f}" cy="{top(x):.1f}" r="21" fill="{(PINK, SKY, YELLOW, GREEN)[i % 4]}" stroke="{INK}" stroke-width="4"/>')
        add(f'<circle cx="{x:.1f}" cy="{top(x) - 4:.1f}" r="7" fill="{CREAM}"/>')
    add(f'<path d="M22 212V104Q500 -52 978 104V212Z" fill="{RED}" {edge}/>')
    add(f'<path d="M38 200V116Q500 -30 962 116V200Z" fill="none" stroke="{YELLOW}" stroke-width="5"/>')
    add(leaf(500, 68, 96, 4) + leaf(500, 68, 96, 176) + leaf(500, 68, 60, 24, SKY) + leaf(500, 68, 60, 156, SKY))
    add(flower(500, 62, 27, CREAM, PINK))
    add(painted(SIGN.path("Ahtasham Farooq", 96, 497, 171), YELLOW, PINK, 7, stroke=7))
    for i in range(24):  # hanging fringe
        x = 22 + i * 956 / 24
        w = 956 / 24
        add(f'<path d="M{x:.1f} 212h{w:.1f}q0 28-{w / 2:.1f} 28t-{w / 2:.1f}-28Z" fill="{(GREEN, CREAM, PINK, YELLOW)[i % 4]}" stroke="{INK}" stroke-width="3"/>')

    # bumper, lamps, plate
    add(tape(50, 636, 900, 50, 30))
    add(f'<rect x="50" y="636" width="900" height="50" fill="none" {edge}/>')
    for x in (88, 912):
        add(f'<circle cx="{x}" cy="661" r="22" fill="{INK}"/><circle cx="{x}" cy="661" r="16" fill="#7A0C1C"/>')
        add(f'<circle class="lamp" cx="{x}" cy="661" r="16" fill="#FF5A3C"/><circle cx="{x - 5}" cy="655" r="4" fill="{CREAM}"/>')
    add(f'<rect x="402" y="646" width="196" height="76" rx="9" fill="{CREAM}" {edge}/>')
    add(f'<circle cx="415" cy="659" r="3.5" fill="{INK}"/><circle cx="585" cy="659" r="3.5" fill="{INK}"/>')
    add(f'<g fill="{INK}"><!--DATE--></g>')
    return "".join(o)


def balanced(text, size, max_width):
    """Break into the fewest lines that fit, with line lengths as even as possible."""
    words = text.split()

    def best(start, lines):
        if lines == 1:
            w = SIGN.width(" ".join(words[start:]), size)
            return (w, [" ".join(words[start:])]) if w <= max_width else (math.inf, [])
        options = [(math.inf, [])]
        for end in range(start + 1, len(words) - lines + 2):
            head = " ".join(words[start:end])
            w = SIGN.width(head, size)
            if w > max_width:
                break
            tail_w, tail = best(end, lines - 1)
            options.append((max(w, tail_w), [head] + tail))
        return min(options, key=lambda v: v[0])

    for n in range(1, len(words) + 1):
        w, lines = best(0, n)
        if w < math.inf:
            return lines
    return None


def quote_art(text, by):
    for size in range(66, 30, -2):
        lines = balanced(text, size, 510)
        if lines and len(lines) * size * 1.12 <= 158:
            break
    else:
        raise SystemExit(f"Quote is too long for the panel: {text}")
    lead = size * 1.12
    block = lead * (len(lines) - 1) + size * .72
    y = 378 - block / 2 + size * .72
    d = "".join(SIGN.path(line, size, 500, y + i * lead) for i, line in enumerate(lines))
    return f'<path d="{d}" fill="{CREAM}"/><path d="{PLAIN.path(by, 30, 500, 494)}" fill="{YELLOW}"/>'


def board(title, sub, face, title_fill, shade, petal, w=490, h=170):
    size = 50
    while SIGN.width(title, size) > w - 190:
        size -= 1
    sub_size = 27
    while PLAIN.width(sub, sub_size) > w - 60:
        sub_size -= .5
    body = (
        f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="14" fill="{face}" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="15" y="15" width="{w - 30}" height="{h - 30}" rx="7" fill="none" stroke="{YELLOW}" stroke-width="4"/>'
        + leaf(46, 66, 42, 60) + leaf(w - 46, 66, 42, 120)
        + flower(46, 58, 27, petal, CREAM) + flower(w - 46, 58, 27, petal, CREAM)
        + painted(SIGN.path(title, size, w / 2 - 2, 80), title_fill, shade, 4, stroke=5)
        + f'<path d="{PLAIN.path(sub, sub_size, w / 2, 131)}" fill="{CREAM}"/>'
    )
    return svg(w, h, f"{title}: {sub}", body)


def skills():
    rows = [["Flutter", "React", "Node.js", "WordPress"], ["JavaScript", "TypeScript", "Dart", "Python", "PHP"], ["Firebase", "MongoDB", "MySQL", "REST APIs"]]
    colours = [(RED, YELLOW), (BLUE, CREAM), (GREEN, CREAM), (PINK, INK), (YELLOW, INK), (SKY, INK)]
    o, k = [], 0
    for r, row in enumerate(rows):
        size, gap = 34, 14
        widths = [SIGN.width(t, size) for t in row]
        pad = (1000 - 12 - gap * (len(row) - 1) - sum(widths)) / len(row)
        x, y = 6, 6 + r * 80
        for t, tw in zip(row, widths):
            w = tw + pad
            face, ink = colours[k % 6]
            k += 1
            o.append(
                f'<path d="M{x + 18:.1f} {y}H{x + w - 18:.1f}L{x + w:.1f} {y + 33}L{x + w - 18:.1f} {y + 66}H{x + 18:.1f}L{x:.1f} {y + 33}Z" '
                f'fill="{face}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="{SIGN.path(t, size, x + w / 2, y + 45)}" fill="{ink}"/>'
            )
            x += w + gap
        k += 1
    return svg(1000, 238, "Works with " + ", ".join(t for row in rows for t in row), "".join(o))


def save(name, content):
    (ART / name).write_text(content, encoding="utf-8", newline="\n")


BOARDS = {
    "nyxra": ("Nyxra", "Voice assistant in Urdu and English", BLUE, YELLOW, PINK, PINK),
    "leadreach": ("LeadReach AI", "AI-powered outreach workspace", RED, CREAM, BLUE, SKY),
    "face-attendance": ("Face Attendance", "Attendance by face recognition", GREEN, YELLOW, RED, RED),
    "seattle-weather": ("Seattle Weather", "Weather prediction with ML", PINK, CREAM, BLUE, BLUE),
    "portfolio": ("Portfolio", "See my work", SKY, CREAM, BLUE, RED),
    "linkedin": ("LinkedIn", "Connect with me", BLUE, YELLOW, RED, PINK),
    "email": ("Email", "Start a project", RED, YELLOW, PINK, SKY),
}

if __name__ == "__main__":
    save("template.svg", svg(1000, 866, "{LABEL}", truck()))
    save("skills.svg", skills())
    for name, args in BOARDS.items():
        save(f"{name}.svg", board(*args))
    months = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    lettering = {
        "dates": {
            f"{m + 1}-{d}": f'<path d="{SIGN.path(f"{d} {months[m]}", 44, 500, 701)}"/>'
            for m in range(12) for d in range(1, 32)
        },
        "quotes": [{"text": t, "by": b, "art": quote_art(t, b)} for t, b in QUOTES],
    }
    save("lettering.json", json.dumps(lettering, ensure_ascii=False, indent=0))
    print(f"{len(QUOTES)} quotes painted")
