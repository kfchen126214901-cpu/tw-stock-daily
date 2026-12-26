#!/usr/bin/env python3
"""對上游 daily_stock_analysis 套用小修補：Discord 機器人名稱改為「台股分析機器人」，
並在送出前將內容轉為繁體中文。用法: python patch_upstream.py <upstream_dir>"""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "src/notification_sender/discord_sender.py"
s = p.read_text(encoding="utf-8")
s = s.replace("'username': 'A股分析机器人'", "'username': '台股分析機器人'")
if "_to_traditional" not in s:
    helper = '''
try:
    from opencc import OpenCC as _OpenCC
    _CC = _OpenCC("s2twp")
except Exception:
    _CC = None


def _to_traditional(obj):
    if _CC is None:
        return obj
    if isinstance(obj, str):
        return _CC.convert(obj)
    if isinstance(obj, list):
        return [_to_traditional(i) for i in obj]
    if isinstance(obj, dict):
        return {k: (v if k == 'avatar_url' else _to_traditional(v)) for k, v in obj.items()}
    return obj


class '''
    s = s.replace("\nclass ", helper, 1)
    marker = '"""发送单条 Discord 消息，并复用 Telegram 的有限重试思路处理 429/5xx。"""\n'
    assert marker in s, "upstream changed; patch needs update"
    s = s.replace(marker, marker + "        payload = _to_traditional(payload)\n", 1)
p.write_text(s, encoding="utf-8")
print("patched", p)
