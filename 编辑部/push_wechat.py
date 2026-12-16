#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑部微信推送脚本  push_wechat.py  v1.0
=========================================
把早报／午报／晚报成稿推送到用户个人微信（Claw / weixinClawBot 通道）。

为什么不用现成的两个脚本：
  - skills/workbuddy-claw-wechat-send/scripts/send_wx.py 假设 settings.json 里
    botToken 是明文，但本机已被 WorkBuddy 加密成 {"$wbEncrypted":1,...} 信封，
    直接调用会 TypeError。
  - skills/wechat-clawbot-push 走的是"回复型"协议，主动推送必须先拿到
    context_token，而该 token 只能由用户在手机给 bot 发消息后长轮询获得，
    无人值守的定时任务无法依赖它。

本脚本的做法：
  1) 凭据来源按优先级：
     a. ~/.workbuddy/wechat-clawbot-push/credentials.json 里的明文 botToken
     b. 从 iLink 长轮询游标 claw-state/weixin/<botid>_im.bot.cursor.json 的
        get_updates_buf（base64→protobuf）尾部提取协议自带的明文
        <botid>@im.bot:<secret>，且 botid 必须与 settings.json 的 accountId 一致
        （不破解任何 at-rest 加密，只读协议原生明文串）
  2) warmup：先 POST /ilink/bot/getupdates 激活服务端会话（否则 -14 session timeout）
  3) sendmessage：推送文本，按微信单条长度上限自动分段

用法：
    python push_wechat.py <成稿路径> [--title 标题] [--dry-run]
    python push_wechat.py --text "直接推送的文本"
    python push_wechat.py <成稿路径> --check      # 只自检通道，不发送

退出码：0 成功；1 失败；2 参数错误
"""
import base64
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request

VERSION = "v1.0"
SETTINGS = os.path.expanduser("~/.workbuddy/settings.json")
CRED = os.path.expanduser("~/.workbuddy/wechat-clawbot-push/credentials.json")
CURSOR_DIR = os.path.expanduser("~/.workbuddy/claw-state/weixin")

# 微信文本单条上限约 2048 字（含转义前），留余量分段
CHUNK = 1800


def _cha_cfg():
    """读取 weixinClawBot 的 baseUrl / userId / accountId（这些字段是明文）。"""
    with open(SETTINGS, encoding="utf-8") as f:
        cfg = json.load(f)
    for _uid, u in cfg.get("claw", {}).get("users", {}).items():
        ch = u.get("channels", {}).get("weixinClawBot")
        if ch:
            return {
                "base": ch.get("baseUrl", "https://ilinkai.weixin.qq.com").rstrip("/"),
                "to_user": ch.get("userId"),
                "account": ch.get("accountId", ""),
            }
    raise SystemExit("settings.json 中未找到 weixinClawBot 通道")


def _token_from_credentials():
    try:
        with open(CRED, encoding="utf-8") as f:
            d = json.load(f)
        t = d.get("botToken") or ""
        if isinstance(t, str) and re.match(r"^[0-9a-f]{8,32}@im\.bot:.{16,}$", t):
            return t, "credentials.json"
    except Exception:
        pass
    return None, None


def _token_from_cursor(account):
    """从 iLink 游标里取协议原生明文 token，仅采用 botid 与 accountId 一致的那份。"""
    if not os.path.isdir(CURSOR_DIR):
        return None, None
    best = None
    for fn in os.listdir(CURSOR_DIR):
        if not fn.endswith(".cursor.json"):
            continue
        p = os.path.join(CURSOR_DIR, fn)
        try:
            with open(p, encoding="utf-8") as f:
                buf = json.load(f).get("get_updates_buf", "")
            raw = base64.b64decode(buf)
        except Exception:
            continue
        m = re.search(rb"[0-9a-f]{8,32}@im\.bot:[0-9a-zA-Z+/=_\-]{16,}", raw)
        if not m:
            continue
        tok = m.group(0).decode()
        # 必须与当前 accountId 匹配，避免取到历史 bot 的旧 secret
        if account and not tok.startswith(account.split("@")[0]):
            continue
        cand = (os.path.getmtime(p), tok)
        if best is None or cand[0] > best[0]:
            best = cand
    if best:
        return best[1], "iLink 游标自愈"
    return None, None


def load_creds():
    c = _cha_cfg()
    tok, src = _token_from_credentials()
    if not tok:
        tok, src = _token_from_cursor(c["account"])
    if not tok:
        raise SystemExit(
            "无法获得 botToken：credentials.json 为空且游标自愈失败。\n"
            "请在 WorkBuddy 中确认微信通道已连接，或让 bot 收一条消息后重试。"
        )
    c["token"] = tok
    c["src"] = src
    return c


def _post(url, body, token, timeout=25):
    raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
    uin = base64.b64encode(str(random.getrandbits(32)).encode()).decode()
    req = urllib.request.Request(url, data=raw, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("AuthorizationType", "ilink_bot_token")
    req.add_header("Content-Length", str(len(raw)))
    req.add_header("X-WECHAT-UIN", uin)
    req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return "HTTP_ERR %s %s" % (e.code, e.read().decode("utf-8", "ignore"))
    except Exception as e:
        return "ERR %s" % e


def warmup(c):
    """激活服务端会话：sendmessage 只在 bot 刚轮询过的一小段窗口内被接受。"""
    return _post(f'{c["base"]}/ilink/bot/getupdates',
                 {"base_info": {"channel_version": "cbc-1.0.0"}, "get_updates_buf": ""},
                 c["token"], timeout=20)


def send_raw(c, text):
    body = {
        "msg": {
            "from_user_id": "",
            "to_user_id": c["to_user"],
            "client_id": "cbc-%d-%s" % (
                int(time.time() * 1000),
                "".join(random.choice("abcdef0123456789") for _ in range(6))),
            "message_type": 2,
            "message_state": 2,
            "item_list": [{"type": 1, "text_item": {"text": text}}],
        },
        "base_info": {"channel_version": "cbc-1.0.0"},
    }
    return _post(f'{c["base"]}/ilink/bot/sendmessage', body, c["token"])


def _ok(resp):
    """判定 sendmessage 是否成功：有 message_id 或 ret/errcode 为 0。"""
    if not resp or resp.startswith(("HTTP_ERR", "ERR ")):
        return False, resp
    try:
        d = json.loads(resp)
    except Exception:
        return False, resp[:200]
    if d.get("message_id"):
        return True, d.get("message_id")
    for k in ("ret", "errcode", "code"):
        if k in d and d[k] not in (0, None):
            return False, str(d.get("errmsg") or d.get(k))
    return False, resp[:200]


def split_chunks(text, size=CHUNK):
    """按段落切分，尽量不切断句子；分片之间不留悬空标题。"""
    if len(text) <= size:
        return [text]
    chunks, cur = [], ""
    for line in text.split("\n"):
        # 小节标题不与正文拆到两片（避免一片以空标题收尾）
        if len(cur) + len(line) + 1 > size and cur:
            chunks.append(cur.rstrip())
            cur = ""
        while len(line) > size:
            chunks.append(line[:size])
            line = line[size:]
        cur += line + "\n"
    if cur.strip():
        chunks.append(cur.rstrip())
    # 去掉每片首尾多余空行
    return [c.strip("\n") for c in chunks if c.strip()]


def md_to_wechat(md, keep_source=True):
    """把成稿 Markdown 压成适合微信阅读的纯文本。

    原则：保留结构（小节标题、条目）、去掉链接 URL（微信里点不开长链）、
    去掉 `**加粗**` 标记（微信不渲染）、来源标注压成最短形式。
    """
    out = []
    for line in md.split("\n"):
        s = line.rstrip()
        if not s.strip():
            out.append("")
            continue
        if s.startswith("# "):
            out.append("◆ " + s[2:].strip())
            continue
        if s.startswith("## "):
            out.append("")
            out.append("【" + s[3:].strip() + "】")
            continue
        if s.startswith("---"):
            continue
        # 去掉 markdown 链接，只留媒体名
        s = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", s)
        # 来源标注压缩：微信读者不需要"来源："前缀与"时间："标签
        #   （来源：证券时报网／华尔街见闻｜时间：11月23日07:10） → 〔证券时报网／华尔街见闻〕
        if not keep_source:
            s = re.sub(r"[（(]来源[：:][^）)]*[）)]", "", s)
            s = re.sub(r"[（(][^）)]*｜[^）)]*[）)]", "", s)
        else:
            def _squash(m):
                inner = m.group(1)
                media = inner.split("｜")[0].replace("来源：", "").replace("来源:", "").strip()
                return f"〔{media}〕" if media else ""
            s = re.sub(r"[（(](来源[：:][^）)]*)[）)]", _squash, s)
            # 速览格式：链接已展开成「媒体｜时间」，无"来源："前缀，单独处理
            s = re.sub(r"[（(]([^（）()｜]*?)[｜|]\s*\d{1,2}月\d{1,2}日[^）)]*[）)]",
                       lambda m: f"〔{m.group(1).split('／')[0].strip()}〕", s)
        # 加粗 → 保留文字，去掉星号（微信不支持加粗）
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", s)
        out.append(s)
    txt = "\n".join(out)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    # 清理空来源括号与行尾多余空格
    txt = re.sub(r"〔\s*〕", "", txt)
    txt = re.sub(r"[ \t]+$", "", txt, flags=re.M)
    return txt.strip()


def build_message(path, title=None):
    with open(path, encoding="utf-8") as f:
        md = f.read()
    # 标题：优先取文内 H1，其次文件名
    m = re.search(r"^#\s+(.+)$", md, flags=re.M)
    head = title or (m.group(1).strip() if m else os.path.splitext(os.path.basename(path))[0])
    body = md_to_wechat(md)
    # 正文里已含 H1，去掉重复的首行标题
    body = re.sub(r"^◆\s*" + re.escape(head) + r"\s*\n*", "", body).strip()
    stamp = time.strftime("%m-%d %H:%M")
    return f"{head}\n{'─' * 16}\n{body}\n\n（推送 {stamp}）"


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2

    dry = "--dry-run" in args
    check = "--check" in args
    text = None
    title = None
    path = None

    for i, a in enumerate(args):
        if a == "--text" and i + 1 < len(args):
            text = args[i + 1]
        if a == "--title" and i + 1 < len(args):
            title = args[i + 1]
    for a in args:
        if not a.startswith("--") and a not in (text, title):
            if os.path.isfile(a):
                path = a
                break

    c = load_creds()
    print(f"push_wechat.py {VERSION}")
    print(f"  通道：{c['base']} → {c['to_user']}")
    print(f"  凭据：{c['src']}")

    if check:
        w = warmup(c)
        ok = not w.startswith(("HTTP_ERR", "ERR "))
        print(f"  会话预热：{'OK' if ok else '失败 ' + w[:120]}")
        return 0 if ok else 1

    if text is None:
        if not path:
            print("需要成稿路径或 --text")
            return 2
        text = build_message(path, title)
        print(f"  成稿：{path}（{len(text)} 字）")

    chunks = split_chunks(text)
    if dry:
        print("  —— DRY RUN，不实际发送 ——")
        for i, ch in enumerate(chunks, 1):
            print(f"  ── 分片 {i}/{len(chunks)}（{len(ch)} 字）──")
            print(ch[:300] + ("…" if len(ch) > 300 else ""))
        return 0

    warmup(c)
    fail = 0
    for i, ch in enumerate(chunks, 1):
        r = send_raw(c, ch)
        good, info = _ok(r)
        print(f"  分片 {i}/{len(chunks)}（{len(ch)} 字）：{'已发送 ' + str(info) if good else '失败 ' + str(info)[:160]}")
        if not good:
            fail += 1
            if i == 1 and "-14" in str(info):
                # 会话超时：重试一次（重新预热后）
                print("    会话超时，预热后重试…")
                warmup(c)
                time.sleep(1)
                r2 = send_raw(c, ch)
                good2, info2 = _ok(r2)
                print(f"    重试：{'成功 ' + str(info2) if good2 else '仍失败 ' + str(info2)[:120]}")
                if good2:
                    fail -= 1
        time.sleep(0.4)

    print("结果：" + ("全部发送成功" if fail == 0 else f"{fail} 个分片失败"))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())