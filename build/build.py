"""プロフィール用の SVG を assets/ に生成する。標準ライブラリだけで動く。

    python build/build.py            # 全部
    python build/build.py --offline  # GitHub API を使わないもの(hero, stack, full)だけ

グラフの集計には環境変数 GITHUB_TOKEN が必要。
"""
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path

USER = "Laur3121"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
W = 840
FONT = ("-apple-system,BlinkMacSystemFont,'Segoe UI','Hiragino Sans','Noto Sans JP',"
        "'Noto Sans CJK JP','Yu Gothic UI',Meiryo,sans-serif")

# アイコン画像から拾った色: 背景のティール、縁の金、目のオレンジ、服の紺
THEMES = {
    "dark": dict(bg="#0c2029", line="#1f3f4a", ink="#f1ebe0", sub="#9dbcc0", teal="#4cc5c8",
                 gold="#f3c73f", hot="#ff7a2f", board="#17343f", edge="#2f5967"),
    "light": dict(bg="#e6f5f4", line="#bfe0df", ink="#22394f", sub="#4c6b78", teal="#148f96",
                  gold="#b98500", hot="#e8590c", board="#ffffff", edge="#9cc9ca"),
}


def svg(w, h, title, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{title}"><title>{title}</title>'
            f"<style>text{{font-family:{FONT}}}{css}</style>{body}</svg>\n")


def path(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


# ---------------------------------------------------------------- hero
N = 240          # 1 周期の分割数
LOOP = 14        # 1 周期の秒数
START = 4.6      # 表示した瞬間の位置(秒)。ノードが熱くなった場面から始める
LIMIT = 70.0     # 安全閾値
NODES = 4
JST = dt.timezone(dt.timedelta(hours=9))
DEADLINE = dt.date(2027, 1, 16)  # 特研論文


def simulate():
    """4 ノードの簡易熱モデル。隣の排熱で温まり、推定上限が閾値に触れたらファンが回る。"""
    temp = [45.0] * NODES
    fan, on = 0.0, False
    hist = []
    for k in range(N * 8):  # 周期定常になるまで回し、最後の 1 周期を使う
        p = (k % N) / N
        load = [0.0] * NODES
        load[1] = 1.0 if 0.08 < p < 0.62 else 0.12
        load[2] = 0.45 if 0.2 < p < 0.55 else 0.1
        margin = 2.2 + 2.6 * math.exp(-(((p - 0.14) / 0.09) ** 2)) + 1.6 * math.exp(-(((p - 0.64) / 0.07) ** 2))
        hottest = max(temp)
        on = hottest + margin > LIMIT - 0.6 or (on and hottest + margin > LIMIT - 9)
        fan += ((1.0 if on else 0.0) - fan) * 0.14
        new = []
        for i, t in enumerate(temp):
            near = [temp[j] for j in (i - 1, i + 1) if 0 <= j < NODES]
            heat = 1.467 * load[i] + 0.014 * sum(n - t for n in near)
            new.append(t + heat - (0.022 + 0.04 * fan) * (t - 36))
        temp = new
        hist.append((list(temp), margin, fan))
    return hist[-N:]


def keyframes(name, values, prop, step=4):
    rows = [f"{100 * k / N:.2f}%{{{prop(values[k % N])}}}" for k in range(0, N + 1, step)]
    return f"@keyframes {name}{{{''.join(rows)}}}"


def hero(c):
    h = 320
    sim = simulate()
    trace = [s[0][1] for s in sim]
    margin = [s[1] for s in sim]
    fan = [s[2] for s in sim]

    # --- 下段: 流れていく温度グラフ。右端の点が「いま」
    top, bottom, now = 186, 292, 560
    lo, hi = 38, 76
    y = lambda t: bottom - (t - lo) / (hi - lo) * (bottom - top)
    period = 560
    xs = lambda k: now + (k - N) * period / N   # k=N が周期の先頭で now に来る
    ks = range(0, 2 * N + 1, 2)
    est = [(xs(k), y(trace[k % N])) for k in ks]
    up = [(xs(k), y(trace[k % N] + margin[k % N])) for k in ks]
    dn = [(xs(k), y(trace[k % N] - margin[k % N])) for k in ks]
    rnd = random.Random(3121)
    noise = {k: rnd.gauss(0, 0.62) for k in range(0, N, 5)}
    dots = "".join(f'<circle cx="{xs(k):.1f}" cy="{y(trace[k % N] + noise[k % N] * margin[k % N] * .8):.1f}" r="1.7"/>'
                   for k in range(0, 2 * N, 5))

    css = [f".l{{animation-duration:{LOOP}s;animation-timing-function:linear;animation-iteration-count:infinite;animation-delay:-{START}s}}"]
    css.append(f"@keyframes flow{{to{{transform:translateX(-{period}px)}}}}.flow{{animation-name:flow}}")
    css.append(keyframes("now", trace, lambda t: f"transform:translateY({y(t):.1f}px)") + ".now{animation-name:now}")

    # --- 右上: 4 枚重ねのクラスタとファン
    boards = []
    bx, by, bw, gap = 560, 48, 150, 40
    for i in range(NODES):
        yy = by + i * gap
        heat = [min(1, max(0, (s[0][i] - 42) / 25)) for s in sim]
        css.append(keyframes(f"h{i}", heat, lambda v: f"opacity:{v:.2f}", 6) + f".h{i}{{animation-name:h{i}}}")
        boards.append(
            f'<ellipse class="l h{i}" cx="{bx + 58}" cy="{yy + 8}" rx="84" ry="25" fill="url(#glow)" opacity="{heat[0]:.2f}"/>'
            f'<rect x="{bx}" y="{yy + 12}" width="{bw}" height="7" rx="2" fill="{c["board"]}" stroke="{c["edge"]}"/>'
            f'<rect x="{bx + 106}" y="{yy + 1}" width="17" height="11" rx="1.5" fill="{c["edge"]}"/>'
            f'<rect x="{bx + 127}" y="{yy + 1}" width="17" height="11" rx="1.5" fill="{c["edge"]}"/>'
            f'<rect x="{bx + 12}" y="{yy + 8}" width="16" height="4" fill="{c["edge"]}"/>'
            f'<rect x="{bx + 42}" y="{yy + 5}" width="32" height="7" rx="1.5" fill="{c["teal"]}"/>'
            f'<rect class="l h{i}" x="{bx + 42}" y="{yy + 5}" width="32" height="7" rx="1.5" fill="{c["hot"]}" opacity="{heat[0]:.2f}"/>')
    posts = "".join(f'<path d="M{x} {by + 4}V{by + 3 * gap + 28}" stroke="{c["gold"]}" stroke-width="2.5" stroke-linecap="round"/>'
                    for x in (bx + 5, bx + bw - 3))

    total = sum(fan)
    turns = max(1, round(total * 11 / 120)) * 120     # 3 枚羽根なので 120° 単位なら継ぎ目が見えない
    ang, acc = [], 0.0
    for v in fan:
        ang.append(acc)
        acc += v / total * turns
    rows = "".join(f"{100 * k / N:.2f}%{{transform:rotate({(ang[k] if k < N else turns):.1f}deg)}}" for k in range(0, N + 1, 3))
    css.append(f"@keyframes fan{{{rows}}}.fan{{animation-name:fan}}")
    css.append(keyframes("air", fan, lambda v: f"opacity:{v:.2f}", 4) + ".air{animation-name:air}")
    fx, fy, r = 776, 118, 38
    blade = "M0 -7C-4 -16 -2 -28 10 -31C19 -27 17 -13 6 -4Z"
    fan_svg = (f'<circle cx="{fx}" cy="{fy}" r="{r}" fill="{c["board"]}" stroke="{c["edge"]}" stroke-width="2"/>'
               f'<circle class="l air" cx="{fx}" cy="{fy}" r="{r}" fill="none" stroke="{c["teal"]}" stroke-width="2.5" opacity="0"/>'
               f'<g transform="translate({fx} {fy})"><g class="l fan">'
               + "".join(f'<path d="{blade}" transform="rotate({a})" fill="{c["teal"]}"/>' for a in (0, 120, 240))
               + f'</g><circle r="7" fill="{c["gold"]}"/></g>')

    css.append("@media(prefers-reduced-motion:reduce){.l{animation-play-state:paused}}")
    ylim = y(LIMIT)
    body = f"""
<defs>
<radialGradient id="glow"><stop offset="0" stop-color="{c['hot']}" stop-opacity=".55"/><stop offset="1" stop-color="{c['hot']}" stop-opacity="0"/></radialGradient>
<linearGradient id="temp" gradientUnits="userSpaceOnUse" x1="0" y1="{y(68):.1f}" x2="0" y2="{y(46):.1f}"><stop offset="0" stop-color="{c['hot']}"/><stop offset=".5" stop-color="{c['gold']}"/><stop offset="1" stop-color="{c['teal']}"/></linearGradient>
<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="40" x2="150" y1="0" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="40" y="160" width="{now - 40}" height="150"><rect x="40" y="160" width="{now - 40}" height="150" fill="url(#fade)"/></mask>
<clipPath id="card"><rect width="{W}" height="{h}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#card)"><rect width="{W}" height="{h}" fill="{c['bg']}"/>
<text x="40" y="84" font-size="50" font-weight="700" letter-spacing="-1" fill="{c['ink']}">Laur3121</text>
<text x="41" y="122" font-size="20" fill="{c['ink']}">小さなコンピュータを、静かに冷やす。</text>
<text x="41" y="150" font-size="15" fill="{c['sub']}">熱を推定して、必要なときだけファンを回す研究をしています</text>
{''.join(boards)}{posts}{fan_svg}
<path d="M40 {ylim:.1f}H{now}" stroke="{c['hot']}" stroke-width="1.3" stroke-dasharray="5 5"/>
<g mask="url(#m)"><g class="l flow"><path d="{path(up + dn[::-1])}Z" fill="{c['teal']}" opacity=".2"/><g fill="{c['sub']}">{dots}</g><path d="{path(est)}" fill="none" stroke="url(#temp)" stroke-width="3" stroke-linejoin="round"/></g></g>
<g class="l now" style="transform:translateY({y(trace[0]):.1f}px)"><circle cx="{now}" r="10" fill="{c['gold']}" opacity=".25"/><circle cx="{now}" r="5" fill="{c['gold']}"/></g>
<g font-size="13" fill="{c['sub']}"><path d="M{now + 22} 244h22" stroke="{c['hot']}" stroke-width="1.5" stroke-dasharray="5 3.5"/><text x="{now + 52}" y="248.5">安全閾値</text>
<rect x="{now + 130}" y="238" width="20" height="12" fill="{c['teal']}" opacity=".3"/><text x="{now + 158}" y="248.5">推定の不確かさ</text>
<circle cx="{now + 33}" cy="270" r="2.2"/><text x="{now + 52}" y="274.5">測定値</text>
<path d="M{now + 130} 270h20" stroke="{c['gold']}" stroke-width="3"/><text x="{now + 158}" y="274.5">推定値</text></g>
</g>"""
    return svg(W, h, "Laur3121 — 小さなコンピュータを、静かに冷やす。", body, "".join(css))


# ---------------------------------------------------------------- stack
STACK = [
    ("デバイス", ["raspberrypi", "espressif"]),
    ("インフラ", ["docker", "kubernetes", "ansible", "nginx", "googlecloud"]),
    ("監視", ["hyperdx", "clickhouse", "grafana", "apachesuperset", "netdata"]),
    ("アプリ", ["python", "fastapi", "mysql", "firebase"]),
]


def stack(c):
    icons = json.loads((ROOT / "build/icons.json").read_text())
    row = 46
    out = []
    for r, (label, items) in enumerate(STACK):
        cy = 24 + r * row
        out.append(f'<text x="2" y="{cy + 5}" font-size="15" fill="{c["sub"]}">{label}</text>')
        for i, key in enumerate(items):
            x = 104 + i * 147
            out.append(f'<path transform="translate({x} {cy - 12}) scale({24 / icons[key].get("box", 24):.4f})" d="{icons[key]["d"]}" '
                       f'fill-rule="evenodd" fill="{c["teal"]}"/>'
                       f'<text x="{x + 33}" y="{cy + 5}" font-size="15" fill="{c["ink"]}">{icons[key]["name"]}</text>')
        if r:
            out.append(f'<path d="M0 {cy - row / 2}H{W}" stroke="{c["line"]}"/>')
    names = "、".join(icons[k]["name"] for _, ks in STACK for k in ks)
    return svg(W, row * len(STACK) + 2, f"使っている技術: {names}", "".join(out))


# ---------------------------------------------------------------- activity
def api(url, payload=None):
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None)
    req.add_header("User-Agent", "profile-readme-build")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def fetch():
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions "
         "weeks{contributionDays{date contributionCount}}}}}}")
    res = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})
    if res.get("errors"):
        raise SystemExit(f"GraphQL error: {res['errors']}")
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
             for w in cal["weeks"]]
    langs = {}
    for repo in api(f"https://api.github.com/users/{USER}/repos?per_page=100"):
        if not repo["fork"] and not repo["private"]:
            for name, size in api(repo["languages_url"]).items():
                langs[name] = langs.get(name, 0) + size
    pushes = []
    for page in (1, 2, 3):
        events = api(f"https://api.github.com/users/{USER}/events/public?per_page=100&page={page}")
        pushes += [dt.datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")).astimezone(JST).hour
                   for e in events if e["type"] == "PushEvent"]
        if len(events) < 100:
            break
    return cal["totalContributions"], weeks, langs, pushes


def activity(c, data):
    total, weeks, langs, _ = data
    h = 236
    x0, x1, base, top = 28, 520, 190, 84
    peak = max(1, max(n for _, n in weeks))
    step = (x1 - x0) / len(weeks)
    bars, months, last = [], [], -99
    for i, (date, n) in enumerate(weeks):
        x = x0 + i * step
        bh = max(2, n / peak * (base - top))
        bars.append(f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{step - 2:.1f}" height="{bh:.1f}" rx="1.5" '
                    f'fill="{"url(#heat)" if n else c["line"]}"/>')
        if i and date[5:7] != weeks[i - 1][0][5:7] and int(date[5:7]) % 2 == 0 and i - last > 5 and i < len(weeks) - 1:
            months.append(f'<text x="{x:.1f}" y="{base + 22}" font-size="13" fill="{c["sub"]}">{int(date[5:7])}月</text>')
            last = i
    ranked = sorted(langs.items(), key=lambda kv: -kv[1])
    size = sum(langs.values()) or 1
    rows = ranked[:4] + ([("その他", sum(v for _, v in ranked[4:]))] if len(ranked) > 4 else [])
    lx, lw = 572, 240
    lang = []
    for i, (name, v) in enumerate(rows):
        yy = 78 + i * 29
        pct = 100 * v / size
        lang.append(f'<text x="{lx}" y="{yy}" font-size="14" fill="{c["ink"]}">{name}</text>'
                    f'<text x="{lx + lw}" y="{yy}" font-size="14" text-anchor="end" fill="{c["sub"]}">{pct:.0f}%</text>'
                    f'<rect x="{lx}" y="{yy + 7}" width="{lw}" height="4" rx="2" fill="{c["line"]}"/>'
                    f'<rect x="{lx}" y="{yy + 7}" width="{max(4, lw * v / size):.1f}" height="4" rx="2" fill="{c["teal"]}"/>')
    body = f"""<defs><linearGradient id="heat" gradientUnits="userSpaceOnUse" x1="0" y1="{base}" x2="0" y2="{top}"><stop offset="0" stop-color="{c['teal']}"/><stop offset=".5" stop-color="{c['gold']}"/><stop offset="1" stop-color="{c['hot']}"/></linearGradient></defs>
<rect width="{W}" height="{h}" rx="14" fill="{c['bg']}"/>
<text x="{x0}" y="50" fill="{c['ink']}"><tspan font-size="30" font-weight="700">{total:,}</tspan><tspan font-size="15" fill="{c['sub']}" dx="8">contributions / 直近1年（週ごと）</tspan></text>
{''.join(bars)}{''.join(months)}
<text x="{lx}" y="46" font-size="15" fill="{c['sub']}">公開リポジトリの言語（コード量）</text>{''.join(lang)}"""
    return svg(W, h, f"直近1年の contributions は {total:,} 件。言語は " + "、".join(n for n, _ in rows), body)


# ---------------------------------------------------------------- 監視室(ほぼ意味はない)
LOGS = [
    ("INFO", "fan", "今日も静かです"),
    ("INFO", "node-1", "42℃ 快適"),
    ("WARN", "node-2", "66℃ ちょっと本気出してる"),
    ("WARN", "node-3", "隣が熱い"),
    ("INFO", "node-2", "わざとじゃない"),
    ("INFO", "kalman", "たぶん 67.4℃。たぶん"),
    ("ERROR", "fan", "呼ばれたので回ります"),
    ("INFO", "node-4", "何の話？"),
    ("INFO", "fan", "止まります。また静かです"),
    ("DEBUG", "laur", "このログに意味はない"),
]
MOODS = ["快適", "暑い", "隣のせい", "反省中"]


def monitor(c, data):
    pushes = data[3]
    h, gap, css = 366, 12, []
    css.append("@media(prefers-reduced-motion:reduce){.l{animation-play-state:paused!important}}")

    def panel(x, y, w, ph, title):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{ph}" rx="8" fill="{c["bg"]}"/>'
                f'<text x="{x + 16}" y="{y + 27}" font-size="14" fill="{c["sub"]}">{title}</text>')

    def big(x, y, text, color, unit="", size=34):
        return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" fill="{color}">{text}'
                f'<tspan font-size="17" dx="3">{unit}</tspan></text>')

    out = []
    pw, ph = (W - 3 * gap) / 4, 118
    px = [i * (pw + gap) for i in range(4)]

    left = (DEADLINE - dt.datetime.now(JST).date()).days
    out.append(panel(px[0], 0, pw, ph, "論文〆切まで"))
    if left > 0:
        out.append(big(px[0] + 16, 74, left, c["hot"] if left <= 14 else c["gold"], "日"))
        note = "まだ慌てる時間じゃない" if left > 30 else "そろそろ慌てる時間" if left > 14 else "慌てている"
    else:
        out.append(big(px[0] + 16, 74, "終了", c["teal"]))
        note = "出したはず"
    out.append(f'<text x="{px[0] + 16}" y="100" font-size="13" fill="{c["sub"]}">{note}</text>')

    night = sum(1 for p in pushes if p < 5)
    out.append(panel(px[1], 0, pw, ph, "深夜 push 率"))
    out.append(big(px[1] + 16, 74, round(100 * night / len(pushes)) if pushes else "--", c["teal"], "%"))
    verdict = "0〜5時。" + ("寝てくれ" if pushes and night / len(pushes) > .15 else "意外と寝ている")
    out.append(f'<text x="{px[1] + 16}" y="100" font-size="13" fill="{c["sub"]}">{verdict}</text>')

    out.append(panel(px[2], 0, pw, ph, "node-2 の機嫌"))
    n = len(MOODS)
    css.append(f"@keyframes mood{{0%,{100 / n - 1:.1f}%{{opacity:1}}{100 / n:.1f}%,99%{{opacity:0}}100%{{opacity:1}}}}"
               f".mood{{animation:mood {n * 3}s linear infinite}}")
    for i, m in enumerate(MOODS):
        color = (c["teal"], c["hot"], c["hot"], c["gold"])[i]
        out.append(f'<g class="l mood" style="animation-delay:{(i - n) * 3}s" opacity="{int(i == 0)}">{big(px[2] + 16, 73, m, color, size=30)}</g>')
    out.append(f'<text x="{px[2] + 16}" y="100" font-size="13" fill="{c["sub"]}">サンプリング周期: 気分</text>')

    out.append(panel(px[3], 0, pw, ph, "このパネルの意味"))
    out.append(f'<text x="{px[3] + pw / 2}" y="76" font-size="23" text-anchor="middle" fill="{c["sub"]}">No data</text>')

    # 時間帯ごとの push
    y0, ph2, w1 = ph + gap, h - ph - gap, 348
    out.append(panel(0, y0, w1, ph2, f"push した時刻（直近 {len(pushes)} 回）"))
    count = [pushes.count(i) for i in range(24)]
    peak, base, step = max(max(count), 1), y0 + ph2 - 40, (w1 - 32) / 24
    for i, v in enumerate(count):
        bh = max(2, v / peak * 138)
        out.append(f'<rect x="{16 + i * step:.1f}" y="{base - bh:.1f}" width="{step - 3:.1f}" height="{bh:.1f}" rx="2" '
                   f'fill="{c["line"] if not v else c["hot"] if v == peak else c["gold"] if i < 5 else c["teal"]}"/>')
    for i in (0, 6, 12, 18):
        out.append(f'<text x="{16 + i * step:.1f}" y="{base + 22}" font-size="13" fill="{c["sub"]}">{i}時</text>')

    # ログ
    lx, lw, lh = w1 + gap, W - w1 - gap, 27
    out.append(panel(lx, y0, lw, ph2, "ログ"))
    out.append(f'<circle class="l live" cx="{W - 62}" cy="{y0 + 22}" r="4" fill="{c["hot"]}"/>'
               f'<text x="{W - 52}" y="{y0 + 27}" font-size="13" fill="{c["sub"]}">LIVE</text>')
    css.append("@keyframes live{50%{opacity:.25}}.live{animation:live 2s ease-in-out infinite}")
    k = len(LOGS)
    rows = "".join(f"{100 * i / k:.2f}%,{100 * (i + .82) / k:.2f}%{{transform:translateY({-i * lh}px)}}" for i in range(k))
    css.append(f"@keyframes log{{{rows}100%{{transform:translateY({-k * lh}px)}}}}.log{{animation:log {k * 1.8:.0f}s ease-in-out infinite}}")
    tone = {"INFO": c["teal"], "WARN": c["gold"], "ERROR": c["hot"], "DEBUG": c["sub"]}
    lines = []
    for i in range(2 * k):
        level, who, msg = LOGS[i % k]
        yy = y0 + 60 + i * lh
        lines.append(f'<rect x="{lx + 16}" y="{yy - 12}" width="3" height="15" rx="1.5" fill="{tone[level]}"/>'
                     f'<text class="m" x="{lx + 28}" y="{yy}" font-size="13" fill="{tone[level]}">{level}</text>'
                     f'<text class="m" x="{lx + 84}" y="{yy}" font-size="13" fill="{c["sub"]}">{who}</text>'
                     f'<text x="{lx + 150}" y="{yy}" font-size="15" fill="{c["ink"]}">{msg}</text>')
    css.append(".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}")
    out.append(f'<clipPath id="logs"><rect x="{lx}" y="{y0 + 42}" width="{lw}" height="{7 * lh}"/></clipPath>'
               f'<g clip-path="url(#logs)"><g class="l log">{"".join(lines)}</g></g>')
    css.append(css.pop(0))
    return svg(W, h, "Laur3121 監視室。ほぼ意味のないダッシュボード", "".join(out), "".join(css))


# ---------------------------------------------------------------- 押すな
def full_power(c):
    h, fx, fy, r = 250, 150, 125, 92
    css = [".spin{animation:spin .5s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}",
           ".wind{animation:wind 1.1s linear infinite}@keyframes wind{0%{transform:translateX(-160px);opacity:0}25%{opacity:.8}100%{transform:translateX(420px);opacity:0}}",
           "@keyframes blow{0%,18%{transform:none;opacity:1}24%{transform:translate(4px,-3px) rotate(8deg)}"
           "30%{transform:none}50%,88%{transform:translate(620px,var(--dy)) rotate(var(--r));opacity:0}89%{transform:none;opacity:0}100%{transform:none;opacity:1}}"
           ".ch{animation:blow 7s ease-in infinite;transform-box:fill-box;transform-origin:center}",
           "@keyframes after{0%,56%{opacity:0}60%,86%{opacity:1}89%,100%{opacity:0}}.after{animation:after 7s linear infinite}",
           "@media(prefers-reduced-motion:reduce){.spin,.wind,.ch,.after{animation:none}}"]
    rnd = random.Random(7)
    blade = "M0 -16C-10 -38 -6 -68 24 -76C46 -66 42 -32 14 -10Z"
    text, size = "静かに冷やす。", 50
    chars = "".join(
        f'<text class="ch" x="{330 + i * 54}" y="142" font-size="{size}" font-weight="700" fill="{c["ink"]}" '
        f'style="--dy:{rnd.randint(-110, 110)}px;--r:{rnd.randint(-540, 540)}deg;animation-delay:{(len(text) - 1 - i) * .09:.2f}s">{ch}</text>'
        for i, ch in enumerate(text))
    wind = "".join(
        f'<path class="wind" style="animation-delay:-{rnd.random() * 1.1:.2f}s" d="M{260 + rnd.randint(0, 130)} {28 + i * 22}h{rnd.randint(60, 150)}" '
        f'stroke="{c["teal"]}" stroke-width="2.5" stroke-linecap="round" opacity="0"/>' for i in range(10))
    body = (f'<clipPath id="card"><rect width="{W}" height="{h}" rx="14"/></clipPath><g clip-path="url(#card)">'
            f'<rect width="{W}" height="{h}" fill="{c["bg"]}"/>{wind}{chars}'
            f'<text class="after" x="330" y="138" font-size="30" font-weight="700" fill="{c["hot"]}" opacity="0">だから押すなって言ったのに</text>'
            f'<circle cx="{fx}" cy="{fy}" r="{r}" fill="{c["board"]}" stroke="{c["teal"]}" stroke-width="4"/>'
            f'<g transform="translate({fx} {fy})"><g class="spin">'
            + "".join(f'<path d="{blade}" transform="rotate({a})" fill="{c["teal"]}"/>' for a in (0, 120, 240))
            + f'</g><circle r="16" fill="{c["gold"]}"/></g></g>')
    return svg(W, h, "ファンが全開になり「静かに冷やす。」の文字が吹き飛ぶ", body, "".join(css))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    data = None if "--offline" in sys.argv else fetch()
    for theme, colors in THEMES.items():
        (OUT / f"hero-{theme}.svg").write_text(hero(colors), encoding="utf-8")
        (OUT / f"stack-{theme}.svg").write_text(stack(colors), encoding="utf-8")
        (OUT / f"full-{theme}.svg").write_text(full_power(colors), encoding="utf-8")
        if data:
            (OUT / f"monitor-{theme}.svg").write_text(monitor(colors, data), encoding="utf-8")
            (OUT / f"activity-{theme}.svg").write_text(activity(colors, data), encoding="utf-8")
