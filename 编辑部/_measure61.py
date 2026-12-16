# -*- coding: utf-8 -*-
"""措施61 判据实测：同一链接被 >=4 正文条目共用 且 跨 >=3 个章节 -> B。
纯结构判据，不看标题词表，补 6f 在取不到标题时的盲区。
全量扫描归档，看命中分布与误报。"""
import os, re, glob

BASE = os.path.dirname(os.path.abspath(__file__))
ARC = os.path.join(BASE, "05_归档")
SEC = re.compile(r"^##\s+[一二三四五六七八九十]+、", re.M)


def cross_section_share(body, min_entries=4, min_sections=3):
    """返回 [(url, 条目数, 节数, 章节列表, 样例)]。速览节跳过。"""
    secs = list(SEC.finditer(body))
    if len(secs) < 2:
        return []
    nonskim = body[secs[1].start():]
    # 逐行带节号
    url_secs = {}
    url_samples = {}
    cur = secs[1].group(0)
    for line in nonskim.split("\n"):
        m = SEC.match(line)
        if m:
            cur = m.group(0)
            continue
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        urls = set(u.rstrip("。，、；") for u in
                   re.findall(r"\((https?://[^)\s]+)\)", line))
        if not urls:
            continue
        s = re.sub(r"\((https?://[^)\s]+)\)", "", line)
        s = re.sub(r"\*+", "", s).lstrip("- ").strip()
        sample = re.sub(r"^\d+\.\s*", "", s)[:30]
        for u in urls:
            url_secs.setdefault(u, set()).add(cur)
            url_samples.setdefault(u, []).append(sample)
    out = []
    for u, ss in url_secs.items():
        n = len(url_samples[u])
        if n >= min_entries and len(ss) >= min_sections:
            out.append((u, n, len(ss), sorted(ss), url_samples[u][:5]))
    return out


if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(ARC, "**", "新闻*报_2026-*.md"), recursive=True))
    print("归档文件数:", len(files))
    total_hits = 0
    per_file = {}
    for f in files:
        body = open(f, encoding="utf-8", errors="replace").read()
        hits = cross_section_share(body)
        if hits:
            total_hits += len(hits)
            name = os.path.basename(f)
            per_file[name] = hits
    print("命中文件数:", len(per_file), " 命中链接总数:", total_hits)
    for name, hits in sorted(per_file.items()):
        for u, n, ns, secs, samples in hits:
            print(f"\n{name} | {n}条/{ns}节 | {u[:70]}")
            print("   节:", " ".join(secs))
            print("   样:", " / ".join(samples))
