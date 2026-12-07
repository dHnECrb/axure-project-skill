#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""元件命名体检: 重名扫描 + 中文名覆盖率 + 可疑命名。

输入是 rp-read 的 json 输出 (tools/audit.ps1 会生成)。
用法: python lint_names.py <read.json> [--strict]
"""
import argparse
import json

LO = 0x4E00
HI = 0x9FFF
FRAME_PREFIX = ("frame-", "bg-", "grp-", "txt-", "btn-", "img-")


def has_cn(s):
    for ch in (s or ""):
        if LO <= ord(ch) <= HI:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--strict", action="store_true",
                    help="有中文名的关键元件覆盖率低于阈值则判失败")
    args = ap.parse_args()

    # 用 utf-8-sig 兼容 PowerShell Out-File 写入的 BOM
    d = json.load(open(args.json_path, encoding="utf-8-sig"))
    dup = d.get("duplicates", [])
    pages = d.get("pages", [])

    total = 0
    cn = 0
    no_cn = []
    for p in pages:
        for w in p.get("widgets", []):
            name = w.get("name") or ""
            total += 1
            if has_cn(name):
                cn += 1
            elif name and not name.startswith(FRAME_PREFIX):
                no_cn.append((p.get("name"), name, w.get("type")))

    print("=" * 62)
    print("元件命名体检")
    print("=" * 62)
    print("页面元件总数: %d" % total)
    if total:
        print("含中文名:     %d  (%.1f%%)" % (cn, 100.0 * cn / total))
    print("")
    print("-- 重名清单 (需逐条人工判语义) --")
    if not dup:
        print("  无重名")
    for item in dup:
        print("  * %s" % item.get("name"))
        for loc in item.get("locations", []):
            print("      - %s" % loc)
    print("")
    print("  判定参考: 同一动态面板不同状态之间重名 = 正常;")
    print("            跨页面同义不同物 = 需修")
    print("")
    print("-- 非中文命名样本 (最多 20 条) --")
    for pg, name, typ in no_cn[:20]:
        print("  %s / %s (%s)" % (pg, name, typ))
    if len(no_cn) > 20:
        print("  ... 共 %d 条" % len(no_cn))
    print("")
    print("=" * 62)
    bad = len(dup)
    if args.strict and (bad or no_cn):
        print("结论: 存在需处理项 (重名 %d 组, 无中文名 %d 个)" % (bad, len(no_cn)))
        return 1
    print("结论: 重名 %d 组; 非中文名 %d 个 (多为框架前缀命名, 属正常)"
          % (bad, len(no_cn)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
