"""Genera assets/stats.svg con le statistiche GitHub di ObiWanKenode."""
import json, os, sys, html, datetime, urllib.request

USER = os.environ.get("GH_USER", "ObiWanKenode")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "stats.svg")
sys.path.insert(0, os.path.dirname(__file__))
from design import F, S, M, BG, BD, TX, MU, DM, SOLID, C, grad, frame, e  # noqa: E402

QUERY = """
query($login:String!){ user(login:$login){
  contributionsCollection{ totalCommitContributions totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
    commitContributionsByRepository(maxRepositories:25){ repository{ nameWithOwner url description primaryLanguage{ name color } } contributions{ totalCount } }
    contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } } }
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:100){ totalCount
    nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
  repositoriesContributedTo(first:100, includeUserRepositories:false, contributionTypes:[COMMIT,PULL_REQUEST,REPOSITORY]){ totalCount
    nodes{ languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        sys.exit(f"GraphQL: {data['errors']}")
    return data["data"]["user"]


def summarize(u):
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cc["contributionCalendar"]["weeks"]]
    longest = cur = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif cur or d["date"] != datetime.date.today().isoformat():
            break
    langs = {}
    for repo in u["repositories"]["nodes"] + u["repositoriesContributedTo"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#cccccc"])[0] += e["size"]
    return {
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"] + u["repositoriesContributedTo"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "streak": cur, "longest": longest, "weeks": weeks[-26:], "langs": langs,
        "issues": cc["totalIssueContributions"], "reviews": cc["totalPullRequestReviewContributions"],
        "days": days,
        "byrepo": [(r["repository"], r["contributions"]["totalCount"]) for r in cc["commitContributionsByRepository"] if r["repository"]["nameWithOwner"].lower() != f"{USER}/{USER}".lower()],
    }


def render(s):
    tiles = [(s["total"], "contributi"), (s["commits"], "commit"), (s["prs"], "pull request"), (s["reviews"], "code review")]
    inner = (f'<text x="40" y="60" style="font:500 28px {S};fill:url(#ac)">Attività su GitHub</text>'
             f'<text x="960" y="56" text-anchor="end" style="font:500 13px {M};fill:{DM}">ultimi 12 mesi</text>')
    for k, (v, l) in enumerate(tiles):
        x = 40 + k * 232
        inner += (f'<rect x="{x}" y="84" width="216" height="110" rx="12" fill="#111114" stroke="{BD}"/>'
                  f'<text x="{x+20}" y="148" style="font:700 44px {F};fill:{TX};letter-spacing:-1.5px">{v}</text>'
                  f'<text x="{x+20}" y="176" style="font:500 14px {M};fill:{DM}">{l}</text>')
    tot = sum(v[0] for v in s["langs"].values()) or 1
    top = sorted(s["langs"].items(), key=lambda kv: -kv[1][0])[:4]
    rest = 100 - sum(100 * v[0] / tot for _, v in top)
    items = [(n, 100 * v[0] / tot, v[1]) for n, v in top] + ([("Altro", rest, "#3f3f46")] if rest > 0.05 else [])
    x, bar, leg = 40.0, "", ""
    for i, (n, p, col) in enumerate(items):
        w = 920 * p / 100
        bar += f'<rect x="{x:.1f}" y="222" width="{w:.1f}" height="8" fill="{col}"/>'
        x += w
        leg += (f'<circle cx="{46+i*184}" cy="262" r="5" fill="{col}"/>'
                f'<text x="{60+i*184}" y="268" style="font:500 15px {F};fill:#d4d4d8">{e(n)} <tspan fill="{DM}">{p:.1f}%</tspan></text>')
    inner += f'<clipPath id="lb"><rect x="40" y="222" width="920" height="8" rx="4"/></clipPath><g clip-path="url(#lb)">{bar}</g>{leg}'
    return frame(1000, 300, inner)


MONTHS = ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic"]
SCALE = ["#1c1c20", "#4a3f26", "#7d6a3d", "#b3954f", "#f3e3b5"]


def heatmap(days):
    if not days:
        return ""
    first = datetime.date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7
    mx = max(d["contributionCount"] for d in days) or 1
    cells, months, last_m = "", "", None
    for i, d in enumerate(days):
        k = i + offset
        col, row = k // 7, k % 7
        x, y = 70 + col * 16.5, 90 + row * 16.5
        c = d["contributionCount"]
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
        cells += f'<rect x="{x:.1f}" y="{y:.1f}" width="13" height="13" rx="3" fill="{SCALE[lvl]}"><title>{d["date"]}: {c}</title></rect>'
        dt = datetime.date.fromisoformat(d["date"])
        if row == 0 and dt.month != last_m:
            last_m = dt.month
            months += f'<text x="{x:.1f}" y="80" style="font:500 13px {M};fill:{DM}">{MONTHS[dt.month-1]}</text>'
    legend = "".join(f'<rect x="{826+i*18}" y="224" width="13" height="13" rx="3" fill="{c}"/>' for i, c in enumerate(SCALE))
    days_l = "".join(f'<text x="28" y="{y}" style="font:500 12px {M};fill:{DM}">{t}</text>' for t, y in [("Lun", 116), ("Mer", 149), ("Ven", 182)])
    inner = (f'<text x="40" y="50" style="font:500 28px {S};fill:url(#ac)">Calendario dei contributi</text>'
             f'{months}{days_l}{cells}<text x="784" y="235" style="font:500 12px {M};fill:{DM}">meno</text>{legend}'
             f'<text x="920" y="235" style="font:500 12px {M};fill:{DM}">più</text>')
    return frame(1000, 260, inner)


def repo_card(r, n, mx, rank):
    lang = r.get("primaryLanguage") or {"name": "—", "color": "#8b949e"}
    col = lang.get("color") or "#8b949e"
    owner, name = r["nameWithOwner"].split("/")
    desc = (r.get("description") or "").strip()
    if len(desc) > 70:
        desc = desc[:67].rstrip() + "…"
    bw = max(8, 620 * (n / mx if mx else 0))
    inner = f'''<style>.g{{animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both;transform-origin:40px 0}} @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}</style>
<text x="40" y="44" style="font:500 15px {M};fill:{SOLID}">#{rank}</text><text x="76" y="44" style="font:500 15px {M};fill:{DM}">{e(owner)} /</text>
<text x="40" y="88" style="font:500 36px {S};fill:url(#ac)">{e(name)}</text>
<text x="40" y="118" style="font:400 18px {F};fill:{MU}">{e(desc) if desc else "&#160;"}</text>
<rect x="40" y="134" width="620" height="6" rx="3" fill="#1c1c20"/><rect class="g" x="40" y="134" width="{bw:.1f}" height="6" rx="3" fill="url(#ac)"/>
<circle cx="736" cy="40" r="6" fill="{col}"/><text x="750" y="45" style="font:500 15px {M};fill:{MU}">{e(lang["name"])}</text>
<text x="958" y="110" text-anchor="end" style="font:700 44px {F};fill:{TX};letter-spacing:-1.5px">{n}</text>
<text x="958" y="136" text-anchor="end" style="font:500 13px {M};fill:{DM}">commit</text>'''
    return frame(1000, 164, inner, glow=False)


CARD_FILES = {"fonzorandy03/fanta_d": "fantad.svg", "denis7kom/website-turbo-layout": "vibeshop.svg",
              "culobomb-labs/study": "study.svg", "obiwankenode/giulio-site": "site.svg"}


def update_cards(byrepo):
    import re
    adir = os.path.dirname(OUT)
    for r, n in byrepo:
        fn = CARD_FILES.get(r["nameWithOwner"].lower())
        p = os.path.join(adir, fn) if fn else None
        if p and os.path.exists(p):
            svg = open(p).read()
            open(p, "w").write(re.sub(r'(<text id="metric"[^>]*>)\d+(</text>)', rf"\g<1>{n}\g<2>", svg))


def stats_md(s):
    days = s["days"]
    active = sum(1 for d in days if d["contributionCount"])
    best = max(days, key=lambda d: d["contributionCount"]) if days else None
    wd = [0] * 7
    for d in days:
        wd[datetime.date.fromisoformat(d["date"]).weekday()] += d["contributionCount"]
    names = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
    fav = names[wd.index(max(wd))] if any(wd) else "—"
    best_s = f'{best["contributionCount"]} ({datetime.date.fromisoformat(best["date"]).strftime("%d/%m/%Y")})' if best else "—"
    tot = sum(v[0] for v in s["langs"].values()) or 1
    lang_rows = "\n".join(f"| {n} | {100*v[0]/tot:.1f}% |" for n, v in sorted(s["langs"].items(), key=lambda kv: -kv[1][0]))
    ranked = sorted(s["byrepo"], key=lambda x: -x[1])
    mx = ranked[0][1] if ranked else 1
    adir = os.path.dirname(OUT)
    for f in os.listdir(adir):
        if f.startswith("repo-") and f.endswith(".svg"):
            os.remove(os.path.join(adir, f))
    cards = []
    for k, (r, n) in enumerate(ranked, 1):
        slug = r["nameWithOwner"].replace("/", "-").lower()
        open(os.path.join(adir, f"repo-{slug}.svg"), "w").write(repo_card(r, n, mx, k))
        cards.append(f'<a href="{r["url"]}"><img src="assets/repo-{slug}.svg" width="100%" alt="{r["nameWithOwner"]}: {n} commit" /></a>')
    repo_rows = "\n".join(cards)
    today = datetime.date.today().strftime("%d/%m/%Y")
    return f"""<a href="https://github.com/ObiWanKenode"><img src="assets/btn-profilo.svg" width="230" alt="← Torna al profilo" /></a>

<img src="assets/t-statistiche.svg" width="100%" alt="Statistiche GitHub" />

<a href="https://github.com/ObiWanKenode"><img src="assets/stats.svg" width="100%" alt="Riepilogo" /></a>

<a href="https://github.com/ObiWanKenode"><img src="assets/heatmap.svg" width="100%" alt="Calendario dei contributi" /></a>

<img src="assets/t-riepilogo.svg" width="100%" alt="Riepilogo dell'ultimo anno" />

| | |
|---|---|
| **Contributi totali** | {s['total']} |
| **Commit** | {s['commits']} |
| **Pull request** | {s['prs']} |
| **Revisioni di pull request** | {s['reviews']} |
| **Issue aperte** | {s['issues']} |
| **Giorni attivi** | {active} su {len(days)} |
| **Media settimanale** | {s['total']/max(1,len(days)/7):.1f} contributi |
| **Giorno più produttivo** | {best_s} |
| **Giorno preferito** | {fav} |
| **Streak attuale** | {s['streak']} giorni |
| **Streak record** | {s['longest']} giorni |
| **Repository (personali e di team)** | {s['repos']} |

<img src="assets/t-commit-progetto.svg" width="100%" alt="Commit per progetto" />

{repo_rows or "_Nessun commit nell'ultimo anno._"}

<img src="assets/t-linguaggi.svg" width="100%" alt="Linguaggi" />

| Linguaggio | Quota |
|---|---|
{lang_rows}

<sub>Aggiornato automaticamente il {today}.</sub>

<a href="https://github.com/ObiWanKenode"><img src="assets/btn-profilo.svg" width="230" alt="← Torna al profilo" /></a>
"""


def bust_cache():
    """Cambia il parametro ?v= delle immagini, così l'app di GitHub non mostra versioni vecchie."""
    import re
    v = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M")
    root = os.path.join(os.path.dirname(OUT), "..")
    for f in ["README.md", "CHI-SONO.md", "TECNOLOGIE.md", "STATS.md"]:
        p = os.path.join(root, f)
        if os.path.exists(p):
            t = open(p).read()
            open(p, "w").write(re.sub(r'(assets/[\w.-]+\.svg)(\?v=[\w-]*)?"', rf'\g<1>?v={v}"', t))


if __name__ == "__main__":
    s = summarize(fetch())
    open(OUT, "w").write(render(s))
    open(os.path.join(os.path.dirname(OUT), "heatmap.svg"), "w").write(heatmap(s["days"]))
    open(os.path.join(os.path.dirname(OUT), "..", "STATS.md"), "w").write(stats_md(s))
    update_cards(s["byrepo"])
    bust_cache()
