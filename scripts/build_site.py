#!/usr/bin/env python3
"""將 reports/*.md 轉成繁體中文靜態網站 (輸出到 site/)。"""
import html
import re
import shutil
from pathlib import Path

import markdown
from opencc import OpenCC

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
SITE = ROOT / "site"
CC = OpenCC("s2twp")  # 簡體 -> 台灣繁體（含用詞）

CSS = """
:root{--bg:#0f172a;--card:#1e293b;--fg:#e2e8f0;--mut:#94a3b8;--acc:#38bdf8}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font-family:-apple-system,"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;line-height:1.7}
header{padding:2rem 1rem;text-align:center;border-bottom:1px solid #334155}
header h1{margin:0;font-size:1.6rem}header p{color:var(--mut);margin:.4rem 0 0}
main{max-width:900px;margin:0 auto;padding:1.5rem 1rem 4rem}
.card{background:var(--card);border-radius:12px;padding:1.2rem 1.5rem;margin:1rem 0}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
table{border-collapse:collapse;width:100%;margin:1rem 0;display:block;overflow-x:auto}
th,td{border:1px solid #334155;padding:.5rem .7rem;text-align:left}th{background:#0b1220}
blockquote{border-left:4px solid var(--acc);margin:1rem 0;padding:.2rem 1rem;color:var(--mut)}
code{background:#0b1220;padding:.1rem .3rem;border-radius:4px}
footer{text-align:center;color:var(--mut);font-size:.85rem;padding:2rem 1rem}
.tabs a{display:inline-block;margin-right:1rem}
"""

PAGE = """<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}｜台股每日分析</title><link rel="stylesheet" href="{prefix}style.css"></head>
<body><header><h1>📈 台股每日分析</h1><p>由 GitHub Actions 每日自動產生</p></header>
<main>{body}</main>
<footer>本網站內容由 AI 自動產生，僅供參考，不構成任何投資建議。</footer></body></html>"""


def md_to_html(text: str) -> str:
    text = CC.convert(text)
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "daily").mkdir(parents=True)
    (SITE / "style.css").write_text(CSS, encoding="utf-8")
    (SITE / ".nojekyll").write_text("")

    dates = {}
    for f in sorted(REPORTS.glob("*_*.md")):
        m = re.match(r"(report|market_review)_(\d{8})\.md$", f.name)
        if m:
            dates.setdefault(m.group(2), {})[m.group(1)] = f

    for d, files in dates.items():
        pretty = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        sections = []
        if "market_review" in files:
            sections.append(f'<div class="card"><h2>🌏 大盤回顧</h2>{md_to_html(files["market_review"].read_text("utf-8"))}</div>')
        if "report" in files:
            sections.append(f'<div class="card">{md_to_html(files["report"].read_text("utf-8"))}</div>')
        body = f'<p class="tabs"><a href="../index.html">← 返回首頁</a></p><h2>{pretty} 分析報告</h2>' + "".join(sections)
        (SITE / "daily" / f"{d}.html").write_text(
            PAGE.format(title=pretty, prefix="../", body=body), encoding="utf-8")

    ordered = sorted(dates, reverse=True)
    if ordered:
        latest = ordered[0]
        items = "".join(
            f'<li><a href="daily/{d}.html">{d[:4]}-{d[4:6]}-{d[6:]}</a></li>' for d in ordered)
        body = (f'<div class="card"><h2>最新報告</h2><p><a href="daily/{latest}.html">'
                f'{latest[:4]}-{latest[4:6]}-{latest[6:]} 分析報告 →</a></p></div>'
                f'<div class="card"><h2>歷史報告</h2><ul>{items}</ul></div>')
    else:
        body = '<div class="card"><p>尚無報告，請等待首次排程執行。</p></div>'
    (SITE / "index.html").write_text(
        PAGE.format(title="首頁", prefix="", body=body), encoding="utf-8")
    print(f"built {len(ordered)} day(s) -> {SITE}")


if __name__ == "__main__":
    main()
