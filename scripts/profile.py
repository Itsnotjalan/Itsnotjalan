#!/usr/bin/env python3
"""itsnotjalan, GitHub profile builder.

    python3 scripts/profile.py                build assets/*.svg and dist/activity*.svg (needs GITHUB_TOKEN)
    python3 scripts/profile.py --data f.json  same, with the activity read from a local JSON

Standard library only. Every panel exists twice: wide (840) for computers and
narrow (400, "-m") for phones. To change a text, edit the functions below and
push: the workflow rebuilds everything.
"""
import base64
import datetime
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

BG, INK, SOFT, MUTED, ACCENT = '#0E0C0A', '#EDE5D8', '#BDB1A0', '#958A7A', '#E3BC8C'
LINE = 'stroke="#EDE5D8" stroke-opacity=".12"'
LEVELS = ('#1C1916', '#4A3A29', '#7A5F41', '#AE8A62', '#E3BC8C')
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media')

ICONS = {
 "computer": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"12.5\" rx=\"2\"/><path d=\"M12 16.5V20M8 20h8\"/>",
 "ai": "<path d=\"M11 3.5C11.6 7.6 13.7 9.7 17.8 10.3 13.7 10.9 11.6 13 11 17.1 10.4 13 8.3 10.9 4.2 10.3 8.3 9.7 10.4 7.6 11 3.5Z\"/><path d=\"M18 14.6c.25 1.45.95 2.15 2.4 2.4-1.45.25-2.15.95-2.4 2.4-.25-1.45-.95-2.15-2.4-2.4 1.45-.25 2.15-.95 2.4-2.4Z\"/>",
 "guitar": "<g transform=\"translate(12 12) scale(0.9) rotate(40) translate(-12 -13.2)\"><path d=\"M12 11.4C9.37 11.4 7.75 12.19 7.75 14.57C7.75 16.17 9.00 16.17 9.00 17.47C9.00 18.90 6.40 18.90 6.40 20.64C6.40 22.83 8.91 24.6 12 24.6C15.09 24.6 17.60 22.83 17.60 20.64C17.60 18.90 15.00 18.90 15.00 17.47C15.00 16.17 16.25 16.17 16.25 14.57C16.25 12.19 14.63 11.4 12 11.4Z\"/><path d=\"M12 11.4V5.4\"/><path d=\"M10.85 5.4h2.3l.38-3.5a.62.62 0 0 0-.62-.7h-1.82a.62.62 0 0 0-.62.7z\"/><circle cx=\"12\" cy=\"16.37\" r=\"1.3\"/><path d=\"M10.4 22.54h3.2\"/></g>",
 "os": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M3 8.2h18M7 12l2.5 2.4L7 16.8M12.5 16.8h4.5\"/>",
 "code": "<path d=\"M8 7l-5 5 5 5M16 7l5 5-5 5M13.8 4.6l-3.6 14.8\"/>",
 "web": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18\"/>",
 "db": "<ellipse cx=\"12\" cy=\"6\" rx=\"8\" ry=\"3\"/><path d=\"M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3\"/>",
 "cpu": "<rect x=\"6\" y=\"6\" width=\"12\" height=\"12\" rx=\"1.6\"/><rect x=\"9.5\" y=\"9.5\" width=\"5\" height=\"5\" rx=\".6\"/><path d=\"M9.5 3v3M14.5 3v3M9.5 18v3M14.5 18v3M3 9.5h3M3 14.5h3M18 9.5h3M18 14.5h3\"/>",
 "bracket": "<path d=\"M3 5h4v4H3M7 7h3.5M3 15h4v4H3M7 17h3.5M10.5 7v10M10.5 12h4\"/><circle cx=\"17.5\" cy=\"12\" r=\"2.6\"/>",
 "sigma": "<path d=\"M17.5 6.2V5H6.5l5.6 7-5.6 7h11v-1.2\"/>",
 "cpp": "<path d=\"M8.5 4.5c-1.7 0-2.5.8-2.5 2.5v2.3c0 1.4-.7 2.2-2 2.7 1.3.5 2 1.3 2 2.7V17c0 1.7.8 2.5 2.5 2.5M15.5 4.5c1.7 0 2.5.8 2.5 2.5v2.3c0 1.4.7 2.2 2 2.7-1.3.5-2 1.3-2 2.7V17c0 1.7-.8 2.5-2.5 2.5M12 9.8v4.4M9.8 12h4.4\"/>",
 "html": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M3 8.2h18M10 11.5l-2.5 2.3 2.5 2.3M14 11.5l2.5 2.3-2.5 2.3\"/>",
 "css": "<path d=\"M12 3a9 9 0 1 0 0 18c1.1 0 1.8-.8 1.8-1.8 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-1 .8-1.8 1.8-1.8H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8Z\"/><circle cx=\"7.6\" cy=\"11.6\" r=\".9\"/><circle cx=\"9.4\" cy=\"7.6\" r=\".9\"/><circle cx=\"14\" cy=\"7\" r=\".9\"/><circle cx=\"17\" cy=\"10.2\" r=\".9\"/>",
 "mysql": "<ellipse cx=\"12\" cy=\"6\" rx=\"8\" ry=\"3\"/><path d=\"M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3\"/>",
 "linux": "<rect x=\"3.5\" y=\"4\" width=\"17\" height=\"7\" rx=\"2\"/><rect x=\"3.5\" y=\"13\" width=\"17\" height=\"7\" rx=\"2\"/><path d=\"M7.5 7.5h.01M7.5 16.5h.01M11 7.5h5.5M11 16.5h5.5\"/>",
 "bash": "<path d=\"M14.6 7.6c-.5-1.2-1.6-1.9-3-1.9-1.8 0-3.1 1-3.1 2.5 0 3.4 6.4 1.9 6.4 5.3 0 1.6-1.4 2.7-3.3 2.7-1.5 0-2.8-.8-3.3-2.1M11.6 3.6v16.6M16.5 20h4\"/>",
 "git": "<circle cx=\"6.5\" cy=\"5.5\" r=\"2\"/><circle cx=\"6.5\" cy=\"18.5\" r=\"2\"/><circle cx=\"17.5\" cy=\"8\" r=\"2\"/><path d=\"M6.5 7.5v9M17.5 10v.8c0 2.6-1.7 3.9-4.6 4.3l-1.8.3c-2.2.3-3.6 1.1-4.3 2.1\"/>",
 "vscode": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M8 4v16M11 9h6M11 12.5h7M11 16h4\"/>",
 "pulse": "<path d=\"M3 12h3.5l2.5-6 4 12 2.5-6H21\"/>",
 "flame": "<g transform=\"translate(12 12) scale(1.22) translate(-12 -10.1)\"><path d=\"M12 3c.8 3.2 4.8 4.8 4.8 9.4a4.8 4.8 0 0 1-9.6 0c0-2.4 1.3-3.9 2.4-4.9.3 1.8 1.1 2.8 2.3 3.2C12 7.9 11.1 5.6 12 3Z\" stroke-width=\"1.23\"/></g>",
 "peak": "<path d=\"M3 19l5.5-8 3.5 4.5L15.5 9 21 19Z\"/><path d=\"M15.5 9V4.5l3 1.4-3 1.4\"/>",
 "folder": "<path d=\"M3 7a2 2 0 0 1 2-2h4l2 2.2h8a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z\"/>",
 "mail": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"2\"/><path d=\"M3.5 6.5l8.5 6.5 8.5-6.5\"/>",
 "chat": "<path d=\"M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-4.5 3.5V17H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z\"/><path d=\"M8 10.5h.01M12 10.5h.01M16 10.5h.01\"/>",
}


def b64(name):
    with open(os.path.join(MEDIA, name), 'rb') as f:
        return base64.b64encode(f.read()).decode()


def t(x, y, s, size, fill=INK, font='s', end=False, track=0):
    return (f'<text class="{font}" x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}"'
            + (' text-anchor="end"' if end else '') + (f' letter-spacing="{track}"' if track else '') + f'>{escape(s)}</text>')


def icon(name, x, y, size=20, color=SOFT):
    return (f'<g transform="translate({x:g} {y:g}) scale({size / 24:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def rule(x0, x1, y):
    return f'<path d="M{x0:g} {y - .5:g}H{x1:g}" {LINE}/>'


def svg(w, h, title, body, defs='', css='', top=False, bottom=False, view=None):
    r = 16
    p = (f'M0 {r}Q0 0 {r} 0H{w - r}Q{w} 0 {w} {r}' if top else f'M0 0H{w}')
    p += (f'V{h - r}Q{w} {h} {w - r} {h}H{r}Q0 {h} 0 {h - r}Z' if bottom else f'V{h}H0Z')
    vx, vw = view or (0, w)
    fonts = ''.join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(f)})}}" for n, f in (('S', 'serif.woff2'), ('M', 'mono.woff2')))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{h}" viewBox="{vx} 0 {vw} {h}" role="img">'
            f'<title>{escape(title)}</title><style>{fonts}.s{{font-family:S,Georgia,serif;font-feature-settings:"lnum","tnum"}}'
            f'.m{{font-family:M,Consolas,Menlo,monospace}}{css}</style><defs>{defs}<clipPath id="win"><path d="{p}"/></clipPath></defs>'
            f'<g clip-path="url(#win)"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</g></svg>\n')


def save(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'{path:26s} {len(text) / 1024:6.1f} KB')


# Layout: W width, P page margin, m True on phones
def sizes(m):
    return (400, 24) if m else (840, 48)


def hero(m):
    W, P = sizes(m)
    H = 440 if m else 520
    shot, iw, ih = ('tall', 402, 450) if m else ('wide', 928, 520)
    ox = (W - iw) / 2
    cw, ch, cx = (352, 144, 24) if m else (432, 168, 48)
    cy = H - ch - (24 if m else 40)
    img = lambda n: (f'<image class="drift" x="{ox:g}" width="{iw}" height="{ih}" preserveAspectRatio="none" '
                     f'href="data:image/jpeg;base64,{b64(n)}"/>')
    defs = (f'<clipPath id="card"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14"/></clipPath>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
            '<linearGradient id="fill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFAF0" stop-opacity=".12"/><stop offset="1" stop-color="#FFFAF0" stop-opacity=".03"/></linearGradient>'
            '<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF8EB" stop-opacity=".4"/><stop offset="1" stop-color="#FFF8EB" stop-opacity=".08"/></linearGradient>')
    css = (f'.drift{{transform-origin:{W / 2:g}px {H * .35:g}px;animation:d 40s ease-in-out infinite alternate}}@keyframes d{{to{{transform:scale(1.06)}}}}'
           '.cur{animation:k 1.1s steps(1) infinite}@keyframes k{50%{opacity:0}}@media(prefers-reduced-motion:reduce){.drift,.cur{animation:none}}')
    pad = 24 if m else 32
    x = cx + pad
    name, sub, log = (38, 16, 13) if m else (52, 18, 14)
    y1, y2, y3 = (cy + 56, cy + 84, cy + 116) if m else (cy + 68, cy + 100, cy + 136)
    line = 'connected from aix-en-provence'
    body = (img(f'photo-{shot}.jpg') + f'<rect width="{W}" height="{H}" fill="url(#fade)"/>'
            f'<g clip-path="url(#card)">{img(f"frost-{shot}.jpg")}<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="{BG}" fill-opacity=".38"/>'
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="url(#fill)"/></g>'
            f'<rect x="{cx + .5}" y="{cy + .5}" width="{cw - 1}" height="{ch - 1}" rx="13.5" fill="none" stroke="url(#edge)"/>'
            + t(x, y1, 'itsnotjalan', name, track=4 if m else 6)
            + t(x, y2, 'Computer science student, IUT Aix-Marseille', sub if not m else 15, SOFT)
            + t(x, y3, '>', log, ACCENT, 'm') + t(x + log * 1.2, y3, line, log, INK, 'm')
            + f'<rect class="cur" x="{x + log * 1.2 + len(line) * log * .6 + 6:.1f}" y="{y3 - log + 1:g}" width="8" height="{log + 2}" fill="{ACCENT}"/>')
    return svg(W, H, 'itsnotjalan, computer science student, IUT Aix-Marseille', body, defs, css, top=True)


def about(m):
    W, P = sizes(m)
    lines = (['First-year BUT Informatique in', 'Aix-en-Provence. Learning how', 'machines think, one command', 'at a time. Off-screen: guitar, and', 'whatever the light does at dusk.'] if m else
             ['First-year BUT Informatique in Aix-en-Provence. Learning how', 'machines think, one command at a time. Off-screen: guitar,', 'and whatever the light does at dusk.'])
    size, lead = (22, 32) if m else (27, 40)
    y = 52 if m else 64
    out = ''.join(t(P, y + i * lead, s, size) for i, s in enumerate(lines))
    y += (len(lines) - 1) * lead + (44 if m else 56)
    items = [('computer', 'Computers'), ('ai', 'AI'), ('guitar', 'Guitar'), ('os', 'Operating systems'), ('code', 'Programming')]
    if m:
        for i, (ic, s) in enumerate(items):
            cx, cy = P + (i % 2) * 144, y + (i // 2) * 36
            out += icon(ic, cx, cy - 16) + t(cx + 30, cy, s, 17, SOFT)
        y += 72
    else:
        # hand-set columns: the labels have very different lengths
        for (ic, s), cx in zip(items, (P, 199, 287, 404, 608)):
            out += icon(ic, cx, y - 16) + t(cx + 30, y, s, 18, SOFT)
    return svg(W, y + (32 if m else 36), 'About: ' + ' '.join(lines) + ' Interests: ' + ', '.join(s for _, s in items), out)


def contact(m, side):
    W, P = sizes(m)
    H, half = (56, W // 2) if m else (64, W // 2)
    base = H / 2 + 6
    out = rule(P, W - P, 1) + rule(P, W - P, H)
    out += f'<path d="M{half} 16V{H - 16}" {LINE}/>'
    for x, ic, s in ((P, 'mail', 'Mail'), (half + (24 if m else 32), 'chat', 'Discord')):
        out += icon(ic, x, base - 16) + t(x + 32, base, s, 18)
    return svg(W, H, 'Write to me by mail' if side == 0 else 'Write to me on Discord', out, view=(side * half, half))


COURSES = [('R1.01', 'Introduction to programming', 'C++'), ('R1.02', 'Web interfaces', 'HTML, CSS'),
           ('R1.03', 'Computer architecture', 'Hardware'), ('R1.04', 'Operating systems', 'Linux, Bash'),
           ('R1.05', 'Databases', 'SQL, MySQL'), ('R1.06', 'Discrete maths', 'Logic, sets'),
           ('SAÉ 1.02', 'Algorithms', 'Tournaments'), ('Always', 'Versions and editor', 'Git, VS Code')]


def courses(m):
    W, P = sizes(m)
    y = 72 if m else 88
    out = t(P, y - 8, 'Learning this year', 26 if m else 30)
    row = 64 if m else 48
    y += 16
    for code, name, tools in COURSES:
        out += rule(P, W - P, y)
        if m:
            out += t(P, y + 28, name, 18) + t(P, y + 49, tools, 13, ACCENT, 'm') + t(W - P, y + 27, code, 13, MUTED, 'm', end=True)
        else:
            out += t(P, y + 30, code, 14, MUTED, 'm') + t(P + 112, y + 31, name, 20) + t(W - P, y + 30, tools, 14, ACCENT, 'm', end=True)
        y += row
    out += rule(P, W - P, y)
    return svg(W, y + 16, 'Learning this year: ' + '; '.join(f'{n} ({x})' for _, n, x in COURSES), out)


def activity(d, m):
    W, P = sizes(m)
    y = 72 if m else 88
    out = t(P, y - 8, 'Activity', 26 if m else 30) + t(W - P, y - 9, 'updated ' + d['updated'][:10], 13, MUTED, 'm', end=True)
    # figures
    figs = [(d['total'], 'contributions in 12 months', 'contributions'), (d['longest'], 'days, longest streak', 'day streak, best'), (d['repos'], 'public repos', 'public repos')]
    y += 56 if m else 64
    for (v, long, short), x in zip(figs, (P, 164, 300) if m else (P, 356, 616)):
        big, n = (36, str(v)) if m else (48, str(v))
        out += t(x, y, n, big, ACCENT if v == d['total'] else INK)
        out += t(x, y + (24 if m else 28), short if m else long, 15 if m else 17, SOFT)
    # calendar, the one rich moment
    n = 14 if m else 26
    weeks, months = d['weeks'][-n:], d['week_months'][-n:]
    step = (W - 2 * P + 4) / n
    cell = step - 4
    y += 88 if m else 104
    seen = sorted(c for wk in d['weeks'] for _, c in wk if c)
    q = [seen[int(len(seen) * f)] for f in (.25, .5, .75)] if seen else [0, 0, 0]
    last, lastx = None, -99
    for i, wk in enumerate(weeks):
        x = P + i * step
        early = i == 0 and months[min(2, n - 1)] != months[0]  # first month too short for its label
        if months[i] != last and not early and x - lastx > 40 and i < n - 1:
            out += t(x, y - 12, months[i].capitalize(), 13, MUTED, 'm')
            lastx = x
        last = months[i]
        for wd, c in wk:
            lv = 0 if not c else 1 + sum(c > k for k in q)
            out += f'<rect x="{x:.1f}" y="{y + wd * step:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="4" fill="{LEVELS[lv]}"/>'
    y += 7 * step + 20
    out += t(P, y, f'Last {"3" if m else "6"} months, one square a day', 13, MUTED, 'm')
    # languages: one stacked bar, accent on the first only
    y += 40
    bw, x = W - 2 * P, P
    tones = (ACCENT, '#AE8A62', '#8A7053', '#695643', '#4D4136', '#3A332C')
    out += f'<clipPath id="bar"><rect x="{P}" y="{y}" width="{bw}" height="8" rx="4"/></clipPath><g clip-path="url(#bar)">'
    for (_, p), c in zip(d['languages'], tones):
        out += f'<rect x="{x:.1f}" y="{y}" width="{max(bw * p / 100 - 2, 1):.1f}" height="8" fill="{c}"/>'
        x += bw * p / 100
    out += '</g>'
    y += 36
    x = P
    for (name, p), c in list(zip(d['languages'], tones))[:3 if m else 5]:
        name = {'Jupyter Notebook': 'Jupyter'}.get(name, name)
        s = f'{name} {p:.0f}%'
        out += f'<circle cx="{x + 4}" cy="{y - 5}" r="4" fill="{c}"/>' + t(x + 16, y, s, 14, SOFT, 'm')
        x += 16 + len(s) * 8.4 + 20
    return svg(W, int(y + 24), f"{d['total']} contributions in the last 12 months, longest streak {d['longest']} days, {d['repos']} public repositories", out)


def footer(m):
    W, P = sizes(m)
    return svg(W, 88, 'connection closed', rule(P, W - P, 24) + t(P, 58, 'connection closed', 14, MUTED, 'm'), bottom=True)


QUERY = """query($login:String!){ user(login:$login){
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){ totalCount
    nodes{ languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } } }
  contributionsCollection{ contributionCalendar{ totalContributions
    weeks{ contributionDays{ date weekday contributionCount } } } } } }"""


def fetch(login, token):
    body = json.dumps({'query': QUERY, 'variables': {'login': login}}).encode()
    req = urllib.request.Request('https://api.github.com/graphql', data=body, headers={
        'Authorization': f'bearer {token}', 'Content-Type': 'application/json', 'User-Agent': 'itsnotjalan-profile'})
    with urllib.request.urlopen(req, timeout=40) as r:
        j = json.load(r)
    if j.get('errors'):
        raise SystemExit(f'GitHub API error: {j["errors"]}')
    u = j['data']['user']
    cal = u['contributionsCollection']['contributionCalendar']
    weeks = [[(d['weekday'], d['contributionCount'], d['date']) for d in wk['contributionDays']] for wk in cal['weeks']]
    sizes = {}
    for node in u['repositories']['nodes']:
        for e in node['languages']['edges']:
            sizes[e['node']['name']] = sizes.get(e['node']['name'], 0) + e['size']
    return summarize(login, cal['totalContributions'], weeks, u['repositories']['totalCount'], sizes)


def summarize(login, total, weeks, repos, sizes):
    days = [(d, c) for wk in weeks for (_, c, d) in wk]
    counts = [c for _, c in days]
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    cur = 0
    while i >= 0 and counts[i] > 0:
        cur, i = cur + 1, i - 1
    best = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        best = max(best, run)
    tot = sum(sizes.values()) or 1
    langs = sorted(((k, v * 100 / tot) for k, v in sizes.items()), key=lambda kv: -kv[1])
    if len(langs) > 6:
        langs = langs[:5] + [('other', sum(p for _, p in langs[5:]))]
    months = [datetime.date.fromisoformat(wk[0][2]).strftime('%b').lower() for wk in weeks]
    return {'login': login, 'total': total, 'current': cur, 'longest': best, 'repos': repos,
            'languages': langs, 'weeks': [[(wd, c) for (wd, c, _) in wk] for wk in weeks], 'week_months': months,
            'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M utc')}



# ============================================================ static panels ====


def main():
    args = sys.argv[1:]
    for m, tag in ((False, ''), (True, '-m')):
        save(f'assets/hero{tag}.svg', hero(m))
        save(f'assets/about{tag}.svg', about(m))
        save(f'assets/mail{tag}.svg', contact(m, 0))
        save(f'assets/discord{tag}.svg', contact(m, 1))
        save(f'assets/courses{tag}.svg', courses(m))
        save(f'assets/footer{tag}.svg', footer(m))
    if '--data' in args:
        r = json.load(open(args[args.index('--data') + 1]))
        data = summarize(r['login'], r['total'], r['weeks'], r['repos'], r['sizes'])
    elif os.environ.get('GITHUB_TOKEN'):
        data = fetch(os.environ.get('PROFILE_LOGIN') or os.environ['GITHUB_REPOSITORY_OWNER'], os.environ['GITHUB_TOKEN'])
    else:
        print('GITHUB_TOKEN not set: activity panel skipped')
        return
    save('dist/activity.svg', activity(data, False))
    save('dist/activity-m.svg', activity(data, True))


if __name__ == '__main__':
    main()
