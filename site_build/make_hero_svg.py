"""Makes content/assets/hero.svg, the home page's banner: the logo's scene, wide -- Lighthouse's lighthouse (after Split
Rock's) at the edge of a sheer cliff, its keeper's house and pines on the cliff top, and the three robot agents out at
sea in their sailboats, each antenna wired to the lighthouse's vent ball -- on a night sky full of stars, some of which
twinkle, a crescent moon and an island on the horizon. The sky is dark in the light theme too. On a narrower screen the
page crops the band's sides rather than shrinking it, and rounds its corners (style.css, .hero-mark).

The lighthouse, the pines and the ships are drawn by the logo's own generator, frontend/packages/ui/art/logo.py in the
Lighthouse repository, so the banner keeps to the logo; give the path to a checkout of it:

    python3 site_build/make_hero_svg.py --repo ../lighthouse    # from this repository's root; rerun after the logo changes

The stars are placed by a fixed seed, so rerunning it gives the same picture.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERO = ROOT / "content/assets/hero.svg"

W, H = 720, 190            # the picture, in CSS pixels: the home page's column (main.home) is 720 px wide
K = 2.95                   # the scene is drawn in the logo's units (its mark is 64 across); one unit is K px
SEA = 41                   # the horizon, in units
STARS = 150
SEED = 7
# The stars' colours: mostly white, with the logo's own light tints.
COLOURS = ["#ffffff", "#ffffff", "#ffffff", "#fde68a", "#fbcfe8", "#bae6fd", "#c4b5fd", "#99f6e4"]
NIGHT = "#1c1f48"

# the cliff's top, from the left edge out to its edge; the lighthouse on it (its middle, height, widths at the foot and
# the top); the keeper's house (left, width, height); the pines (where, how tall); the ships as in the logo's mark
CLIFF_TOP, CLIFF_EDGE = 25, 92
LIGHTHOUSE = (84.5, 11, 5.6, 4.6)
HOUSE = (66, 9, 4.6)
PINES = ((4, 10), (10, 12), (17, 9), (24, 11), (31, 10), (39, 12), (47, 9), (55, 11), (62, 9))
SHIPS = (("sky", "dome", 126, 51, 8.8, "orange"), ("pink", "box", 165, 44.5, 7.4, "purple"),
         ("teal", "tv", 150, 59.5, 9.8, "yellow"))
MOON = (224, 10)


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def sparkle(x: float, y: float, r: float) -> str:
    """A four-pointed star, the logo's own shape."""
    q = r * 0.18
    return (f"M{x:.1f} {y - r:.1f} Q{x + q:.2f} {y - q:.2f} {x + r:.1f} {y:.1f} Q{x + q:.2f} {y + q:.2f} {x:.1f} {y + r:.1f} "
            f"Q{x - q:.2f} {y + q:.2f} {x - r:.1f} {y:.1f} Q{x - q:.2f} {y - q:.2f} {x:.1f} {y - r:.1f}Z")


def stars(avoid: list[tuple[float, float, float]]) -> list[str]:
    """The sky's stars, above the horizon and clear of `avoid` ((x, y, half-width) in px: nothing below y within it)."""
    rnd = random.Random(SEED)
    out: list[str] = []
    placed: list[tuple[float, float]] = []
    while len(out) < STARS:
        x, y = rnd.uniform(5, W - 5), rnd.uniform(5, SEA * K - 8)
        if any(abs(x - ax) < aw and y > ay for ax, ay, aw in avoid) or any(math.hypot(x - a, y - b) < 10 for a, b in placed):
            continue
        placed.append((x, y))
        attrs = f'fill="{rnd.choice(COLOURS)}" fill-opacity="{rnd.uniform(0.4, 1.0):.2f}"'
        if rnd.random() < 0.45:
            attrs += f' class="t" style="animation-delay:-{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(2.6, 4.8):.1f}s"'
        if rnd.random() < 0.12:
            out.append(f'<path d="{sparkle(x, y, rnd.uniform(2.2, 4))}" {attrs}/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(0.5, 1.3):.2f}" {attrs}/>')
    return out


def waves() -> str:
    rnd = random.Random(3)
    out = []
    for _ in range(26):
        y, x0, w = rnd.uniform(SEA + 2, H / K - 1.5), rnd.uniform(0, W / K - 12), rnd.uniform(6, 16)
        out.append(f'<path d="M{f(x0)} {f(y)} q{f(w / 4)} -1 {f(w / 2)} 0 t{f(w / 2)} 0" fill="none" stroke="#a5bffc" '
                   f'stroke-width=".55" stroke-linecap="round" opacity="{rnd.uniform(.12, .3):.2f}"/>')
    return "".join(out)


def house(x: float, base: float, w: float, h: float) -> str:
    """The keeper's house: cream walls, a dark red pitched roof and a chimney, two lit windows."""
    rt = base - h - w * .38
    return (f'<rect x="{f(x - .6)}" y="{f(base - h - .6)}" width="{f(w + 1.2)}" height="{f(h + .6)}" rx=".8" fill="{NIGHT}"/>'
            f'<path d="M{f(x - 1.4)} {f(base - h + .2)} L{f(x + w / 2)} {f(rt)} L{f(x + w + 1.4)} {f(base - h + .2)}Z" '
            f'fill="{NIGHT}" stroke="{NIGHT}" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<rect x="{f(x + w * .72)}" y="{f(rt + 1)}" width="1.2" height="{f(w * .3)}" fill="{NIGHT}"/>'
            f'<rect x="{f(x)}" y="{f(base - h)}" width="{f(w)}" height="{f(h)}" rx=".4" fill="#f6d9a8"/>'
            f'<path d="M{f(x - 1)} {f(base - h)} L{f(x + w / 2)} {f(rt + .5)} L{f(x + w + 1)} {f(base - h)}Z" fill="#7f1d1d"/>'
            + "".join(f'<rect x="{f(x + w * (.2 + .45 * i))}" y="{f(base - h * .72)}" width="1.7" height="1.7" rx=".3" '
                      'fill="#fde68a"/>' for i in range(2)))


def cliff() -> str:
    """The sheer cliff from the left edge, streaks down its face, grass along its top, foam at its foot."""
    t, e = CLIFF_TOP, CLIFF_EDGE
    top = f"M-1 {t} C 20 {t - 1}, 50 {t}, 70 {f(t + .6)} S 86 {f(t + .8)}, {e} {t + 1}"
    face = (top + f" C {e + 2} {f(t + 1.4)}, {f(e + 2.4)} {t + 3}, {f(e + 1.8)} {t + 6} L {f(e + 2.8)} {t + 13} "
            f"C {f(e + 3.4)} {t + 17}, {f(e + 3.2)} {t + 21}, {f(e + 4.4)} 50 C 70 51.2, 30 51, -1 51.6Z")
    streaks = "".join(f'<path d="M{x} {t + a} L{f(x + .6)} {t + b}" stroke="#6b6699" stroke-width=".7" '
                      'stroke-linecap="round" opacity=".45"/>'
                      for x, a, b in ((88, 3, 15), (80, 2, 21), (70, 3, 12), (58, 2, 19), (44, 1.5, 14), (30, 1, 20), (16, 1, 11)))
    return (f'<path d="{face}" fill="url(#hero-rock)"/>' + streaks +
            f'<path d="{top} C {f(e + .6)} {f(t + 1.4)}, {e} {f(t + 2.2)}, {e - 1} {f(t + 2.4)} C 70 {f(t + 2.8)}, 40 {f(t + 2.2)}, '
            f'-1 {f(t + 2.6)}Z" fill="#2f6b5c"/>'
            f'<path d="{top}" fill="none" stroke="#5fae8c" stroke-width=".8" stroke-linecap="round"/>'
            '<path d="M-1 50.4 C 20 49.6, 40 50.2, 60 49.8 S 86 49.4, 97 48.8 C 99 49.6, 101 50.8, 103 50.6" fill="none" '
            'stroke="#dfe9ff" stroke-width=".9" stroke-linecap="round" opacity=".55"/>')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="a checkout of the Lighthouse repository (its logo's generator)")
    repo = Path(ap.parse_args().repo).expanduser().resolve()
    art = repo / "frontend/packages/ui/art"
    sys.path.insert(0, str(art))
    sys.path.insert(0, str(art / "avatars"))
    import logo  # noqa: E402  (the logo's generator: its tower, pines and ships)

    defs: list[str] = []
    cx, h, w0, w1 = LIGHTHOUSE
    glow, tower, (bx0, by0) = logo.tower(cx, CLIFF_TOP + .8, h, w0, w1, defs)
    ships, wires = [], []
    for hue, kind, sx, wl, size, app in SHIPS:
        drawn, (bx, by) = logo.ship(hue, kind, sx, wl, size, app)
        ships.append((wl, drawn))
        main_colour = logo.P(hue).main
        defs.append(f'<linearGradient id="hero-wire-{hue}" gradientUnits="userSpaceOnUse" x1="{f(bx0)}" y1="{f(by0)}" '
                    f'x2="{f(bx)}" y2="{f(by)}"><stop offset="0" stop-color="#fde68a"/><stop offset="1" stop-color="{main_colour}"/>'
                    '</linearGradient>')
        wires.append(f'<path d="M{f(bx0)} {f(by0)} L{f(bx)} {f(by)}" stroke="url(#hero-wire-{hue})" stroke-width=".6" '
                     'opacity=".6" stroke-linecap="round"/>')
    mx, my = MOON
    far = (f'<circle cx="{mx}" cy="{my}" r="10" fill="url(#hero-moon)"/>'
           f'<path d="M{f(mx + 2.5)} {f(my - 5.6)} A5.6 5.6 0 1 0 {f(mx + 5.6)} {f(my + 3.6)} A4.6 4.6 0 1 1 {f(mx + 2.5)} {f(my - 5.6)}Z" fill="#fff4c7"/>'
           f'<ellipse cx="{mx}" cy="50" rx="5" ry="12" fill="url(#hero-moonshine)"/>'
           '<path d="M196 41 C 200 38.6, 204 37.8, 208 38.4 S 214 37, 218 38.8 C 221 39.6, 224 40.4, 227 41Z" fill="#232c5c"/>'
           f'<ellipse cx="{f(bx0 + 30)}" cy="{f(SEA + 7)}" rx="9" ry="8" fill="url(#hero-shine)"/>')
    pines = "".join(logo.pine(x, CLIFF_TOP + .4 + (x % 3) * .2, ph) for x, ph in PINES)
    scene = (waves() + far + pines + glow + "".join(wires) + cliff() + house(HOUSE[0], CLIFF_TOP + .6, *HOUSE[1:]) + tower
             + "".join(s for _, s in sorted(ships)))
    gradients = (
        f'<radialGradient id="hero-sky" gradientUnits="userSpaceOnUse" cx="{W / 2}" cy="{H * .35}" r="{W * .6:.0f}" '
        f'gradientTransform="translate({W / 2} {H * .35}) scale(1 .55) translate({-W / 2} {-H * .35})">'
        '<stop offset="0" stop-color="#2d2a6e"/><stop offset=".5" stop-color="#1c1c4f"/><stop offset="1" stop-color="#0d0e26"/>'
        '</radialGradient>'
        '<linearGradient id="hero-sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#263774"/>'
        '<stop offset="1" stop-color="#0f1638"/></linearGradient>'
        '<radialGradient id="hero-haze"><stop offset="0" stop-color="#6d5fd6" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#2d2a6e" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="hero-rock" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#55507e"/>'
        '<stop offset="1" stop-color="#2a2850"/></linearGradient>'
        '<radialGradient id="hero-shine"><stop offset="0" stop-color="#fde68a" stop-opacity=".26"/>'
        '<stop offset="1" stop-color="#fde68a" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hero-moon"><stop offset="0" stop-color="#fff7da" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#fff7da" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hero-moonshine"><stop offset="0" stop-color="#fff4c7" stop-opacity=".2"/>'
        '<stop offset="1" stop-color="#fff4c7" stop-opacity="0"/></radialGradient>'
    )
    style = ("<style>.t{animation:twinkle 3.4s ease-in-out infinite}@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.2}}"
             "@media (prefers-reduced-motion:reduce){.t{animation:none}}</style>")
    avoid = ([(bx0 * K, 0, 26), (mx * K, 0, 11 * K)]
             + [(sx * K, (wl - size * 1.6) * K, size * 1.1 * K) for _, _, sx, wl, size, _ in SHIPS])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{style}'
           f'<defs>{gradients}{"".join(defs)}</defs><rect width="{W}" height="{H}" fill="url(#hero-sky)"/>'
           f'<circle cx="{bx0 * K:.0f}" cy="{by0 * K + 30:.0f}" r="150" fill="url(#hero-haze)"/>'
           f'{"".join(stars(avoid))}<rect x="0" y="{SEA * K:.1f}" width="{W}" height="{H - SEA * K:.1f}" fill="url(#hero-sea)"/>'
           f'<g transform="scale({K})">{scene}</g></svg>\n')
    HERO.write_text(svg, encoding="utf-8")
    print(f"{HERO.relative_to(ROOT)}: {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
