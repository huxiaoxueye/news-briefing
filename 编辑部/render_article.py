#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑部文章页渲染器  render_article.py  v2.0
============================================
把一份成稿 Markdown 渲染成「公众号样式」的移动端网页，用于微信推送后点开看全文。

v2.0 做了什么（2026-12-04，阅读体验专项）
------------------------------------------------------------------
旧版页面能看，但只是"能看"：
  · 只有浅色一种配色，夜里在微信里读等于直视白板；
  · 字号固定 17px，长辈/小屏读者没法调；
  · 十节目录在 11-24 被删掉后，读者跳节只能靠手指划；
  · 来源行是一行灰字，媒体名和链接混在一起，点不点得中全凭运气；
  · 表格把表头整行丢掉（head 变量算了却没用），每行只剩三个裸数字，
    读者看不出哪个是点位、哪个是涨跌幅；
  · 文末「**声明**：…」不是斜体，旧正则认不出来，于是这段窗口说明
    被当成第十节的一条正文渲染，页脚反而是模板默认文案。

v2.0 逐条对上：
  1. 深浅双主题（跟随系统 + 手动切换，localStorage 记忆）
  2. 字号四档循环（15/17/19/21px），同样记忆
  3. 顶部进度条 + 吸顶栏（显示当前所在章节）+ 抽屉式目录 + 回到顶部
  4. 来源行改成「来源 + 媒体胶囊链接 + 时间」三段式，胶囊是可点区域
  5. 表格保留表头：窄屏用「列名：值」标签行，宽屏还原成真表格
  6. 页脚渲染文末真实声明（斜体与「**声明**：」两种写法都认）
  7. 刊头补统计条：本期条数 / 节数 / 预计阅读时长
  8. 目录页（index.html）支持按刊别筛选、关键词搜索、深浅主题

硬约束（改样式时不要破坏，selfcheck 7b 靠它对账）
------------------------------------------------------------------
  · 每节标题必须是纯文本 `<h2>节名</h2>`——不能加属性、不能包 <span>；
  · 每条新闻必须是 `<div class="item">`（属性也不能加）；
  · `<header data-headline="...">` 与 `<title>` 保持现有形态（目录页靠它提取）。
  7b 用 `re.finditer(r"<h2>(.*?)</h2>")` 分节、再数 `<div class="item">`。
  一旦写成 `<h2 id="x">`，正则直接漏掉整节，页面会被误判成"不是这份稿"。

用法：
    python render_article.py <成稿.md> [-o 输出.html] [--kicker 刊名]
    python render_article.py <成稿.md> --dir 输出目录 --index
"""
import html
import os
import re
import sys

VERSION = "v2.0"

# ---------------------------------------------------------------- 主题变量
LIGHT_VARS = """
  --ink:#16181c; --ink2:#3d4148; --ink3:#8b919a;
  --line:#e6e8eb; --line2:#f0f1f3;
  --bg:#ffffff; --soft:#f5f6f8; --card:#ffffff; --bar:rgba(255,255,255,.88);
  --accent:#c0392b; --accent-ink:#a5301f; --accent-soft:#fdf4f2;
  --link:#2f6fb0; --chip:#eef3f9; --chip-ink:#2f5f93; --chip-line:#dbe6f2;
  --obs-bg:#fdf6f5; --obs-line:#e8b4ae; --obs-ink:#6b4a46;
  --notice-bg:#fdfaf3; --notice-line:#efe3c8; --notice-ink:#6b5a35;
  --tbl-head:#f5f6f8;
  --up:#c0392b; --down:#1e8449;
  --fs:17px; --lh:1.8;
  --shadow:0 1px 2px rgba(0,0,0,.04),0 6px 18px rgba(0,0,0,.06);
"""

DARK_VARS = """
  --ink:#e9ecef; --ink2:#c2c7ce; --ink3:#868d96;
  --line:#2a2d33; --line2:#22252a;
  --bg:#111315; --soft:#1b1e22; --card:#17191c; --bar:rgba(17,19,21,.88);
  --accent:#e8705f; --accent-ink:#f08a7b; --accent-soft:#241a19;
  --link:#7fb2e5; --chip:#1e2733; --chip-ink:#9cc4ee; --chip-line:#2b3948;
  --obs-bg:#211a19; --obs-line:#5a3a36; --obs-ink:#d9b8b3;
  --notice-bg:#211f17; --notice-line:#4a4326; --notice-ink:#d8c89a;
  --tbl-head:#1b1e22;
  --up:#ef6a57; --down:#4bbf7b;
  --shadow:0 1px 2px rgba(0,0,0,.3),0 6px 18px rgba(0,0,0,.28);
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{{title}}</title>
<meta name="description" content="{{desc}}">
<meta property="og:type" content="article">
<meta property="og:title" content="{{og_title}}">
<meta property="og:description" content="{{desc}}">
<meta name="format-detection" content="telephone=no">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme:light)">
<meta name="theme-color" content="#111315" media="(prefers-color-scheme:dark)">
<link rel="icon" href="data:image/svg+xml,{{favicon}}">
<style>
:root{{{LIGHT}}}
html[data-theme="dark"]{{{DARK}}}
@media (prefers-color-scheme:dark){ html:not([data-theme="light"]){{{DARK}}} }

*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
html,body{margin:0;padding:0;background:var(--bg)}
body{
  color:var(--ink);
  font:var(--fs)/var(--lh) -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  padding:0 0 72px;
  -webkit-font-smoothing:antialiased;
  font-variant-numeric:tabular-nums;
}
.wrap{max-width:720px;margin:0 auto;padding:0 20px}

/* 顶部进度条 */
.progress{position:fixed;top:0;left:0;right:0;height:2px;z-index:60;pointer-events:none}
.progress i{display:block;height:100%;background:var(--accent);transform-origin:0 50%;transform:scaleX(0)}

/* 吸顶栏 */
.topbar{
  position:fixed;top:0;left:0;right:0;z-index:55;display:flex;align-items:center;gap:10px;
  height:46px;padding:0 14px;background:var(--bar);
  -webkit-backdrop-filter:saturate(180%) blur(12px);backdrop-filter:saturate(180%) blur(12px);
  border-bottom:1px solid var(--line);
  transform:translateY(-102%);transition:transform .22s ease;
}
.topbar.on{transform:none}
.tb-pub{font-weight:700;font-size:14px;color:var(--accent);white-space:nowrap}
.tb-sec{flex:1;min-width:0;font-size:13px;color:var(--ink2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tb-btns{display:flex;gap:6px;flex:none}
.tb-btns button{
  appearance:none;border:1px solid var(--line);background:var(--card);color:var(--ink2);
  font:inherit;font-size:12px;line-height:1;padding:7px 10px;border-radius:999px;cursor:pointer;
}
.tb-btns button:active{background:var(--soft)}

/* 刊头 */
header{padding:36px 0 16px;border-bottom:1px solid var(--line);margin-bottom:20px}
.kicker{font-size:22px;letter-spacing:.5px;font-weight:700;line-height:1.35;margin-bottom:9px}
.meta{font-size:13px;color:var(--ink3);line-height:1.9}
.meta .dot{margin:0 7px;color:var(--line)}
.stats{display:flex;flex-wrap:wrap;gap:7px;margin-top:13px}
.pill{font-size:12px;color:var(--ink3);background:var(--soft);border-radius:999px;padding:3px 10px;line-height:1.7}

/* 刊头提示（补发说明／更正公告） */
.notice{background:var(--notice-bg);border:1px solid var(--notice-line);border-radius:9px;padding:13px 16px;margin:20px 0 28px}
.notice p{margin:0;font-size:13.5px;line-height:1.8;color:var(--notice-ink)}
.notice p+p{margin-top:8px}

/* 分节 */
section{margin:0 0 36px;scroll-margin-top:56px;counter-increment:sec}
body{counter-reset:sec}
h2{
  position:relative;font-size:19px;font-weight:700;margin:36px 0 16px;padding-left:13px;
  border-left:4px solid var(--accent);line-height:1.4;letter-spacing:-.2px;
}
h2::before{
  content:counter(sec);display:inline-block;min-width:18px;margin-right:8px;
  font-size:12px;font-weight:700;color:var(--accent);opacity:.55;
  font-variant-numeric:tabular-nums;vertical-align:1px;
}
h2:first-child{margin-top:0}

/* 条目 */
.item{margin:0 0 20px;padding:0 0 20px;border-bottom:1px dashed var(--line)}
.item:last-child{border-bottom:none;padding-bottom:0;margin-bottom:4px}
.item-h{font-size:calc(var(--fs) + .5px);font-weight:600;line-height:1.6;margin:0 0 7px;color:var(--ink)}
.item-b{font-size:calc(var(--fs) - 1px);line-height:var(--lh);color:var(--ink2);margin:0 0 10px}
.item-b:last-child{margin-bottom:0}
.item-b a{color:var(--link);text-decoration:none;border-bottom:1px solid var(--line)}
.num{
  display:inline-block;min-width:22px;height:22px;line-height:22px;margin-right:7px;
  text-align:center;border-radius:6px;background:var(--accent-soft);color:var(--accent);
  font-size:12.5px;font-weight:700;vertical-align:1px;
}

/* 来源行：来源 + 媒体胶囊 + 时间 */
.src{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:10px;font-size:12.5px;color:var(--ink3)}
.src-k{color:var(--ink3)}
.chip{
  display:inline-flex;align-items:center;gap:3px;padding:2px 9px;border-radius:999px;
  background:var(--chip);color:var(--chip-ink);border:1px solid var(--chip-line);
  text-decoration:none;line-height:1.7;max-width:100%;
}
.chip::after{content:"\\2197";font-size:11px;opacity:.7}
.chip:active{opacity:.7}
.src-t{color:var(--ink3)}

/* 本报观察 / 机构观点 */
.obs{
  background:var(--obs-bg);border-left:3px solid var(--obs-line);padding:10px 13px;margin:12px 0 0;
  border-radius:0 6px 6px 0;font-size:calc(var(--fs) - 2px);color:var(--obs-ink);line-height:1.78;
}
.obs b{color:var(--accent)}

/* 表格：窄屏标签行，宽屏真表格 */
.tbl{margin:14px 0 18px;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.tbl-head{display:none}
.tbl-row{padding:10px 13px;border-bottom:1px solid var(--line2);font-size:14.5px;line-height:1.7}
.tbl-row:last-child{border-bottom:none}
.tbl-row:nth-child(odd){background:var(--soft)}
.tbl-cell{display:flex;gap:8px;align-items:baseline}
.tbl-k{flex:none;min-width:66px;color:var(--ink3);font-size:12px}
.tbl-v{flex:1;min-width:0;color:var(--ink)}
.tbl .up,.tbl .down{font-weight:600}
@media(min-width:600px){
  .tbl.has-head .tbl-head{
    display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:10px;
    background:var(--tbl-head);padding:10px 13px;border-bottom:1px solid var(--line);
    font-size:12.5px;font-weight:600;color:var(--ink3);
  }
  .tbl.has-head .tbl-row{
    display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:10px;
  }
  .tbl.has-head .tbl-row:nth-child(odd){background:transparent}
  .tbl.has-head .tbl-row:nth-child(even){background:var(--soft)}
  .tbl.has-head .tbl-cell{display:block}
  .tbl.has-head .tbl-k{display:none}
}

/* 涨跌（中国市场惯例：红涨绿跌） */
.up{color:var(--up);font-weight:600}
.down{color:var(--down);font-weight:600}

/* 页脚 */
footer{margin-top:40px;padding-top:20px;border-top:1px solid var(--line);font-size:13px;color:var(--ink3);line-height:1.85}
.disclaimer{color:var(--ink3)}
.fnav{display:flex;flex-wrap:wrap;gap:14px;margin-top:16px;font-size:13px}
.fnav a{color:var(--link);text-decoration:none}
.stamp{text-align:center;margin-top:24px;font-size:12px;color:var(--ink3);opacity:.7;letter-spacing:1px}

/* 抽屉目录 */
.mask{position:fixed;inset:0;background:rgba(0,0,0,.38);opacity:0;pointer-events:none;transition:opacity .2s;z-index:70}
.mask.on{opacity:1;pointer-events:auto}
.drawer{
  position:fixed;top:0;right:0;bottom:0;width:min(78vw,300px);z-index:80;
  background:var(--bg);display:flex;flex-direction:column;
  transform:translateX(102%);transition:transform .24s ease;
  box-shadow:-8px 0 28px rgba(0,0,0,.18);
}
.drawer.on{transform:none}
.dr-h{display:flex;align-items:center;justify-content:space-between;padding:16px 18px 12px;border-bottom:1px solid var(--line);font-size:14px;font-weight:700}
.dr-h button{appearance:none;border:none;background:none;color:var(--ink3);font-size:22px;line-height:1;padding:2px 6px;cursor:pointer}
.dr-l{list-style:none;margin:0;padding:8px 8px 16px;overflow-y:auto;flex:1}
.dr-l a{display:flex;align-items:center;gap:10px;padding:11px 10px;border-radius:8px;color:var(--ink2);text-decoration:none;font-size:14.5px}
.dr-l a:active{background:var(--soft)}
.dr-n{flex:none;width:22px;height:22px;line-height:22px;text-align:center;border-radius:6px;background:var(--soft);color:var(--accent);font-size:12px;font-weight:700}
.dr-f{padding:12px 18px 18px;border-top:1px solid var(--line);font-size:13px}
.dr-f a{color:var(--link);text-decoration:none}

/* 回到顶部 / 提示 */
.fab{
  position:fixed;right:16px;bottom:22px;z-index:50;width:42px;height:42px;border-radius:50%;
  border:1px solid var(--line);background:var(--card);color:var(--ink2);font-size:17px;
  box-shadow:var(--shadow);opacity:0;pointer-events:none;transform:translateY(8px);
  transition:opacity .2s,transform .2s;cursor:pointer;
}
.fab.on{opacity:1;pointer-events:auto;transform:none}
.toast{
  position:fixed;left:50%;bottom:80px;transform:translate(-50%,10px);z-index:90;
  background:rgba(0,0,0,.8);color:#fff;font-size:13px;padding:7px 14px;border-radius:999px;
  opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;
}
.toast.on{opacity:1;transform:translate(-50%,0)}

@media(max-width:400px){
  .kicker{font-size:20px} h2{font-size:18px} .wrap{padding:0 16px}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  .topbar,.drawer,.mask,.fab,.toast{transition:none}
}
@media print{
  .topbar,.drawer,.mask,.fab,.toast,.progress{display:none!important}
  body{font-size:12pt;padding:0}
  a{color:inherit;text-decoration:none}
}
</style>
</head>
<body>
<div class="progress"><i id="pbar"></i></div>
<div class="topbar" id="topbar">
  <span class="tb-pub">{{kicker}}</span>
  <span class="tb-sec" id="tbsec">{{first_sec}}</span>
  <span class="tb-btns">
    <button id="btnFont" type="button" aria-label="切换字号">字号</button>
    <button id="btnTheme" type="button" aria-label="切换深浅主题">主题</button>
    <button id="btnToc" type="button" aria-label="打开目录">目录</button>
  </span>
</div>

<div class="wrap">
<header data-headline="{{headline}}" data-count="{{count}}" data-stats="{{stats_text}}">
  <div class="kicker">{{kicker}}</div>
  <div class="meta">{{meta}}</div>
  <div class="stats">{{stats_html}}</div>
</header>
{{notice}}
{{body}}
<footer>
  <div class="disclaimer">{{footer}}</div>
  <div class="fnav">
    <a href="index.html">往期回顾</a>
    <a href="#top" id="totop">回到顶部</a>
  </div>
  <div class="stamp">WorkBuddy 编辑部 · {{gen}}</div>
</footer>
</div>

<div class="mask" id="mask"></div>
<nav class="drawer" id="drawer" aria-hidden="true" aria-label="本期目录">
  <div class="dr-h"><span>本期目录</span><button id="drClose" type="button" aria-label="关闭目录">&times;</button></div>
  <ol class="dr-l">{{toc_items}}</ol>
  <div class="dr-f"><a href="index.html">往期回顾 &rarr;</a></div>
</nav>
<button class="fab" id="fab" type="button" aria-label="回到顶部">&uarr;</button>
<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script>
(function(){
  var D=document, root=D.documentElement;
  var K_FS='wb_brief_fs', K_TH='wb_brief_theme';
  function get(k){try{return localStorage.getItem(k);}catch(e){return null;}}
  function set(k,v){try{localStorage.setItem(k,v);}catch(e){}}
  var fs=parseInt(get(K_FS),10);
  if(fs>=13&&fs<=24){root.style.setProperty('--fs',fs+'px');}
  var th=get(K_TH);
  if(th==='dark'||th==='light'){root.setAttribute('data-theme',th);}

  var toast=D.getElementById('toast'), tt=null;
  function say(msg){
    if(!toast)return;
    toast.textContent=msg; toast.classList.add('on');
    clearTimeout(tt); tt=setTimeout(function(){toast.classList.remove('on');},1200);
  }

  var SIZES=[15,17,19,21];
  var bf=D.getElementById('btnFont');
  if(bf)bf.addEventListener('click',function(){
    var cur=parseInt(getComputedStyle(root).getPropertyValue('--fs'),10)||17;
    var i=SIZES.indexOf(cur);
    var nx=SIZES[(i+1)%SIZES.length];
    root.style.setProperty('--fs',nx+'px'); set(K_FS,nx); say('字号 '+nx+'px');
  });

  var bt=D.getElementById('btnTheme');
  if(bt)bt.addEventListener('click',function(){
    var cur=root.getAttribute('data-theme');
    if(!cur){
      cur=(window.matchMedia&&window.matchMedia('(prefers-color-scheme:dark)').matches)?'dark':'light';
    }
    var nx=(cur==='dark')?'light':'dark';
    root.setAttribute('data-theme',nx); set(K_TH,nx);
    say(nx==='dark'?'深色主题':'浅色主题');
  });

  var dr=D.getElementById('drawer'), mk=D.getElementById('mask');
  function toc(open){
    if(!dr)return;
    dr.classList.toggle('on',open);
    if(mk)mk.classList.toggle('on',open);
    dr.setAttribute('aria-hidden',open?'false':'true');
  }
  var btoc=D.getElementById('btnToc'), drc=D.getElementById('drClose');
  if(btoc)btoc.addEventListener('click',function(){toc(!dr.classList.contains('on'));});
  if(drc)drc.addEventListener('click',function(){toc(false);});
  if(mk)mk.addEventListener('click',function(){toc(false);});
  var links=D.querySelectorAll('#drawer .dr-l a');
  for(var i=0;i<links.length;i++){links[i].addEventListener('click',function(){toc(false);});}

  function toTop(e){
    if(e)e.preventDefault();
    window.scrollTo({top:0,behavior:'smooth'});
  }
  var t1=D.getElementById('totop'), fab=D.getElementById('fab');
  if(t1)t1.addEventListener('click',toTop);
  if(fab)fab.addEventListener('click',toTop);

  var bar=D.getElementById('pbar'), top=D.getElementById('topbar'), tsec=D.getElementById('tbsec');
  var secs=[].slice.call(D.querySelectorAll('section[id]'));
  function onScroll(){
    var y=window.pageYOffset||root.scrollTop||0;
    var h=(D.body.scrollHeight-window.innerHeight);
    var p=(h>0)?Math.min(1,Math.max(0,y/h)):0;
    if(bar)bar.style.transform='scaleX('+p+')';
    if(top)top.classList.toggle('on',y>160);
    if(fab)fab.classList.toggle('on',y>600);
    if(tsec&&secs.length){
      var cur=secs[0];
      for(var i=0;i<secs.length;i++){
        if(secs[i].getBoundingClientRect().top<=80){cur=secs[i];}else{break;}
      }
      var h2=cur.querySelector('h2');
      tsec.textContent=h2?h2.textContent:'';
    }
  }
  window.addEventListener('scroll',onScroll,{passive:true});
  onScroll();
})();
</script>
</body>
</html>
"""

FAVICON = ("%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%23c0392b'/%3E"
           "%3Ctext x='32' y='45' font-size='34' text-anchor='middle' fill='white' "
           "font-family='sans-serif'%3E%E6%8A%A5%3C/text%3E%3C/svg%3E")

_RE_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_RE_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\S")


def _fill(tpl, mapping):
    out = tpl
    for k, v in mapping.items():
        out = out.replace("{{%s}}" % k, v)
    return out


# ---------------------------------------------------------------- 行内渲染
def _inline(s, market=False):
    """行内 Markdown → HTML。

    market=True 用于表格单元格：额外把「+1.23%」「-0.85%」按红涨绿跌着色。
    正文里不做这一步——「同比-20%」在句子里是叙述，不是行情，着色会误导。
    """
    tokens = []

    def keep(t):
        tokens.append(t)
        return f"\x00{len(tokens) - 1}\x00"

    def _a(m):
        txt, url = m.group(1), m.group(2)
        return keep('<a href="%s" target="_blank" rel="noopener">%s</a>'
                    % (html.escape(url, quote=True), html.escape(txt)))

    s = _RE_LINK.sub(_a, s)
    s = html.escape(s, quote=False)
    s = re.sub(r"(?<![\w>])(涨|↑)([\d\.]+%)", r'<span class="up">\1\2</span>', s)
    s = re.sub(r"(?<![\w>])(跌|↓)([\d\.]+%)", r'<span class="down">\1\2</span>', s)
    if market:
        s = re.sub(r"(?<![\w>\d])([+＋][\d\.]+%)", r'<span class="up">\1</span>', s)
        s = re.sub(r"(?<![\w>\d.])([-－][\d\.]+%)", r'<span class="down">\1</span>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: tokens[int(m.group(1))], s)
    return s


def _src_html(src):
    """来源标注 → 「来源 + 媒体胶囊链接 + 时间」三段式。

    旧版把整段来源塞进一行灰字，媒体名和链接混排，读者点不中。
    现在媒体名做成胶囊（整块可点），时间单独成段，链接一眼可辨。
    """
    s = (src or "").strip()
    s = s.strip("（）()")
    s = re.sub(r"^\s*来源\s*[：:]\s*", "", s)
    if not s:
        return ""
    chips, times = [], []
    for part in [p.strip() for p in re.split(r"[｜|]", s) if p.strip()]:
        links = _RE_LINK.findall(part)
        if links:
            for txt, url in links:
                chips.append('<a class="chip" href="%s" target="_blank" rel="noopener">%s</a>'
                             % (html.escape(url, quote=True), html.escape(txt.strip())))
            rest = _RE_LINK.sub("", part).strip(" 、,，;；")
            if rest:
                times.append(_inline(rest))
        else:
            times.append(_inline(part))
    if not chips and not times:
        return ""
    out = ['<div class="src">']
    if chips:
        out.append('<span class="src-k">来源</span>')
        out += chips
    for t in times:
        out.append('<span class="src-t">%s</span>' % t)
    out.append("</div>")
    return "".join(out)


# ---------------------------------------------------------------- 文末声明
_DECL_ITALIC = re.compile(r"\n\*((?:(?!\n\s*\n)(?!\n#{1,6} ).)+)\*\s*$", re.S)
_DECL_BOLD = re.compile(
    r"\n\*\*(?:声明|刊头声明|编者声明|编制说明)\*\*\s*[：:]\s*"
    r"((?:(?!\n\s*\n)(?!\n#{1,6} ).)+)\s*$", re.S)


def tail_declaration(md):
    """取文末声明正文（不含语法符号）。取不到返回 None。

    两种写法都认：
      *本期严格执行…本简报仅供参考…*        （斜体，模板写法）
      **声明**：本期严格执行…本简报仅供参考。 （加粗标签，12-04 午报实际写法）
    后者旧版认不出来，于是这段窗口说明被当成第十节正文渲染，页脚反而是模板默认文案。
    """
    tail = re.sub(r"(?:\s*\n\s*-{3,}\s*)+\s*$", "\n", md.rstrip())
    m = _DECL_ITALIC.search(tail)
    if m and "本简报" in m.group(1):
        return m.group(1).strip()
    m = _DECL_BOLD.search(tail)
    if m:
        return m.group(1).strip()
    return None


def strip_tail(md):
    """把文末声明整段从正文里摘掉（交给页脚渲染）。"""
    decl = tail_declaration(md)
    if not decl:
        return md
    idx = md.rfind(decl)
    if idx < 0:
        return md
    head = md[:idx].rstrip()
    head = re.sub(r"(?:\s*\n\s*-{3,}\s*)+\s*$", "", head)
    return head + "\n"


# ---------------------------------------------------------------- 解析
def parse_sections(md):
    """拆成 (标题四要素, 章节列表[(名称, 内容行)], 刊头提示块)。

    刊头提示块：h1 与首个 `## ` 之间的 `>` 引用行（补发说明／更正公告）。
    文末声明整段在这里摘掉，避免它被算进最后一节、渲染成一条新闻的尾巴。
    """
    md = strip_tail(md)

    lines = md.split("\n")
    h1 = ""
    sections = []
    cur_name, cur_lines = None, []
    notice_lines = []

    for ln in lines:
        if ln.startswith("# "):
            h1 = ln[2:].strip()
            continue
        if ln.startswith("## "):
            if cur_name is not None:
                sections.append((cur_name, cur_lines))
            cur_name, cur_lines = ln[3:].strip(), []
            continue
        if cur_name is not None:
            cur_lines.append(ln)
        else:
            s = ln.strip()
            if s.startswith(">"):
                t = s.lstrip(">").strip()
                if t:
                    notice_lines.append(t)
    if cur_name is not None:
        sections.append((cur_name, cur_lines))
    return h1, sections, notice_lines


def split_title(h1):
    """标题四要素：新闻早报　2026年11月23日　星期一　农历十月十五 → (刊名, 其余)"""
    parts = [p for p in re.split(r"[\s　]+", h1.strip()) if p]
    if len(parts) >= 3:
        return parts[0], "　".join(parts[1:])
    return h1, ""


def sec_name(name):
    """节名去掉「一、」前缀（h2 与目录都用它）。"""
    return re.sub(r"^[一二三四五六七八九十]+、", "", name).strip()


def count_items(sections):
    """条目数口径：凡列表行（- / * / 1.）且有内容即算一条。

    与 render_items 产出 `<div class="item">` 的条件一致，也与 selfcheck 7b 的
    成稿侧计数同口径，页面上的「本期 N 条」才不会是拍脑袋的数字。
    """
    return sum(1 for _nm, ls in sections for ln in ls if _RE_ITEM.match(ln))


# ---------------------------------------------------------------- 条目渲染
def render_items(lines, is_brief=False):
    """把一节的若干行渲染成条目。支持 - 开头、1. 开头、表格、纯段落。"""
    out = []
    buf = []
    i = 0
    n = len(lines)

    def flush_para():
        nonlocal buf
        if buf:
            txt = " ".join(x.strip() for x in buf if x.strip())
            if txt:
                out.append(f'<p class="item-b">{_inline(txt)}</p>')
            buf = []

    while i < n:
        ln = lines[i]
        s = ln.rstrip()

        if re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", s):
            flush_para()
            i += 1
            continue

        # 表格块：保留表头（v2.0 修复——旧版 head 算了却没用）
        if s.startswith("|"):
            flush_para()
            rows = []
            while i < n and lines[i].rstrip().startswith("|"):
                r = lines[i].strip().strip("|")
                cells = [c.strip() for c in r.split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                head = rows[0] if len(rows) > 1 else None
                body = rows[1:] if len(rows) > 1 else rows
                cols = len(head) if head else max(len(r) for r in body)
                cls = "tbl has-head" if head else "tbl"
                out.append(f'<div class="{cls}" style="--cols:{max(1, cols)}">')
                if head:
                    out.append('<div class="tbl-head">'
                               + "".join(f"<span>{_inline(c)}</span>" for c in head)
                               + "</div>")
                for r in body:
                    cells_html = []
                    for k, c in enumerate(r):
                        if not c:
                            continue
                        label = head[k] if head and k < len(head) else ""
                        cells_html.append(
                            '<div class="tbl-cell">'
                            + (f'<span class="tbl-k">{_inline(label)}</span>' if label else "")
                            + f'<span class="tbl-v">{_inline(c, market=True)}</span>'
                            + "</div>")
                    out.append('<div class="tbl-row">' + "".join(cells_html) + "</div>")
                out.append("</div>")
            continue

        # 列表项
        m = re.match(r"^(\s*)[-*]\s+(.*)$", s)
        m2 = re.match(r"^(\s*)(\d+)\.\s+(.*)$", s)
        if m or m2:
            flush_para()
            item_lines = [m.group(2)] if m else [m2.group(3)]
            i += 1
            while i < n:
                nxt = lines[i]
                if re.match(r"^\s*[-*]\s+", nxt) or re.match(r"^\s*\d+\.\s+", nxt) \
                   or nxt.startswith("## ") or nxt.startswith("# "):
                    break
                if re.match(r"^\s*-{3,}\s*$", nxt):
                    break
                # 表格块必须独立成块：不能被上一条新闻的续行吞掉。
                # （11-24 午报的行情表就是这样被吞进正文、整张表变成一行散文，
                #   旧版一直如此，只是没人对过页面。）
                if nxt.lstrip().startswith("|"):
                    break
                if re.match(r"^\s*\*[^*].*本简报.*\*\s*$", nxt):
                    break
                if not nxt.strip():
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and not re.match(r"^\s*[-*]\s+", lines[j]) \
                       and not re.match(r"^\s*\d+\.\s+", lines[j]) \
                       and not lines[j].startswith("## ") \
                       and not lines[j].lstrip().startswith("|") \
                       and not re.match(r"^\s*-{3,}\s*$", lines[j]) \
                       and not re.match(r"^\s*\*[^*].*本简报.*\*\s*$", lines[j]):
                        i = j
                        continue
                    break
                item_lines.append(nxt)
                i += 1

            raw = " ".join(x.strip() for x in item_lines if x.strip())
            hm = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", raw, flags=re.S)
            num = m2.group(2) if m2 else None
            if hm:
                head = hm.group(1).strip()
                rest = hm.group(2).strip()
                # 标题独立成块后，其后紧跟的标点不能留在正文段开头——否则
                # 页面会出现「，新增34家…」这类行首标点（2026-12-12 早报预览
                # 被读者指出）。旧版只剥冒号，漏了逗号/顿号/分号/句号。
                # 剥完若正文被吃空，则整段并回标题，避免出现空 <p>。
                stripped = re.sub(r"^[：:，,、；;。！？!?]+\s*", "", rest)
                if stripped:
                    rest = stripped
                else:
                    head, rest = (head + rest).strip(), ""
            else:
                head, rest = "", raw

            # 剥离尾部来源标注（括号配对，兼容来源里的 Markdown 链接自带 ASCII 括号）
            src = ""
            tail = rest.rstrip()
            if tail.endswith("）") or tail.endswith(")"):
                open_ch = "（" if tail.endswith("）") else "("
                close_ch = tail[-1]
                depth = 0
                start = -1
                for k in range(len(tail) - 1, -1, -1):
                    ch = tail[k]
                    if ch == close_ch or ch == ("）" if close_ch == ")" else ")"):
                        depth += 1
                    elif ch == open_ch or ch == ("（" if open_ch == "(" else "("):
                        depth -= 1
                        if depth == 0:
                            start = k
                            break
                if start > 0:
                    inner = tail[start + 1:-1]
                    if ("来源" in inner or "｜" in inner or "|" in inner
                            or "见报" in inner or "转自" in inner):
                        src = tail[start:].strip()
                        rest = tail[:start].strip()

            obs = ""
            om = re.search(r"\*\*(?:本报观察|机构观点)\*\*\s*[：:]?\s*(.+)$", rest, flags=re.S)
            if om:
                obs = om.group(1).strip()
                rest = rest[:om.start()].strip()

            prefix = ""
            if num and is_brief:
                prefix = f'<span class="num">{num}</span>'
            piece = []
            if head:
                piece.append(f'<div class="item-h">{prefix}{_inline(head)}</div>')
            elif prefix:
                piece.append(f'<div class="item-h">{prefix}</div>')
            if rest:
                piece.append(f'<p class="item-b">{_inline(rest)}</p>')
            if obs:
                label = "本报观察" if "本报观察" in raw else "机构观点"
                piece.append(f'<div class="obs"><b>{label}</b>　{_inline(obs)}</div>')
            if src:
                piece.append(_src_html(src))
            out.append('<div class="item">' + "".join(piece) + "</div>")
            continue

        buf.append(s)
        i += 1

    flush_para()
    return "\n".join(out)


# ---------------------------------------------------------------- 整页
def _meta_bits(h1):
    bits = []
    d = re.search(r"(\d{4}年\d{1,2}月\d{1,2}日)", h1)
    w = re.search(r"(星期[一二三四五六日])", h1)
    l = re.search(r"(农历[闰]?[一二三四五六七八九十冬腊]+月[初十廿卅][一二三四五六七八九十]?)", h1)
    if not l:
        l = re.search(r"(农历[^\s　]+)", h1)
    for x in (d, w, l):
        if x:
            bits.append(f"<span>{x.group(1)}</span>")
    return '<span class="dot">·</span>'.join(bits)


def _headline(sections):
    if not sections:
        return ""
    for ln in sections[0][1]:
        mm = re.match(r"^\s*(?:\d+\.|[-*])\s+\*\*(.+?)\*\*", ln.strip())
        if mm:
            return mm.group(1).strip().rstrip("。")
    return ""


def plain_chars(md):
    """粗略正文字数（去链接语法、强调符号、空白），用于估阅读时长。

    推送文案（push_card.py）与文章页刊头共用这一个口径，避免"页面说 56 条、
    推送说 49 条"这种自己跟自己打架的事。
    """
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    s = re.sub(r"\*\*|__|[*`>#|]", "", s)
    s = re.sub(r"https?://\S+", "", s)
    return len(re.sub(r"\s", "", s))


_plain_chars = plain_chars      # 兼容旧调用名


def convert(md, kicker=""):
    h1, sections, notice_lines = parse_sections(md)
    pub, main_title = split_title(h1)
    meta = _meta_bits(h1)

    headline = _headline(sections)
    display_headline = headline or main_title or pub

    total = count_items(sections)
    nsec = len(sections)
    mins = max(1, round(_plain_chars(md) / 600))
    stats_text = f"{total} 条 · {nsec} 节 · 约 {mins} 分钟"
    stats_html = "".join([
        f'<span class="pill">本期 {total} 条</span>',
        f'<span class="pill">{nsec} 节</span>',
        f'<span class="pill">约 {mins} 分钟读完</span>',
    ])

    notice = ""
    if notice_lines:
        inner = "".join(f"<p>{_inline(t)}</p>" for t in notice_lines)
        notice = f'<div class="notice">{inner}</div>'

    body_parts, toc_items = [], []
    for idx, (name, ls) in enumerate(sections):
        nm = sec_name(name)
        is_brief = "速览" in nm
        inner = render_items(ls, is_brief=is_brief)
        # h2 必须是纯文本、无属性：selfcheck 7b 靠 <h2>(.*?)</h2> 分节对账
        body_parts.append(f'<section id="s{idx}"><h2>{html.escape(nm)}</h2>{inner}</section>')
        toc_items.append(
            f'<li><a href="#s{idx}"><span class="dr-n">{idx + 1}</span>'
            f'<span>{html.escape(nm)}</span></a></li>')

    decl = tail_declaration(md)
    footer = _inline(decl) if decl else "本简报由 WorkBuddy 编辑部编制，仅供参考，不构成投资建议。"

    import datetime as _dt
    gen = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    desc = (display_headline + "｜" + stats_text)[:120]

    return _fill(TEMPLATE, {
        "LIGHT": LIGHT_VARS,
        "DARK": DARK_VARS,
        "title": html.escape(h1 or "新闻简报"),
        "desc": html.escape(desc, quote=True),
        "og_title": html.escape(f"{pub}｜{display_headline}", quote=True),
        "favicon": FAVICON,
        "kicker": html.escape(kicker if kicker else (pub or "新闻简报")),
        "headline": html.escape(display_headline, quote=True),
        "count": str(total),
        "stats_text": html.escape(stats_text, quote=True),
        "stats_html": stats_html,
        "meta": meta,
        "notice": notice,
        "body": "\n".join(body_parts),
        "footer": footer,
        "toc_items": "".join(toc_items),
        "first_sec": html.escape(sec_name(sections[0][0])) if sections else "",
        "gen": gen,
    })


def slug_for(src):
    """成稿文件名 → URL 友好的 ASCII slug。

    新闻早报_2026-11-23.md → morning-2026-11-23.html
    新闻午报_2026-11-20.md → noon-2026-11-20.html
    新闻晚报_2026-11-22.md → evening-2026-11-22.html
    """
    base = os.path.splitext(os.path.basename(src))[0]
    kind = "brief"
    if "早报" in base:
        kind = "morning"
    elif "午报" in base:
        kind = "noon"
    elif "晚报" in base:
        kind = "evening"
    d = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", base)
    if d:
        return f"{kind}-{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}.html"
    dm = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", base)
    if dm:
        return f"{kind}-{dm.group(1)}-{int(dm.group(2)):02d}-{int(dm.group(3)):02d}.html"
    return re.sub(r"[^\w\-.]", "-", base) + ".html"


# ---------------------------------------------------------------- 目录页
INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>WorkBuddy 新闻简报 · 往期</title>
<meta name="description" content="WorkBuddy 编辑部新闻简报往期目录：早报 08:00、午报 12:30、晚报 21:00。">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme:light)">
<meta name="theme-color" content="#111315" media="(prefers-color-scheme:dark)">
<link rel="icon" href="data:image/svg+xml,{{favicon}}">
<style>
:root{{{LIGHT}}}
html[data-theme="dark"]{{{DARK}}}
@media (prefers-color-scheme:dark){ html:not([data-theme="light"]){{{DARK}}} }
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--soft);color:var(--ink);
  font:16px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  padding:0 0 60px;-webkit-font-smoothing:antialiased}
.wrap{max-width:720px;margin:0 auto;padding:0 16px}
.top{padding:34px 0 18px}
h1{font-size:24px;margin:0 0 6px;letter-spacing:-.3px}
.sub{color:var(--ink3);font-size:13px}
.tabs{display:flex;gap:8px;margin:18px 0 12px;flex-wrap:wrap}
.tab{appearance:none;border:1px solid var(--line);background:var(--card);color:var(--ink2);
  font:inherit;font-size:13px;padding:6px 13px;border-radius:999px;cursor:pointer}
.tab.on{background:var(--accent);border-color:var(--accent);color:#fff}
.search{width:100%;appearance:none;border:1px solid var(--line);background:var(--card);color:var(--ink);
  font:inherit;font-size:15px;padding:11px 14px;border-radius:10px;margin-bottom:14px;outline:none}
.search:focus{border-color:var(--accent)}
.row{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:15px 17px;margin-bottom:10px;text-decoration:none;color:inherit;box-shadow:var(--shadow)}
.row:active{opacity:.85}
.rh{display:flex;align-items:center;gap:8px;margin-bottom:7px}
.k{font-size:11px;color:var(--accent);letter-spacing:1.5px;font-weight:700;
  background:var(--accent-soft);border-radius:5px;padding:2px 7px}
.d{font-size:12.5px;color:var(--ink3)}
.n{margin-left:auto;font-size:12px;color:var(--ink3)}
.t{font-size:15.5px;font-weight:600;line-height:1.55;color:var(--ink)}
.empty{color:var(--ink3);font-size:14px;text-align:center;padding:36px 0}
.foot{margin-top:22px;text-align:center;font-size:12px;color:var(--ink3)}
.themebtn{position:fixed;right:16px;bottom:22px;width:42px;height:42px;border-radius:50%;
  border:1px solid var(--line);background:var(--card);color:var(--ink2);font-size:15px;
  box-shadow:var(--shadow);cursor:pointer}
</style></head><body><div class="wrap">
<div class="top">
  <h1>WorkBuddy 新闻简报</h1>
  <div class="sub">早报 08:00　午报 12:30　晚报 21:00　·　共 {{total}} 期</div>
</div>
<div class="tabs">
  <button class="tab on" data-k="all" type="button">全部</button>
  <button class="tab" data-k="morning" type="button">早报</button>
  <button class="tab" data-k="noon" type="button">午报</button>
  <button class="tab" data-k="evening" type="button">晚报</button>
</div>
<input class="search" id="q" type="search" placeholder="搜索日期或标题关键词…" autocomplete="off">
<div id="list">{{rows}}</div>
<div class="empty" id="empty" hidden>没有匹配的期次</div>
<div class="foot">WorkBuddy 编辑部</div>
</div>
<button class="themebtn" id="btnTheme" type="button" aria-label="切换深浅主题">主</button>
<script>
(function(){
  var D=document, root=D.documentElement, K='wb_brief_theme';
  try{var th=localStorage.getItem(K); if(th==='dark'||th==='light')root.setAttribute('data-theme',th);}catch(e){}
  var bt=D.getElementById('btnTheme');
  if(bt)bt.addEventListener('click',function(){
    var cur=root.getAttribute('data-theme');
    if(!cur)cur=(window.matchMedia&&window.matchMedia('(prefers-color-scheme:dark)').matches)?'dark':'light';
    var nx=(cur==='dark')?'light':'dark';
    root.setAttribute('data-theme',nx);
    try{localStorage.setItem(K,nx);}catch(e){}
  });
  var q=D.getElementById('q'), rows=[].slice.call(D.querySelectorAll('.row'));
  var empty=D.getElementById('empty'), kind='all';
  function apply(){
    var kw=(q&&q.value||'').trim().toLowerCase(), n=0;
    for(var i=0;i<rows.length;i++){
      var r=rows[i];
      var okK=(kind==='all')||(r.getAttribute('data-kind')===kind);
      var okQ=!kw||(r.getAttribute('data-search')||'').indexOf(kw)>=0;
      var show=okK&&okQ;
      r.hidden=!show; if(show)n++;
    }
    if(empty)empty.hidden=(n>0);
  }
  if(q)q.addEventListener('input',apply);
  var tabs=D.querySelectorAll('.tab');
  for(var i=0;i<tabs.length;i++){
    tabs[i].addEventListener('click',function(){
      kind=this.getAttribute('data-k');
      for(var j=0;j<tabs.length;j++)tabs[j].classList.toggle('on',tabs[j]===this);
      apply();
    });
  }
  apply();
})();
</script>
</body></html>
"""


def build_index(outdir, entries):
    """生成目录页：列出已发布的所有期，支持按刊别筛选与关键词搜索。"""
    rows = []
    for e in sorted(entries, key=lambda x: (x["date"], x["kind"]), reverse=True):
        kind = {1: "morning", 2: "noon", 3: "evening"}.get(e.get("kind"), "brief")
        search = " ".join([e.get("pub", ""), e.get("date", ""), e.get("week", ""),
                           e.get("title", ""), e.get("stats", "")]).lower()
        cnt = e.get("count") or ""
        rows.append(
            f'<a class="row" href="{html.escape(e["file"])}" data-kind="{kind}" '
            f'data-search="{html.escape(search, quote=True)}">'
            f'<div class="rh"><span class="k">{html.escape(e["pub"])}</span>'
            f'<span class="d">{html.escape(e["date"])}　{html.escape(e["week"])}</span>'
            + (f'<span class="n">{html.escape(cnt)} 条</span>' if cnt else "")
            + f'</div><div class="t">{html.escape(e["title"])}</div></a>'
        )
    return _fill(INDEX_TEMPLATE, {
        "LIGHT": LIGHT_VARS,
        "DARK": DARK_VARS,
        "favicon": FAVICON,
        "total": str(len(entries)),
        "rows": "".join(rows) if rows else "",
    })


def scan_entries(outdir):
    """扫描已生成的文章页，提取目录页所需字段。"""
    entries = []
    for fn in os.listdir(outdir):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        p = os.path.join(outdir, fn)
        try:
            with open(p, encoding="utf-8") as f:
                txt = f.read()
        except Exception:
            continue
        m = re.search(r"<title>(.*?)</title>", txt, re.S)
        title_raw = html.unescape(m.group(1)).strip() if m else fn
        parts = [x for x in re.split(r"[\s　]+", title_raw) if x]
        pub = parts[0] if parts else "简报"
        date = parts[1] if len(parts) > 1 else ""
        week = parts[2] if len(parts) > 2 else ""
        dm = re.search(r'<header[^>]*data-headline="([^"]*)"', txt, re.S)
        hm = re.search(r"<h1>(.*?)</h1>", txt, re.S)
        if dm:
            head = html.unescape(dm.group(1)).strip()
        elif hm:
            head = html.unescape(re.sub(r"<[^>]+>", "", hm.group(1))).strip()
        else:
            head = ""
        cm = re.search(r'<header[^>]*data-count="(\d+)"', txt)
        sm = re.search(r'<header[^>]*data-stats="([^"]*)"', txt)
        kind = 1 if "早报" in pub else (2 if "午报" in pub else 3)
        entries.append({"file": fn, "pub": pub, "date": date, "week": week,
                        "title": head, "kind": kind,
                        "count": cm.group(1) if cm else "",
                        "stats": html.unescape(sm.group(1)) if sm else ""})
    return entries


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    src = out = outdir = kicker = None
    do_index = "--index" in args
    for i, a in enumerate(args):
        if a in ("-o", "--output") and i + 1 < len(args):
            out = args[i + 1]
        elif a == "--dir" and i + 1 < len(args):
            outdir = args[i + 1]
        elif a == "--kicker" and i + 1 < len(args):
            kicker = args[i + 1]
        elif not a.startswith("-") and a not in (out, outdir, kicker):
            src = a
    if not src or not os.path.isfile(src):
        print("需要存在的成稿路径")
        return 2

    with open(src, encoding="utf-8") as f:
        md = f.read()

    if outdir:
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, slug_for(src))
    if not out:
        out = os.path.splitext(src)[0] + ".html"

    html_doc = convert(md, kicker=kicker)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_doc)

    kb = len(html_doc.encode("utf-8")) / 1024
    print(f"render_article.py {VERSION}　已生成：{out}（{kb:.1f} KB）")

    if do_index and outdir:
        entries = scan_entries(outdir)
        idx = build_index(outdir, entries)
        with open(os.path.join(outdir, "index.html"), "w", encoding="utf-8") as f:
            f.write(idx)
        print(f"  目录页已更新：{os.path.join(outdir, 'index.html')}（{len(entries)} 期）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
