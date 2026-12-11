"""Genera le grafiche statiche del profilo (banner, card, titoli, pulsanti)."""
import os
from design import *

A = os.path.join(os.path.dirname(__file__), "..", "..", "img")


def save(name, svg):
    open(os.path.join(A, name), "w").write(svg)



# ---------- Banner ----------
chips, x = "", 56
for t in ["Web", "Mobile", "Backend", "Team"]:
    w = len(t) * 12.5 + 40
    chips += (f'<rect x="{x}" y="282" width="{w}" height="42" rx="10" fill="#18181b" stroke="{BD}"/>'
              f'<text x="{x+w/2}" y="310" text-anchor="middle" style="font:600 20px {F};fill:{TX}">{t}</text>')
    x += w + 12
save("banner.svg", frame(1000, 380, f'''<style>.pl{{animation:p 2.2s ease-in-out infinite}}@keyframes p{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.rg{{animation:rg 18s linear infinite;transform-origin:836px 190px}}@keyframes rg{{to{{transform:rotate(360deg)}}}}</style>
<rect x="56" y="52" width="262" height="40" rx="20" fill="#22c55e" fill-opacity=".1" stroke="#22c55e" stroke-opacity=".4"/>
<circle class="pl" cx="80" cy="72" r="6" fill="#22c55e"/><text x="96" y="79" style="font:600 19px {F};fill:#86efac">Studente · UNISA</text>
<text x="56" y="166" style="font:500 74px {S};fill:url(#ac);letter-spacing:-.5px">Giulio Peluso</text>
<text x="56" y="214" style="font:600 30px {F};fill:url(#ac);letter-spacing:-.3px">Software Developer · Web &amp; Mobile</text>
<text x="56" y="254" style="font:500 22px {F};fill:{MU}">Informatica · Università di Salerno</text>{chips}
<circle cx="836" cy="190" r="112" fill="#0c0c0f" stroke="{BD}"/>
<circle class="rg" cx="836" cy="190" r="124" fill="none" stroke="url(#ac)" stroke-width="1.5" stroke-dasharray="2 10"/>
<circle cx="836" cy="190" r="96" fill="none" stroke="url(#ac)" stroke-width="1.5"/>
<text x="836" y="218" text-anchor="middle" style="font:italic 500 78px {S};fill:url(#ac)">GP</text>'''))

# ---------- Web / Mobile / Team ----------
cols = [("01", "Web", "Siti ed e-commerce,", "dal front-end al DB", "teal"),
        ("02", "Mobile", "App Android Kotlin", "e cross-platform", "green"),
        ("03", "Team", "RAD, SDD, review", "e deploy automatici", "copper")]
inner, defs = "", ""
for k, (n, t, a, b, col) in enumerate(cols):
    x = k * 334
    defs += grad(f"h{k}", C[col])
    inner += (f'<text x="{x+36}" y="58" style="font:600 19px {M};fill:{C[col][1]}">{n}</text>'
              f'<text x="{x+36}" y="110" style="font:500 44px {S};fill:url(#h{k})">{t}</text>'
              f'<text x="{x+36}" y="152" style="font:500 23px {F};fill:{MU}">{e(a)}</text>'
              f'<text x="{x+36}" y="182" style="font:500 23px {F};fill:{MU}">{e(b)}</text>')
    if k:
        inner += f'<line x1="{x}" y1="30" x2="{x}" y2="190" stroke="{BD}"/>'
save("highlights.svg", frame(1000, 220, inner, glow=False, extra=defs))

# ---------- Card progetti ----------
def card(fn, title_, ctx, lines, tags, dot, metric, color):
    tg, x = "", 40
    for t in tags:
        w = len(t) * 11.2 + 30
        tg += (f'<rect x="{x}" y="232" width="{w}" height="40" rx="9" fill="#18181b" stroke="{BD}"/>'
               f'<text x="{x+w/2}" y="258" text-anchor="middle" style="font:500 18px {M};fill:{TX}">{e(t)}</text>')
        x += w + 10
    ds = "".join(f'<text x="40" y="{160+i*32}" style="font:400 24px {F};fill:{MU}">{e(l)}</text>' for i, l in enumerate(lines))
    inner = f'''<style>.ar{{animation:ar 2s ease-in-out infinite}}@keyframes ar{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(3px,-3px)}}}}</style>
<circle cx="49" cy="50" r="8" fill="{dot}"/><text x="68" y="57" style="font:500 19px {M};fill:{DM}">{e(ctx)}</text>
<text x="40" y="114" style="font:500 52px {S};fill:url(#tc)">{e(title_)}</text>{ds}{tg}
<text id="metric" x="958" y="104" text-anchor="end" style="font:700 40px {F};fill:url(#tc)">{metric}</text>
<text x="958" y="132" text-anchor="end" style="font:500 18px {M};fill:{DM}">commit</text>
<g class="ar"><rect x="906" y="222" width="52" height="52" rx="12" fill="#18181b" stroke="{BD}"/><path d="M924 256 L940 240 M927 240 H940 V253" fill="none" stroke="{C[color][0]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>'''
    save(fn, frame(1000, 300, inner, glow=False, extra=grad("tc", C[color])))


card("fantad.svg", "FantaD", "app mobile · team di 6",
     ["Fantacalcio per la Serie D: leghe, inviti,", "punteggi e classifiche. Docs RAD e SDD."],
     ["React Native", "Expo", "TypeScript", "Supabase"], "#3178c6", 20, "blue")
card("vibeshop.svg", "VibeShop", "e-commerce · team di 3",
     ["E-commerce per la musica live: concerti,", "merch, carrello e ordini. Pattern DAO."],
     ["Java", "JSP/Servlet", "MySQL"], "#b07219", 12, "violet")
card("study.svg", "Appunti Unisa", "portale web · culobomb labs",
     ["Appunti e quiz per Informatica UNISA.", "Build Python, CI con Actions, PWA."],
     ["Python", "GitHub Actions", "Firebase", "PWA"], "#3572A5", 82, "rose")
card("site.svg", "Giulio-Site", "sito personale",
     ["Sito responsive scritto da zero,", "senza framework."],
     ["HTML", "CSS", "JavaScript"], "#e34c26", 3, "teal")

# ---------- Titoli di sezione ----------
titles = {
    "t-progetti": ("Progetti in evidenza", "gold"), "t-tecnologie": ("Tecnologie", "gold"),
    "t-attivita": ("Attività", "gold"), "t-contatti": ("Contatti", "gold"),
    "t-chi-sono": ("Chi sono", "gold"), "t-in-breve": ("In breve", "gold"),
    "t-web": ("Web", "teal"), "t-mobile": ("Mobile", "green"), "t-team": ("Lavoro in team", "copper"),
    "t-automazione": ("Automazione", "rose"), "t-approfondisci": ("Approfondisci", "gold"),
    "t-statistiche": ("Statistiche GitHub", "gold"), "t-riepilogo": ("Riepilogo dell'ultimo anno", "gold"),
    "t-commit-progetto": ("Commit per progetto", "gold"), "t-linguaggi": ("Linguaggi", "gold"),
}
TECH = [("java", "Java", "copper"), ("kotlin", "Kotlin", "violet"), ("typescript", "TypeScript", "blue"),
        ("javascript", "JavaScript", "gold"), ("python", "Python", "blue"), ("html", "HTML", "copper"),
        ("css", "CSS", "violet"), ("react-native", "React Native", "teal"), ("android-studio", "Android Studio", "green"),
        ("mysql", "MySQL", "blue"), ("postgresql", "PostgreSQL", "blue"), ("supabase", "Supabase", "green"),
        ("firebase", "Firebase", "gold"), ("git", "Git", "copper"), ("github-actions", "GitHub Actions", "blue"),
        ("vs-code", "VS Code", "teal")]
for a, n, col in TECH:
    titles[f"t-tech-{a}"] = (n, col)
for fn, (t, col) in titles.items():
    save(fn + ".svg", title(t, col))

# ---------- Pulsanti ----------
save("email.svg", button("gpeluso03@gmail.com", "mail"))
save("linkedin.svg", button("LinkedIn", "in", "blue"))
save("btn-progetti.svg", button("Progetti", "grid"))
save("btn-tecnologie.svg", button("Tecnologie", "code"))
save("btn-statistiche.svg", button("Statistiche", "bars"))
save("btn-chi-sono.svg", button("Chi sono", "user"))
save("btn-profilo.svg", button("Torna al profilo", "back", arrow=""))
save("btn-docs.svg", button("Documentazione", "doc", w=400))
for fn, lab, col, ini in [("chip-fantad", "FantaD", "blue", "FD"), ("chip-vibeshop", "VibeShop", "violet", "VS"),
                          ("chip-study", "Appunti Unisa", "rose", "AU"), ("chip-site", "Giulio-Site", "teal", "GS"),
                          ("chip-profilo", "Questo profilo", "gold", "GP")]:
    save(fn + ".svg", button(lab, None, col, w=int(160 + len(lab) * 13.5), initials=ini))
