#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""页面可达性校验: 检查每个页面是否有入口, 以及是否有失效跳转。

输入是 rp-read 的 json 输出。
用法: python verify_reachability.py <read.json>
退出码 0 表示通过, 1 表示存在孤立页或失效跳转。

说明: 链接目标从交互描述文字里解析, 例如: 打开页面「剧本解析」（当前窗口）
"""
import argparse
import json

L_OPEN = "「"
L_CLOSE = "」"


def parse_link(human):
    if not human:
        return None
    i = human.find(L_OPEN)
    j = human.find(L_CLOSE)
    if i < 0 or j < 0 or j <= i:
        return None
    return human[i + 1:j]


def collect_links(pages):
    graph = {}
    detail = []
    for p in pages:
        src = p.get("name") or ""
        targets = graph.setdefault(src, set())
        for w in p.get("widgets", []):
            for it in (w.get("interactions") or []):
                for c in it.get("cases", []):
                    for a in c.get("actions", []):
                        if a.get("type") != "link":
                            continue
                        tgt = parse_link(a.get("human"))
                        if not tgt:
                            continue
                        targets.add(tgt)
                        detail.append((src, tgt, w.get("name") or ""))
    return graph, detail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    args = ap.parse_args()

    d = json.load(open(args.json_path, encoding="utf-8-sig"))
    pages = d.get("pages", [])
    page_names = [p.get("name") or "" for p in pages]
    graph, detail = collect_links(pages)

    incoming = {}
    for src, tgt, widget in detail:
        incoming.setdefault(tgt, []).append((src, widget))

    print("=" * 62)
    print("页面可达性校验")
    print("=" * 62)
    print("页面总数: %d   跳转总数: %d" % (len(page_names), len(detail)))
    print("")
    print("-- 各页入口 (入边) --")
    orphans = []
    for name in page_names:
        srcs = incoming.get(name, [])
        if not srcs:
            orphans.append(name)
            print("  [无入口] %s" % name)
        else:
            uniq = sorted(set(s for s, _ in srcs))
            print("  [ OK ] %-12s <- %s" % (name, ", ".join(uniq)))
    print("")
    print("-- 各页出口 (出边) --")
    dead = []
    for name in page_names:
        tgts = sorted(graph.get(name, []))
        if not tgts:
            print("  [无出口] %s" % name)
        for t in tgts:
            if t not in page_names:
                dead.append((name, t))
                print("  [失效跳转] %s -> %s (目标页不存在)" % (name, t))
    if not dead:
        print("  无失效跳转")
    print("")
    print("=" * 62)
    bad = len(orphans) + len(dead)
    if bad:
        print("结论: 未通过 - 无入口页 %d 个, 失效跳转 %d 个"
              % (len(orphans), len(dead)))
        return 1
    print("结论: 通过 - 所有页面均有入口, 0 个失效跳转")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
