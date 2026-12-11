"""Genera le grafiche statiche del profilo (banner, card, titoli, pulsanti)."""
import os
from design import *

A = os.path.join(os.path.dirname(__file__), "..", "..", "assets")


def save(name, svg):
    open(os.path.join(A, name), "w").write(svg)


# ---------- Banner ----------
chips, x = "", 56
for t in ["Web", "Mobile", "Backend", "Team"]:
    w = len(t) * 10 + 34
    chips += (f'<rect x="{x}" y="262" width="{w}" height="34" rx="8" fill="#18181b" stroke="{BD}"/>'
              f'<text x="{x+w/2}" y="284" text-anchor="middle" style="font:500 16px {F};fill:#d4d4d8">{t}</text>')
    x += w + 10
code = [[("const ", SOLID), ("giulio", TX), (" = {", DM)],
        [("  role", "#d4d4d8"), (": ", DM), ('"Software Developer"', "#e8d5a3"), (",", DM)],
        [("  stack", "#d4d4d8"), (": [", DM), ('"Web"', "#e8d5a3"), (", ", DM), ('"Mobile"', "#e8d5a3"), ("],", DM)],
        [("  based", "#d4d4d8"), (": ", DM), ('"Salerno, IT"', "#e8d5a3"), (",", DM)],
        [("};", DM)]]
cl = "".join(f'<text x="640" y="{150+i*26}" style="font:500 16px {M}" xml:space="preserve"><tspan fill="#3f3f46">{i+1}  </tspan>'
             + "".join(f'<tspan fill="{c}">{e(s)}</tspan>' for s, c in l) + "</text>" for i, l in enumerate(code))
save("banner.svg", frame(1000, 360, f'''<style>.cur{{animation:b 1.1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}} .pl{{animation:p 2.2s ease-in-out infinite}}@keyframes p{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}</style>
<rect x="56" y="56" width="214" height="30" rx="15" fill="#22c55e" fill-opacity=".1" stroke="#22c55e" stroke-opacity=".35"/>
<circle class="pl" cx="76" cy="71" r="5" fill="#22c55e"/><text x="90" y="77" style="font:500 15px {F};fill:#86efac">Studente · UNISA</text>
<text x="56" y="150" style="font:500 60px {S};fill:url(#ac);letter-spacing:-.5px">Giulio Peluso</text>
<text x="56" y="194" style="font:600 25px {F};fill:url(#ac);letter-spacing:-.4px">Software Developer · Web &amp; Mobile</text>
<text x="56" y="230" style="font:400 18px {F};fill:{MU}">Informatica, Università degli Studi di Salerno</text>{chips}
<rect x="614" y="92" width="342" height="190" rx="12" fill="#0c0c0f" stroke="{BD}"/><line x1="614" y1="124" x2="956" y2="124" stroke="{BD}"/>
<circle cx="634" cy="108" r="5" fill="#3f3f46"/><circle cx="652" cy="108" r="5" fill="#3f3f46"/><circle cx="670" cy="108" r="5" fill="#3f3f46"/>
<text x="936" y="113" text-anchor="end" style="font:500 13px {M};fill:{DM}">profile.ts</text>{cl}
<rect class="cur" x="684" y="240" width="9" height="18" fill="{SOLID}"/>'''))

# ---------- Web / Mobile / Team ----------
cols = [("01", "Web", "Siti ed e-commerce", "dal front-end al database", "teal"),
        ("02", "Mobile", "App Android in Kotlin", "e cross-platform con Expo", "green"),
        ("03", "Team", "RAD, SDD, code review", "e deploy automatizzati", "copper")]
inner, defs = "", ""
for k, (n, t, a, b, col) in enumerate(cols):
    x = k * 334
    defs += grad(f"h{k}", C[col])
    inner += (f'<text x="{x+40}" y="58" style="font:500 15px {M};fill:{C[col][1]}">{n}</text>'
              f'<text x="{x+40}" y="102" style="font:500 36px {S};fill:url(#h{k})">{t}</text>'
              f'<text x="{x+40}" y="138" style="font:400 18px {F};fill:{MU}">{e(a)}</text>'
              f'<text x="{x+40}" y="162" style="font:400 18px {F};fill:{MU}">{e(b)}</text>')
    if k:
        inner += f'<line x1="{x}" y1="30" x2="{x}" y2="170" stroke="{BD}"/>'
save("highlights.svg", frame(1000, 200, inner, glow=False, extra=defs))

# ---------- Card progetti ----------
def card(fn, title_, ctx, lines, tags, dot, metric, color):
    tg, x = "", 40
    for t in tags:
        w = len(t) * 9.4 + 26
        tg += (f'<rect x="{x}" y="208" width="{w}" height="30" rx="7" fill="#18181b" stroke="{BD}"/>'
               f'<text x="{x+w/2}" y="228" text-anchor="middle" style="font:500 14px {M};fill:#d4d4d8">{e(t)}</text>')
        x += w + 8
    ds = "".join(f'<text x="40" y="{142+i*27}" style="font:400 19px {F};fill:{MU}">{e(l)}</text>' for i, l in enumerate(lines))
    inner = f'''<style>.ar{{animation:ar 2s ease-in-out infinite}}@keyframes ar{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(3px,-3px)}}}}</style>
<circle cx="48" cy="50" r="6" fill="{dot}"/><text x="64" y="55" style="font:500 15px {M};fill:{DM}">{e(ctx)}</text>
<text x="40" y="100" style="font:500 44px {S};fill:url(#tc)">{e(title_)}</text>{ds}{tg}
<text id="metric" x="958" y="100" text-anchor="end" style="font:700 30px {F};fill:url(#tc)">{metric}</text>
<text x="958" y="124" text-anchor="end" style="font:500 13px {M};fill:{DM}">commit</text>
<g class="ar"><rect x="914" y="196" width="44" height="44" rx="10" fill="#18181b" stroke="{BD}"/><path d="M929 225 L943 211 M932 211 H943 V222" fill="none" stroke="{C[color][0]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'''
    save(fn, frame(1000, 270, inner, glow=False, extra=grad("tc", C[color])))


card("fantad.svg", "FantaD", "app mobile · team di 6",
     ["Fantacalcio per la Serie D: leghe, inviti, punteggi", "da regolamento e classifiche. Documentazione RAD e SDD."],
     ["React Native", "Expo", "TypeScript", "Supabase"], "#3178c6", 20, "blue")
card("vibeshop.svg", "VibeShop", "e-commerce · team di 3",
     ["E-commerce per la musica live: concerti, artisti,", "merchandising, carrello e ordini. Architettura DAO."],
     ["Java", "JSP/Servlet", "MySQL"], "#b07219", 12, "violet")
card("study.svg", "Appunti Unisa", "portale web · culobomb labs",
     ["Appunti, quaderni e quiz per Informatica UNISA. Build in", "Python, deploy con GitHub Actions, PWA e Firebase."],
     ["Python", "GitHub Actions", "Firebase", "PWA"], "#3572A5", 82, "rose")
card("site.svg", "Giulio-Site", "sito personale · progetto individuale",
     ["Sito responsive scritto da zero, senza framework.", "Ospita anche le pagine di supporto delle mie app."],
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
save("btn-docs.svg", button("Documentazione", "doc", w=360))
for fn, lab, col, ini in [("chip-fantad", "FantaD", "blue", "FD"), ("chip-vibeshop", "VibeShop", "violet", "VS"),
                          ("chip-study", "Appunti Unisa", "rose", "AU"), ("chip-site", "Giulio-Site", "teal", "GS"),
                          ("chip-profilo", "Questo profilo", "gold", "GP")]:
    save(fn + ".svg", button(lab, None, col, w=int(150 + len(lab) * 11), initials=ini))
