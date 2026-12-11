"""Stile grafico condiviso del profilo: grafite, finiture oro, titoli serif."""
import html

e = html.escape
F = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
S = "'Playfair Display',Didot,'Bodoni 72','Iowan Old Style',Georgia,serif"
M = "'JetBrains Mono','SFMono-Regular',Consolas,Menlo,monospace"
BG, PN, BD, TX, MU, DM = "#09090b", "#111114", "#2e2e33", "#fafafa", "#d4d4d8", "#a1a1aa"
GOLD = ("#f3e3b5", "#c9a961")
SOLID = "#d4b46a"

# Colori abbinati per titoli e accenti
C = {
    "gold": GOLD,
    "blue": ("#bcd4f6", "#5f86c9"),     # FantaD
    "violet": ("#d6c6f5", "#8a6fd1"),   # VibeShop
    "green": ("#c4ebd1", "#5fae84"),    # Mobile
    "teal": ("#b9eef0", "#4fb3bf"),     # Web, Giulio-Site
    "copper": ("#f5d2bd", "#c98463"),   # Team
    "rose": ("#f3c6d3", "#c9708f"),     # Appunti Unisa
}


def grad(id_, c, vertical=False):
    x2, y2 = ("0", "1") if vertical else ("1", "1")
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c[0]}"/><stop offset="1" stop-color="{c[1]}"/></linearGradient>')


def frame(w, h, inner, glow=True, extra="", rx=16):
    g = ('<radialGradient id="gl" cx="50%" cy="0%" r="60%"><stop offset="0" stop-color="#c9a961" stop-opacity=".16"/>'
         '<stop offset="1" stop-color="#c9a961" stop-opacity="0"/></radialGradient>') if glow else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{grad("ac", GOLD)}{g}
<pattern id="gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity=".045"/></pattern>
<linearGradient id="tl" x1="0" x2="1"><stop offset="0" stop-color="#f3e3b5" stop-opacity="0"/><stop offset=".5" stop-color="#f3e3b5"/><stop offset="1" stop-color="#f3e3b5" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{extra}</defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#gr)"/>{f'<rect width="{w}" height="{h}" fill="url(#gl)"/>' if glow else ""}
<rect x="{w*0.15:.0f}" y="0" width="{w*0.7:.0f}" height="1.5" fill="url(#tl)"/></g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx-.5}" fill="none" stroke="{BD}"/>{inner}</svg>'''


def title(text, color="gold", size=42):
    c = C[color]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="84" viewBox="0 0 1000 84"><defs>{grad("t", c)}
<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{c[1]}"/><stop offset=".6" stop-color="{c[1]}" stop-opacity=".25"/><stop offset="1" stop-color="{c[1]}" stop-opacity="0"/></linearGradient></defs>
<text x="0" y="52" style="font:500 {size}px {S};fill:url(#t)">{e(text)}</text><rect x="0" y="74" width="1000" height="1.5" fill="url(#ln)"/></svg>'''


ICONS = {
    "mail": '<path d="M-7 -5 L0 1 L7 -5 M-7 -5 H7 V6 H-7 Z" fill="none" stroke="#09090b" stroke-width="2" stroke-linejoin="round"/>',
    "in": f'<text x="0" y="6" text-anchor="middle" style="font:800 17px {F};fill:#09090b">in</text>',
    "grid": '<g fill="#09090b"><rect x="-7" y="-7" width="6" height="6" rx="1.5"/><rect x="1" y="-7" width="6" height="6" rx="1.5"/><rect x="-7" y="1" width="6" height="6" rx="1.5"/><rect x="1" y="1" width="6" height="6" rx="1.5"/></g>',
    "code": f'<text x="0" y="5" text-anchor="middle" style="font:800 13px {M};fill:#09090b">&lt;/&gt;</text>',
    "bars": '<g fill="#09090b"><rect x="-7" y="0" width="4" height="7" rx="1"/><rect x="-2" y="-5" width="4" height="12" rx="1"/><rect x="3" y="-8" width="4" height="15" rx="1"/></g>',
    "doc": '<g fill="none" stroke="#09090b" stroke-width="2" stroke-linecap="round"><path d="M-6 -8 H3 L6 -5 V8 H-6 Z" stroke-linejoin="round"/><path d="M-3 -1 H3 M-3 3 H3"/></g>',
    "user": '<g fill="#09090b"><circle cx="0" cy="-3" r="4"/><path d="M-7 8 C-7 2 7 2 7 8 Z"/></g>',
    "back": '<path d="M5 0 H-6 M-1 -5 L-6 0 L-1 5" fill="none" stroke="#09090b" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
}


def button(label, icon, color="gold", w=440, arrow="→", initials=None):
    h = 84
    c = C[color]
    ic = f'<text x="0" y="5" text-anchor="middle" style="font:800 13px {F};fill:#09090b">{e(initials)}</text>' if initials else ICONS[icon]
    inner = (f'<rect x="22" y="22" width="40" height="40" rx="10" fill="url(#bi)"/><g transform="translate(42 42) scale(1.25)">{ic}</g>'
             f'<text x="80" y="51" style="font:600 23px {F};fill:{TX}">{e(label)}</text>'
             f'<text x="{w-26}" y="51" text-anchor="end" style="font:600 23px {F};fill:{c[1]}">{arrow}</text>')
    return frame(w, h, inner, glow=False, extra=grad("bi", c), rx=16)
