"""Genera assets/stats.svg con le statistiche GitHub di ObiWanKenode."""
import json, os, sys, html, datetime, urllib.request

USER = os.environ.get("GH_USER", "ObiWanKenode")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "stats.svg")
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"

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
    e = html.escape
    tiles = [("Contributi", s["total"], "nell'ultimo anno"), ("Commit", s["commits"], "nell'ultimo anno"),
             ("Repository", s["repos"], "personali e di team"), ("Streak", s["streak"], f"record: {s['longest']} giorni")]
    t = ""
    for i, (lab, val, sub) in enumerate(tiles):
        x = 40 + i * 235
        t += (f'<rect x="{x}" y="78" width="220" height="118" rx="20" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".3"/>'
              f'<text x="{x+22}" y="110" class="l">{lab}</text><text x="{x+22}" y="158" class="v">{val}</text>'
              f'<text x="{x+22}" y="182" class="s">{e(sub)}</text>')
    wk = s["weeks"] or [0]
    mx = max(wk) or 1
    bw = 920 / len(wk)
    bars = "".join(
        f'<rect x="{40+i*bw+2:.1f}" y="{306-max(4,v/mx*70):.1f}" width="{bw-4:.1f}" height="{max(4,v/mx*70):.1f}" rx="3" fill="#fff" fill-opacity="{.35+.65*v/mx:.2f}"/>'
        for i, v in enumerate(wk))
    tot = sum(v[0] for v in s["langs"].values()) or 1
    top = sorted(s["langs"].items(), key=lambda kv: -kv[1][0])[:6]
    bar, leg, x = "", "", 40.0
    for i, (n, (sz, col)) in enumerate(top):
        w = 920 * sz / tot
        bar += f'<rect x="{x:.1f}" y="352" width="{w:.1f}" height="16" fill="{col}"/>'
        x += w
        lx = 40 + (i % 3) * 307
        ly = 400 + (i // 3) * 30
        leg += (f'<circle cx="{lx+8}" cy="{ly-6}" r="8" fill="{col}" stroke="#fff" stroke-width="2"/>'
                f'<text x="{lx+24}" y="{ly}" class="lg">{e(n)} <tspan opacity=".75">{100*sz/tot:.1f}%</tspan></text>')
    bar += f'<rect x="{x:.1f}" y="352" width="{960-x:.1f}" height="16" fill="#fff" fill-opacity=".3"/>'
    today = datetime.date.today().strftime("%d/%m/%Y")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="460" viewBox="0 0 1000 460">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6a3df0"/><stop offset=".5" stop-color="#3a47d5"/><stop offset="1" stop-color="#00a3ff"/></linearGradient>
<radialGradient id="o"><stop offset="0" stop-color="#ff3cac" stop-opacity=".55"/><stop offset="1" stop-color="#ff3cac" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="1000" height="460" rx="26"/><rect x="40" y="352" width="920" height="16" rx="8"/></clipPath>
<clipPath id="lb"><rect x="40" y="352" width="920" height="16" rx="8"/></clipPath></defs>
<style>.h{{font:800 30px {F};fill:#fff}} .u{{font:600 15px {F};fill:#fff;opacity:.7}} .l{{font:700 17px {F};fill:#fff;opacity:.85}}
.v{{font:800 44px {F};fill:#fff}} .s{{font:500 14px {F};fill:#fff;opacity:.75}} .lg{{font:700 17px {F};fill:#fff}} .k{{font:700 16px {F};fill:#fff;opacity:.85}}
.o{{animation:o 10s ease-in-out infinite}} @keyframes o{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-120px,40px)}}}}</style>
<g clip-path="url(#c)"><rect width="1000" height="460" fill="url(#g)"/><circle class="o" cx="900" cy="60" r="300" fill="url(#o)"/>
<text x="40" y="52" class="h">Attività su GitHub</text><text x="960" y="50" text-anchor="end" class="u">aggiornato il {today}</text>
{t}<text x="40" y="226" class="k">Contributi nelle ultime 26 settimane</text>{bars}
<text x="40" y="340" class="k">Linguaggi nei miei progetti</text><g clip-path="url(#lb)">{bar}</g>{leg}</g></svg>'''


MONTHS = ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic"]
SCALE = ["#ffffff26", "#ffd6f0", "#ff8fd1", "#ff3cac", "#c21fff"]


def heatmap(days):
    if not days:
        return ""
    first = datetime.date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7  # settimana che inizia di domenica, come su GitHub
    mx = max(d["contributionCount"] for d in days) or 1
    cells, months, last_m = "", "", None
    for i, d in enumerate(days):
        k = i + offset
        col, row = k // 7, k % 7
        x, y = 70 + col * 16.5, 80 + row * 16.5
        c = d["contributionCount"]
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
        cells += f'<rect x="{x:.1f}" y="{y:.1f}" width="13" height="13" rx="3.5" fill="{SCALE[lvl]}"><title>{d["date"]}: {c}</title></rect>'
        dt = datetime.date.fromisoformat(d["date"])
        if row == 0 and dt.month != last_m:
            last_m = dt.month
            months += f'<text x="{x:.1f}" y="70" class="m">{MONTHS[dt.month-1]}</text>'
    legend = "".join(f'<rect x="{828+i*18}" y="214" width="13" height="13" rx="3.5" fill="{c}"/>' for i, c in enumerate(SCALE))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="250" viewBox="0 0 1000 250">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b1145"/><stop offset=".6" stop-color="#2a1660"/><stop offset="1" stop-color="#3a47d5"/></linearGradient>
<clipPath id="c"><rect width="1000" height="250" rx="26"/></clipPath></defs>
<style>.h{{font:800 26px {F};fill:#fff}} .m{{font:600 13px {F};fill:#fff;opacity:.75}} .w{{font:600 12px {F};fill:#fff;opacity:.6}}</style>
<g clip-path="url(#c)"><rect width="1000" height="250" fill="url(#g)"/>
<text x="40" y="44" class="h">Calendario dei contributi</text>
{months}<text x="30" y="106" class="w">Lun</text><text x="30" y="139" class="w">Mer</text><text x="30" y="172" class="w">Ven</text>
{cells}<text x="790" y="225" class="w">Meno</text>{legend}<text x="922" y="225" class="w">Più</text></g></svg>'''


def repo_card(r, n, mx, rank):
    e = html.escape
    lang = r.get("primaryLanguage") or {"name": "—", "color": "#8b949e"}
    col = lang.get("color") or "#8b949e"
    owner, name = r["nameWithOwner"].split("/")
    desc = (r.get("description") or "").strip()
    if len(desc) > 70:
        desc = desc[:67].rstrip() + "…"
    pct = n / mx if mx else 0
    bw = 600 * pct
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="150" viewBox="0 0 1000 150">
<defs><linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity=".55"/></linearGradient>
<radialGradient id="gl" cx="0%" cy="50%" r="60%"><stop offset="0" stop-color="{col}" stop-opacity=".22"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect x="2" y="2" width="996" height="146" rx="18"/></clipPath></defs>
<style>.r{{font:800 20px {F};fill:{col}}} .o{{font:600 20px {F};fill:#8b949e}} .n{{font:800 36px {F};fill:#f0f6fc}}
.d{{font:500 21px {F};fill:#c9d1d9}} .c{{font:800 52px {F};fill:#f0f6fc}} .cl{{font:700 18px {F};fill:#8b949e;letter-spacing:2px}} .l{{font:700 19px {F};fill:#c9d1d9}}
.g{{animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}} @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.p{{animation:pl 2s ease-in-out infinite}} @keyframes pl{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}</style>
<g clip-path="url(#c)"><rect width="1000" height="150" fill="#0d1117"/><rect width="1000" height="150" fill="url(#gl)"/>
<rect x="0" y="0" width="8" height="150" fill="{col}"/></g>
<rect x="2" y="2" width="996" height="146" rx="18" fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="2"/>
<text x="40" y="40" class="r">#{rank}</text><text x="82" y="40" class="o">{e(owner)} /</text>
<text x="40" y="82" class="n">{e(name)}</text>
<text x="40" y="114" class="d">{e(desc) if desc else "&#160;"}</text>
<circle cx="48" cy="134" r="0" fill="none"/>
<rect x="40" y="128" width="600" height="8" rx="4" fill="#30363d"/>
<rect class="g" style="transform-origin:40px 0" x="40" y="128" width="{max(bw,8):.1f}" height="8" rx="4" fill="url(#bar)"/>
<circle class="p" cx="742" cy="44" r="8" fill="{col}"/><text x="760" y="51" class="l">{e(lang["name"])}</text>
<text x="958" y="112" text-anchor="end" class="c">{n}</text><text x="958" y="136" text-anchor="end" class="cl">COMMIT</text>
</svg>'''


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
    return f"""<a href="https://github.com/ObiWanKenode"><img src="assets/btn-profilo.svg" width="190" alt="← Torna al profilo" /></a>

# 📈 Statistiche GitHub

<a href="https://github.com/ObiWanKenode"><img src="assets/stats.svg" width="100%" alt="Riepilogo" /></a>

<a href="https://github.com/ObiWanKenode"><img src="assets/heatmap.svg" width="100%" alt="Calendario dei contributi" /></a>

## Riepilogo dell'ultimo anno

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

## Commit per progetto

{repo_rows or "_Nessun commit nell'ultimo anno._"}

## Linguaggi

| Linguaggio | Quota |
|---|---|
{lang_rows}

<sub>Aggiornato automaticamente il {today}.</sub>

<a href="https://github.com/ObiWanKenode"><img src="assets/btn-profilo.svg" width="190" alt="← Torna al profilo" /></a>
"""


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo = {"total": 412, "commits": 356, "prs": 21, "repos": 6, "stars": 6, "streak": 9, "longest": 23,
                "weeks": [3, 0, 5, 12, 8, 2, 0, 14, 22, 9, 4, 6, 18, 25, 11, 7, 0, 3, 16, 20, 13, 9, 27, 31, 12, 19],
                "langs": {"TypeScript": [500, "#3178c6"], "Java": [380, "#b07219"], "HTML": [300, "#e34c26"],
                          "JavaScript": [200, "#f1e05a"], "CSS": [150, "#663399"], "Python": [90, "#3572A5"]}}
        open(OUT, "w").write(render(demo))
    else:
        s = summarize(fetch())
        open(OUT, "w").write(render(s))
        open(os.path.join(os.path.dirname(OUT), "heatmap.svg"), "w").write(heatmap(s["days"]))
        open(os.path.join(os.path.dirname(OUT), "..", "STATS.md"), "w").write(stats_md(s))
