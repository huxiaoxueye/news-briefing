#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推送通道每日巡检  daily_check.py  v1.0
=======================================
零打扰巡检：**不发送任何微信消息**，只用只读接口判断推送通道的健康度，
并把「今天可能会推不出去」这件事提前说出来。

为什么需要它（2026-11-24 实测教训）：
  原生 --keepalive 只看 context_token 的年龄（7 天阈值），但当天真实故障是
  **下行会话失效**：10:23 还能发，12:26 就报 ret -2 prepare failed，间隔仅 2 小时。
  token 明明"缓存 0.2 天、状态正常"，却发不出去。7 天阈值对此完全无效。

  实测得到会话 TTL 落在 2.33h—4.38h 之间：
    08:03 用户发消息 → 10:06 成功(2.05h) → 10:23 成功(2.33h) → 12:26 失败(4.38h)
  而三刊发布的间隔是 4.0h（早报→午报）与 8.5h（午报→晚报），必然跨越 TTL。

本脚本的四个检查（全部只读）：
  1) 凭证：botToken 能否取到（credentials.json / iLink 游标自愈）
  2) 鉴权：POST getupdates 是否 200 且无 errcode
  3) 会话：getconfig 能否拿到 typing_ticket、sendtyping 是否 ret:0
  4) 时效：距上一次「成功推送」过去多久（读 publish_timing.log 的 finish 行）
     这是最关键的判据 —— 超过 2.5 小时即视为「下行会话大概率已失效」

输出分级：
  OK       通道健康且距上次成功推送 < 2.5h，可放心推
  WARN     距上次成功推送 > 2.5h（会话可能已失效），推之前先让用户发条消息
  RISK     距上次成功推送 > 4h，几乎必定 ret -2
  FAIL     凭证/鉴权/会话故障（与时间无关）

用法：
    python daily_check.py             # 巡检并输出结论
    python daily_check.py --quiet     # 仅输出一行结论（供定时任务）
    python daily_check.py --json      # 机器可读

退出码：0 OK／WARN；1 RISK／FAIL（便于定时任务判断是否要提醒用户）
"""
import argparse
import importlib.util
import json
import os
import re
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE = os.path.expanduser(
    "~/.workbuddy/skills/wechat-clawbot-push/scripts/wechat_clawbot_push_mcp.py")
TIMING_LOG = os.path.join(HERE, "07_临时", "publish_timing.log")

VERSION = "v1.0"

# 会话失效的两个警戒线（小时）。2.5h 取实测 2.33h 成功 + 一点余量；
# 4.0h 取实测 4.38h 失败的保守内侧。
WARN_HOURS = 2.5
RISK_HOURS = 4.0


def load_bridge():
    if not os.path.isfile(BRIDGE):
        raise SystemExit(f"找不到推送桥：{BRIDGE}")
    spec = importlib.util.spec_from_file_location("_daily_bridge", BRIDGE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def last_success_push():
    """从 publish_timing.log 找最近一条 finish 记录（finish 只在推送成功后才写）。
    返回 (datetime, 刊名, 链接) 或 (None, None, None)。"""
    if not os.path.isfile(TIMING_LOG):
        return None, None, None
    latest = None
    try:
        with open(TIMING_LOG, encoding="utf-8") as f:
            for ln in f:
                parts = ln.rstrip("\n").split("\t")
                if len(parts) < 5 or parts[2] != "finish":
                    continue
                try:
                    ts = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    continue
                if latest is None or ts > latest[0]:
                    latest = (ts, parts[1], parts[4])
    except Exception:
        return None, None, None
    return latest if latest else (None, None, None)


def check():
    """执行四项只读检查，返回结果 dict。"""
    r = {"version": VERSION, "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
         "checks": {}, "level": "OK", "reasons": [], "advice": ""}
    m = load_bridge()

    # ---- 1) 凭证 ----
    try:
        bearer = m.get_token_from_settings()
        r["checks"]["credential"] = {
            "ok": True, "bot_id": bearer.split(":", 1)[0], "len": len(bearer)}
    except Exception as e:
        r["checks"]["credential"] = {"ok": False, "error": str(e)[:200]}
        r["level"] = "FAIL"
        r["reasons"].append("botToken 不可读")
        r["advice"] = ("凭证不可读。跑 --resync 用 iLink 游标最新值刷新 "
                       "credentials.json；仍不行按 SKILL.md「路径 B」让 WorkBuddy 解密。")
        return r

    # ---- 2) 鉴权 ----
    st, resp = m.ilink_post(
        "/ilink/bot/getupdates",
        {"get_updates_buf": "", "base_info": {"channel_version": m.CHANNEL_VERSION}},
        bearer)
    auth_ok = (st == 200 and "errcode" not in (resp or {}))
    r["checks"]["auth"] = {"ok": auth_ok, "http": st,
                           "errmsg": (resp or {}).get("errmsg")}
    if not auth_ok:
        r["level"] = "FAIL"
        r["reasons"].append("botToken 鉴权失败")
        r["advice"] = ("鉴权失败，secret 可能已轮转：跑 --resync 刷新 credentials.json。")
        return r

    # ---- 3) 会话可写性（sendtyping，不产生消息、不消耗下行配额）----
    cache = m.load_cache()
    uid = cache.get("user_id")
    ctx = cache.get("context_token")
    sess_ok = False
    if uid:
        st1, cfg = m.ilink_post(
            "/ilink/bot/getconfig",
            {"base_info": {"channel_version": m.CHANNEL_VERSION}, "ilink_user_id": uid},
            bearer)
        ticket = (cfg or {}).get("typing_ticket")
        if ticket:
            st2, r2 = m.ilink_post(
                "/ilink/bot/sendtyping",
                {"base_info": {"channel_version": m.CHANNEL_VERSION},
                 "ilink_user_id": uid, "typing_ticket": ticket},
                bearer)
            sess_ok = ((r2 or {}).get("ret") == 0)
        r["checks"]["session"] = {"ok": sess_ok, "has_uid": True}
    else:
        r["checks"]["session"] = {"ok": False, "has_uid": False}

    r["checks"]["token"] = {
        "has_context_token": bool(ctx),
        "len": len(ctx) if ctx else 0,
        "age_days": (round((time.time() - cache.get("acquired_at", 0)) / 86400, 2)
                     if cache.get("acquired_at") else None),
    }
    if not (ctx and uid):
        r["level"] = "FAIL"
        r["reasons"].append("缺 context_token / user_id")
        r["advice"] = ("尚未完成绑定：手机微信给 bot 发一条消息，"
                       "再跑 --acquire。")
        return r

    # ---- 4) 时效：距上次成功推送多久（最关键判据）----
    ts, name, _url = last_success_push()
    if ts is None:
        r["checks"]["freshness"] = {"ok": False, "hours": None,
                                    "note": "timing 日志里没有 finish 记录"}
        r["level"] = "WARN"
        r["reasons"].append("无历史成功推送记录，无法判断会话新鲜度")
        r["advice"] = ("没有可参照的成功推送。保守起见，正式推送前请先在手机给 bot "
                       "发一条消息激活会话。")
        return r

    hours = (datetime.now() - ts).total_seconds() / 3600
    r["checks"]["freshness"] = {
        "ok": hours < WARN_HOURS, "hours": round(hours, 2),
        "last_push": ts.strftime("%Y-%m-%d %H:%M:%S"), "issue": name,
    }

    if hours >= RISK_HOURS:
        r["level"] = "RISK"
        r["reasons"].append(f"距上次成功推送 {hours:.1f}h（≥{RISK_HOURS}h），会话几乎必定已失效")
        r["advice"] = ("几乎必定报 ret -2 prepare failed。"
                       "**请在手机微信给 bot 发一条任意消息**，再跑推送。")
    elif hours >= WARN_HOURS:
        r["level"] = "WARN"
        r["reasons"].append(f"距上次成功推送 {hours:.1f}h（≥{WARN_HOURS}h），会话可能已失效")
        r["advice"] = ("会话可能已失效（实测 TTL 约 2.4—4.4h）。"
                       "建议先在手机给 bot 发一条消息，再推。")
    else:
        r["advice"] = "通道健康，可直接推送。"

    if not sess_ok:
        if r["level"] in ("OK", "WARN"):
            r["level"] = "WARN"
        r["reasons"].append("sendtyping 未通过（会话层异常）")

    return r


def render(r, quiet=False):
    if quiet:
        line = f"[{r['level']}] "
        fr = r["checks"].get("freshness") or {}
        if fr.get("hours") is not None:
            line += f"距上次成功推送 {fr['hours']:.1f}h"
        else:
            line += (r["reasons"][0] if r["reasons"] else "状态未知")
        if r["level"] != "OK":
            line += " | " + r["advice"]
        print(line)
        return

    print(f"daily_check.py {r['version']}　{r['ts']}")
    print("（零打扰巡检：不发送任何微信消息）\n")
    c = r["checks"]

    cr = c.get("credential") or {}
    print(f"[1/4] 凭证　　{'OK' if cr.get('ok') else 'FAIL'}"
          + (f"　bot id {cr.get('bot_id')}" if cr.get("ok") else ""))

    au = c.get("auth") or {}
    print(f"[2/4] 鉴权　　{'OK' if au.get('ok') else 'FAIL'}　HTTP {au.get('http')}"
          + ("" if au.get("ok") else f"　{au.get('errmsg')}"))

    se = c.get("session") or {}
    print(f"[3/4] 会话　　{'OK' if se.get('ok') else 'FAIL'}　"
          f"{'sendtyping ret:0' if se.get('ok') else 'sendtyping 未通过'}")

    tk = c.get("token") or {}
    fr = c.get("freshness") or {}
    age = tk.get("age_days")
    print(f"[4/4] 待发　　context_token {'就绪' if tk.get('has_context_token') else '缺失'}"
          f"（{age} 天前取得）" if age is not None else
          f"[4/4] 待发　　context_token {'就绪' if tk.get('has_context_token') else '缺失'}")

    if fr.get("hours") is not None:
        print(f"       距上次成功推送　{fr['hours']:.1f} 小时"
              f"（{fr['last_push']}　{fr['issue']}）")

    print("\n" + "=" * 58)
    print(f"结论：{r['level']}")
    for x in r["reasons"]:
        print(f"  · {x}")
    print(f"\n建议：{r['advice']}")
    print("=" * 58)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true", help="仅输出一行结论")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    r = check()
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        render(r, quiet=args.quiet)
    return 0 if r["level"] in ("OK", "WARN") else 1


if __name__ == "__main__":
    sys.exit(main())