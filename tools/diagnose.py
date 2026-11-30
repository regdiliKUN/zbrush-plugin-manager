# -*- coding: utf-8 -*-
"""插件管理器现场诊断：把 ZBrush 的安装/用户目录/插件分布打印出来，方便远程排查。

用法：
    python tools/diagnose.py                # 自动找所有 ZBrush
    python tools/diagnose.py "D:\\zb2026.2.1"

把输出整段贴给作者即可。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import zbpm_core as core  # noqa: E402


def dump_dir(path, indent="    "):
    if not os.path.isdir(path):
        print(indent + "(不存在) " + path)
        return
    try:
        names = sorted(os.listdir(path))
    except OSError as ex:
        print(indent + "(读不了) %s  %s" % (path, ex))
        return
    print(indent + path)
    for n in names[:60]:
        p = os.path.join(path, n)
        mark = "/" if os.path.isdir(p) else ""
        print(indent + "  " + n + mark)
    if len(names) > 60:
        print(indent + "  ... 共 %d 项" % len(names))


def main():
    print("=" * 78)
    print("ZBrush 插件管理器 · 现场诊断")
    print("APPDATA     :", os.environ.get("APPDATA"))
    print("PUBLIC      :", os.environ.get("PUBLIC"))
    print("=" * 78)

    print("\n[1] %APPDATA%\\Maxon 下的用户目录")
    uds = core.maxon_user_dirs()
    if not uds:
        print("  (一个都没有)")
    for d, ip in uds:
        print("  -", d)
        print("      installpath.txt =", repr(ip))
        zp = os.path.join(d, "ZStartup", "ZPlugs64")
        print("      ZStartup\\ZPlugs64:", "存在" if os.path.isdir(zp) else "不存在",
              "| 插件数", len(core.group_files(zp)[0]))

    roots = []
    for a in sys.argv[1:]:
        roots += core.find_roots(a)
    if not roots:
        roots = core.auto_discover()
    print("\n[2] 找到的 ZBrush 安装：", roots or "(无)")

    for root in roots:
        inst = core.Install(root)
        print("\n" + "-" * 78)
        print("安装目录 :", inst.root)
        print("版本     :", inst.version, "| year", inst.year)
        print("用户目录 :", inst.user_base or "(没找到)")
        print("警告     :", inst.warn or "-")
        print("扫描位置 :")
        for l in inst.locations:
            print("  - %-22s %s" % (l.label, l.enabled_dir),
                  "存在" if os.path.isdir(l.enabled_dir) else "不存在")
        plugins = inst.scan()
        print("插件数   :", len(plugins))
        for p in plugins[:40]:
            print("   *", p.main, "|", p.loc.label, "|", "启用" if p.enabled else "禁用")
        print("目录内容 :")
        dump_dir(os.path.join(inst.root, "ZStartup"))
        dump_dir(os.path.join(inst.root, "ZData", "ZPlugs64"))

    print("\n" + "=" * 78)
    print("诊断结束，把上面的内容整段贴给作者。")


if __name__ == "__main__":
    main()
