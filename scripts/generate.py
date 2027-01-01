"""Builds the red-pixel SVG panels. With GITHUB_TOKEN set it fills in live stats."""
import base64, datetime as dt, io, json, math, os, re, urllib.request
from html import escape

USER = "Kartik-IN"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
BG, RED, DIM, PINK, TXT, MUTE = "#060a12", "#3b82f6", "#0c1a3a", "#93c5fd", "#f1f5f9", "#94a3b8"
# the header keeps the original red palette while the rest of the page is blue
HEADER_RED, HEADER_DIM, HEADER_MID, HEADER_PINK = "#ee1c25", "#3a070c", "#8f0d16", "#f4656c"
HEADER_TXT, HEADER_MUTE, HEADER_BG = "#f5eeee", "#9a8487", "#0d0306"
ACCENT = "#2dd4bf"  # teal: marks the current/active item, blue is the main colour
W = 900

# ---------- edit your details here ----------
TAGLINE = "Building reliable cloud infrastructure and automated delivery systems."
LOCATION = "Maharashtra, India"
LOG = [("HEAD -> main", "building: Terraform modules and secure CI/CD pipelines"),
       ("", "learning: AWS security patterns"),
       ("", "seeking: DevOps / Cloud / Data Engineering role"),
       ("", "freelancing: Power BI / Tableau developer since 2022"),
       ("", "init: Final-year E&TC undergraduate")]
STACK = ["AWS", "Docker", "Kubernetes", "Terraform", "Jenkins", "GH Actions",
         "CloudFormation", "Argo CD", "Prometheus", "Grafana", "CloudWatch",
         "Python", "Bash", "PostgreSQL", "Linux", "Git"]
PROJECTS = [
    ("github-actions-log-analyzer", "Python", ["Explainable analysis for failed", "GitHub Actions jobs."]),
    ("multi-cluster-gitops", "Shell", ["Argo CD hub-and-spoke delivery", "across two Amazon EKS clusters."]),
    ("devsecops-nodejs-app", "JavaScript", ["Jenkins + Docker pipeline with", "security scanning, on AWS EC2."]),
    ("KodeKloud-100days-Devops", "Labs", ["100-day hands-on DevOps", "learning journey."])]
# --------------------------------------------

def rect(x, y, w, h, fill, r=2, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'

def text(x, y, s, size=14, fill=TXT, bold=True, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

def cursor(x, y, h):
    # blinking terminal cursor
    return (f'<rect x="{x:.1f}" y="{y}" width="8" height="{h}" fill="{RED}">'
            f'<animate attributeName="opacity" values="1;0;1" keyTimes="0;0.5;1" dur="1s" repeatCount="indefinite"/></rect>')

def title(name, cmd="", x=30):
    return rect(x, 27, 12, 12, RED) + text(x + 22, 39, name, 18) + text(x + 34 + len(name) * 11, 39, cmd, 13, MUTE, False)

def save(name, h, body, w=W, bg=BG):
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                f'font-family="JetBrains Mono,Consolas,Menlo,monospace">{rect(0,0,w,h,bg,14)}{body}</svg>')

def query(q):
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if "errors" in res:
        raise SystemExit(res["errors"])
    return res["data"]["user"]

def fetch():
    return query("""query($u:String!){user(login:$u){avatarUrl(size:200)
      pullRequests{totalCount} issues{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
        nodes{stargazerCount languages(first:10){edges{size node{name}}}}}
      contributionsCollection{totalCommitContributions
        contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}""")

def portrait(url):
    try:
        from PIL import Image, ImageOps
        img = Image.open(io.BytesIO(urllib.request.urlopen(url).read())).convert("L")
        img = ImageOps.autocontrast(img).resize((46, 46))
    except Exception as e:
        print("portrait skipped:", e)
        return None
    ramp = ["#24040a", "#55080f", HEADER_MID, HEADER_RED, HEADER_PINK, "#ffa0a4"]
    return "".join(rect(30 + x * 5.6, 22 + y * 5.6, 4.8, 4.8, ramp[img.getpixel((x, y)) * 6 // 256], 1)
                   for y in range(46) for x in range(46))

GLYPHS = {"K": "10001 10010 10100 11000 10100 10010 10001", "A": "01110 10001 10001 11111 10001 10001 10001",
          "R": "11110 10001 10001 11110 10100 10010 10001", "T": "11111 00100 00100 00100 00100 00100 00100",
          "I": "11111 00100 00100 00100 00100 00100 11111"}

def header(art):
    body = art or "".join(rect(30 + x * 20, 22 + y * 20, 17, 17, [HEADER_DIM, HEADER_MID, HEADER_RED][(x * 7 + y * 3) % 3])
                          for x in range(13) for y in range(13))
    for i, ch in enumerate("KARTIK"):
        for y, row in enumerate(GLYPHS[ch].split()):
            for x, bit in enumerate(row):
                if bit == "1":
                    d = (i * 5 + x) * 0.03
                    body += (f'<rect x="{330+i*90+x*15}" y="{55+y*15}" width="13" height="13" rx="2" fill="{HEADER_RED}">'
                             f'<animate attributeName="opacity" values="1;.55;1" dur="3s" begin="{d:.2f}s" repeatCount="indefinite"/></rect>')
    words, lines = TAGLINE.split(), [""]
    for w in words:
        if len(lines[-1] + w) > 52: lines.append("")
        lines[-1] += w + " "
    # typewriter reveal: the tagline is clipped by a rectangle that widens over time
    body += ('<defs><clipPath id="tagline-clip"><rect x="325" y="180" width="0" height="90">'
             '<animate attributeName="width" from="0" to="560" dur="3s" begin="0.5s" fill="freeze"/>'
             '</rect></clipPath></defs>')
    body += '<g clip-path="url(#tagline-clip)">' + "".join(text(330, 200 + i * 24, l, 16, HEADER_TXT) for i, l in enumerate(lines)) + '</g>'
    body += rect(330, 244, 10, 10, HEADER_RED) + text(348, 254, LOCATION, 13, HEADER_MUTE, False)
    save("header", 300, body, bg=HEADER_BG)

def about():
    h = 80 + len(LOG) * 36
    body = title("about", "git log --graph") + rect(44, 74, 3, (len(LOG) - 1) * 36, RED, 0)
    for i, (ref, msg) in enumerate(LOG):
        y = 74 + i * 36
        # each commit fades in after the one above it, like a log being printed
        line = rect(39, y - 7, 13, 13, BG if i == 0 else RED, 3, f'stroke="{ACCENT if i == 0 else RED}" stroke-width="2"')
        sha = format(abs(hash_str(msg)), "07x")[:7]
        line += text(70, y + 4, sha, 13, MUTE, False)
        if ref: line += text(140, y + 4, f"({ref})", 13, ACCENT)
        line += text(140 + (len(ref) + 3) * 8 if ref else 140, y + 4, msg, 13)
        body += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.6s" '
                 f'begin="{0.3 + i * 0.5:.1f}s" fill="freeze"/>{line}</g>')
    save("about", h, body)

def hash_str(s):
    n = 2166136261
    for c in s: n = (n ^ ord(c)) * 16777619 % 2**32
    return n

LOGO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos")
# official logos (Devicon originals) stored in scripts/logos; CloudFormation and CloudWatch
# have no service-specific logo there, so they use the AWS logo
LOGOS = {"AWS": "amazonwebservices-original", "Docker": "docker-original", "Kubernetes": "kubernetes-plain",
         "Terraform": "terraform-original", "Jenkins": "jenkins-original", "GH Actions": "githubactions-original",
         "CloudFormation": "amazonwebservices-original", "Argo CD": "argocd-original",
         "Prometheus": "prometheus-original", "Grafana": "grafana-original", "CloudWatch": "amazonwebservices-original",
         "Python": "python-original", "Bash": "bash-original", "PostgreSQL": "postgresql-original",
         "Linux": "linux-plain", "Git": "git-original"}

DARK_LOGOS = {"AWS", "CloudFormation", "CloudWatch", "Linux", "Bash"}

def logo_inner(name):
    with open(os.path.join(LOGO_DIR, LOGOS[name] + ".svg"), encoding="utf-8") as f:
        return re.search(r"<svg[^>]*>(.*)</svg>", f.read(), re.S).group(1).strip()

def stack():
    cols = 8
    rows = math.ceil(len(STACK) / cols)
    cmd = f"ls ~/stack | wc -l  {len(STACK)}"
    body = title("stack", cmd) + cursor(30 + 34 + len("stack") * 11 + len(cmd) * 7.8 + 3, 27, 14)
    for i, s in enumerate(STACK):
        c, r = i % cols, i // cols
        x, y = 30 + c * 106, 60 + r * 78
        cx = x + 50
        # tiles light up in a sweep across the grid, like the header and footer animations
        delay = c * 0.25 + r * 0.4
        body += (f'<rect x="{x}" y="{y}" width="100" height="70" rx="8" fill="#0f1a2e">'
                 f'<animate attributeName="fill" values="#0f1a2e;#0c1a3a;#0f1a2e" dur="4s" '
                 f'begin="{delay:.2f}s" repeatCount="indefinite"/></rect>')
        # dark badge with a thin red ring: the logo carries the colour, red stays an accent
        # logos that are mostly dark (AWS, Linux, Bash) get a light badge so they stay visible
        badge = "#e2e8f0" if s in DARK_LOGOS else BG
        body += f'<circle cx="{cx}" cy="{y + 24}" r="17" fill="{badge}" stroke="{RED}" stroke-width="1.2"/>'
        body += f'<svg x="{cx - 13}" y="{y + 11}" width="26" height="26" viewBox="0 0 128 128">{logo_inner(s)}</svg>'
        body += text(cx, y + 58, s, 10, TXT, True, "middle")
    save("stack", 60 + (rows - 1) * 78 + 70 + 22, body)

def stats(d):
    repos = d["repositories"]["nodes"] if d else []
    vals = [("commits*", d and d["contributionsCollection"]["totalCommitContributions"]),
            ("PRs", d and d["pullRequests"]["totalCount"]), ("issues", d and d["issues"]["totalCount"]),
            ("stars", d and sum(r["stargazerCount"] for r in repos)),
            ("repos", d and d["repositories"]["totalCount"])]
    top = max([v or 0 for _, v in vals] + [1])
    body = title("stats", "log scale") + title("languages", x=550) + text(30, 235, "* last 12 months", 10, MUTE, False)
    for i, (label, v) in enumerate(vals):
        x = 30 + i * 92
        n = max(1, round(11 * math.log1p(v or 0) / math.log1p(top)))
        # bars grow up from the baseline one after another when the page loads
        grow = i * 0.15
        body += (f'<g transform="translate(0,185)"><g><animateTransform attributeName="transform" type="scale" '
                 f'values="1 0;1 1" dur="1s" begin="{grow:.2f}s" fill="freeze"/>'
                 + "".join(rect(x, -k * 10, 60, 8, ACCENT if k == n - 1 else RED) for k in range(n))
                 + '</g></g>')
        body += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" '
                 f'begin="{grow + 0.8:.2f}s" fill="freeze"/>'
                 + text(x + 30, 185 - n * 10, "–" if v is None else f"{v:,}", 14, anchor="middle") + '</g>')
        body += text(x + 30, 213, label, 12, MUTE, False, "middle")
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    best = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    cols = [RED, TXT, PINK, "#1e40af", "#4b5a78"]
    cells = [c for (_, s), c in zip(best, cols) for _ in range(round(100 * s / total))]
    cells = (cells + [DIM] * 100)[:100]
    body += "".join(rect(550 + (i % 10) * 17, 58 + (i // 10) * 17, 15, 15, c) for i, c in enumerate(cells))
    for i, ((name, s), c) in enumerate(zip(best, cols)):
        body += rect(732, 61 + i * 30, 10, 10, c) + text(748, 70 + i * 30, name[:11], 11) + text(875, 70 + i * 30, f"{100*s/total:.0f}%", 11, MUTE, False, "end")
    save("stats", 250, body)

def streaks(days):
    best = run = 0
    for c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    # an empty today does not break the streak yet
    tail = days[:-1] if days and not days[-1] else days
    cur = 0
    for c in reversed(tail):
        if not c: break
        cur += 1
    return cur, best

def streak(d):
    cal = d and d["contributionsCollection"]["contributionCalendar"]
    body = title("streak")
    weeks = cal["weeks"] if cal else [{"contributionDays": [{"contributionCount": 0, "weekday": i} for i in range(7)]}] * 53
    days = [x["contributionCount"] for w in weeks for x in w["contributionDays"]]
    peak = max(days + [1])
    for i, w in enumerate(weeks[-53:]):
        for day in w["contributionDays"]:
            c = day["contributionCount"]
            fill = DIM if not c else ["#1e3a8a", "#2563eb", RED, PINK][min(3, int(4 * c / peak))]
            body += rect(30 + i * 13, 62 + day["weekday"] * 13, 11, 11, fill)
    cur, best = streaks(days)
    for i, (v, label) in enumerate([(cal["totalContributions"], "in the last year"), (cur, "current streak"), (best, "longest streak")] if cal else [("–", "in the last year"), ("–", "current streak"), ("–", "longest streak")]):
        body += text(740, 60 + i * 40, v, 18, RED if i == 0 else TXT) + text(740, 75 + i * 40, label, 11, MUTE, False)
    save("streak", 175, body)

def projects():
    for i, (name, lang, desc) in enumerate(PROJECTS, 1):
        body = rect(22, 24, 12, 12, RED) + text(44, 36, name, 15, RED)
        body += "".join(text(22, 70 + k * 20, l, 13, MUTE, False) for k, l in enumerate(desc))
        body += rect(22, 124, 10, 10, RED, 5) + text(40, 134, lang, 12)
        save(f"project{i}", 155, body, 440)

def footer():
    cmd = "git push origin main"
    body = text(30, 40, "$", 16, RED) + text(50, 40, cmd, 16) + cursor(50 + len(cmd) * 9.6 + 4, 26, 17)
    body += text(30, 66, "Writing objects: 100%, done.", 12, MUTE, False)
    for i in range(48):
        body += (f'<rect x="{30+i*14}" y="82" width="11" height="11" rx="2" fill="{RED}">'
                 f'<animate attributeName="opacity" values=".15;1;.15" dur="2.4s" begin="{i*0.05:.2f}s" repeatCount="indefinite"/></rect>')
    body += text(870, 92, "Everything up-to-date", 12, ACCENT, False, "end")
    save("footer", 115, body)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = fetch() if os.environ.get("GITHUB_TOKEN") else None
    header(portrait(data["avatarUrl"]) if data else None)
    about(); stack(); stats(data); streak(data); projects(); footer()
