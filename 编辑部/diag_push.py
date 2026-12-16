#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推送通道诊断  diag_push.py  v1.0
================================
一条命令分清「ret -2 prepare failed」与「errcode -14 TOKEN_EXPIRED」，
避免在错误方向上白耗时间（改报文、预热、反复 --acquire 全是无效功）。

做四件事（全部只读，不发送消息、不推进游标、不消耗配额）：
  1) 凭证：botToken 能否取到（credentials.json / iLink 游标自愈）
  2) 鉴权：POST getupdates 是否 200 且无 errcode
  3) 会话：getconfig 能否拿到 typing_ticket、sendtyping 是否 ret:0
  4) 待发：缓存里 context_token / user_id 是否存在、缓存多久

结论直接给出下一步该做什么。

用法：
    python diag_push.py

退出码：0 通道可发（只是可能需激活会话）；1 凭证/鉴权故障；2 缺 token
"""
import base64
import importlib.util
import json
import os
import sys
import time

BRIDGE = os.path.expanduser(
    "~/.workbuddy/skills/wechat-clawbot-push/scripts/wechat_clawbot_push_mcp.py")
CACHE = os.path.expanduser("~/.workbuddy/wechat-clawbot-push/push_cache.json")
VERSION = "v1.0"


def load_bridge():
    if not os.path.isfile(BRIDGE):
        raise SystemExit(f"找不到推送桥：{BRIDGE}")
    spec = importlib.util.spec_from_file_location("_diag_bridge", BRIDGE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    print(f"diag_push.py {VERSION}　（只读诊断，不发送）\n")
    m = load_bridge()

    # ---- 1) 凭证 ----
    print("[1/4] 凭证")
    try:
        bearer = m.get_token_from_settings()
        bot = bearer.split(":", 1)[0]
        print(f"  OK　botToken 可读（bot id {bot}，长度 {len(bearer)}）")
    except Exception as e:
        print(f"  FAIL　{str(e)[:160]}")
        print("\n结论：凭证不可读，先解决凭证问题（见 SKILL.md「凭证加密适配」）。")
        return 1

    # ---- 2) 鉴权 ----
    print("\n[2/4] 鉴权（getupdates，只读）")
    st, resp = m.ilink_post(
        "/ilink/bot/getupdates",
        {"get_updates_buf": "", "base_info": {"channel_version": m.CHANNEL_VERSION}},
        bearer)
    if st == 200 and "errcode" not in resp:
        print(f"  OK　HTTP {st}，无 errcode（返回新游标即证明 token 有效）")
    else:
        print(f"  FAIL　HTTP {st} | {json.dumps(resp, ensure_ascii=False)[:180]}")
        print("\n结论：botToken 鉴权失败。可能 secret 已轮转，"
              "跑 --resync 用游标最新值刷新 credentials.json。")
        return 1

    # ---- 3) 会话 ----
    print("\n[3/4] 会话可写性（getconfig + sendtyping，只读）")
    cache = m.load_cache()
    uid = cache.get("user_id")
    ctx = cache.get("context_token")
    sess_ok = False
    if not uid:
        print("  SKIP　缓存里没有 user_id，跳过（需先 --acquire 绑一次）")
    else:
        st1, cfg = m.ilink_post(
            "/ilink/bot/getconfig",
            {"base_info": {"channel_version": m.CHANNEL_VERSION}, "ilink_user_id": uid},
            bearer)
        ticket = (cfg or {}).get("typing_ticket")
        print(f"  getconfig　HTTP {st1} | typing_ticket "
              f"{'已取得（%d 字节）' % len(ticket) if ticket else '未返回'}")
        if ticket:
            st2, r2 = m.ilink_post(
                "/ilink/bot/sendtyping",
                {"base_info": {"channel_version": m.CHANNEL_VERSION},
                 "ilink_user_id": uid, "typing_ticket": ticket},
                bearer)
            ok2 = (r2 or {}).get("ret") == 0
            print(f"  sendtyping　HTTP {st2} | ret {(r2 or {}).get('ret')} "
                  f"→ {'OK' if ok2 else 'FAIL'}")
            sess_ok = ok2

    # ---- 4) 待发状态 ----
    print("\n[4/4] 待发状态")
    if ctx and uid:
        at = cache.get("acquired_at")
        age = (time.time() - at) / 86400 if at else None
        age_s = f"{age:.1f} 天" if age is not None else "无时间戳"
        print(f"  context_token　已缓存（{len(ctx)} 字节，{age_s}）")
        print(f"  user_id　　　　{uid}")
    else:
        print("  缺 context_token 或 user_id")
        print("\n结论：尚未完成首次绑定。请手机微信给 bot 发一条消息，"
              "再跑 --acquire。")
        return 2

    # ---- 结论 ----
    print("\n" + "=" * 56)
    if sess_ok:
        print("通道健康：凭证有效、鉴权通过、会话可写、token 就绪。")
        print()
        print("若此时 sendmessage 仍报 ret -2 prepare failed，则是")
        print("**用户侧下行会话不活跃或配额用尽** —— 这与上述三项均无关。")
        print()
        print("唯一可靠解法：用手机微信给这个 bot 发一条任意消息，然后立刻重推。")
        print("（WorkBuddy 主端也在轮询同一 bot，所以 --acquire 拿不到新 token 属正常，")
        print("  不影响发送；会话激活后旧 token 即可用。）")
        print()
        print("不要：改报文 / 预热 getupdates / 反复 --acquire 空跑。")
    else:
        print("会话层诊断未通过（见上）。先修会话，再谈发送。")
    print("=" * 56)
    return 0 if sess_ok else 1


if __name__ == "__main__":
    sys.exit(main())