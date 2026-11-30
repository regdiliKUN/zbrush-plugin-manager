# -*- coding: utf-8 -*-
"""ZBrush 插件目录布局回归测试（不碰真实 %APPDATA%）

覆盖 2026.2 之后用户反馈「插件管理器里一个插件都不显示」的几种布局：
  A 默认安装名带空格：C:\\Program Files\\Maxon ZBrush 2026 → 用户目录 "Maxon ZBrush 2026_<哈希>"
  B 安装名 "ZBrush 2026.2.1"
  C 2026.2 安装目录里又出现 ZStartup（会走旧版布局分支）
  D 用户目录里没有 installpath.txt
  E 旧版 2025 布局（安装目录 ZStartup\\ZPlugs64）不能被改坏

用法: python tools/repro_2026_layout.py
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import zbpm_core as core  # noqa: E402

FAILED = []


def build(tmp, install_name, appdata_name, installpath=True, zstartup_in_install=False,
          plugin_in_appdata=True, builtin_in_zdata=True, legacy=False):
    root = os.path.join(tmp, "prog", install_name)
    os.makedirs(root, exist_ok=True)
    open(os.path.join(root, "ZBrush.exe"), "wb").close()
    if legacy:
        zp = os.path.join(root, "ZStartup", "ZPlugs64")
        os.makedirs(zp, exist_ok=True)
        open(os.path.join(zp, "GoZ.zsc"), "w").write("// official")
        open(os.path.join(zp, "FragClean.zsc"), "w").write("// third party")
    else:
        os.makedirs(os.path.join(root, "ZData", "ZPlugs64"), exist_ok=True)
        if builtin_in_zdata:
            open(os.path.join(root, "ZData", "ZPlugs64", "GoZ.zsc"), "w").write("// official")
    if zstartup_in_install:
        os.makedirs(os.path.join(root, "ZStartup", "ZPlugs64"), exist_ok=True)

    ud = os.path.join(tmp, "appdata", "Maxon", appdata_name)
    up = os.path.join(ud, "ZStartup", "ZPlugs64")
    os.makedirs(up, exist_ok=True)
    if installpath:
        with open(os.path.join(ud, "installpath.txt"), "w", encoding="utf-8") as f:
            f.write(root)
    if plugin_in_appdata:
        open(os.path.join(up, "FragClean.zsc"), "w").write("// third party")
    return root, ud


def check(title, root, expect_plugins):
    inst = core.Install(root)
    got = sorted(p.main for p in inst.scan())
    ok = sorted(expect_plugins) == got
    print(("  PASS  " if ok else "  FAIL  ") + title)
    print("        用户目录:", inst.user_base)
    print("        扫到:", got)
    if not ok:
        FAILED.append(title)
        print("        期望:", sorted(expect_plugins))


def scenario(title, install_name, appdata_name, expect, **kw):
    tmp = tempfile.mkdtemp(prefix="zbpm_case_")
    old = os.environ.get("APPDATA")
    os.environ["APPDATA"] = os.path.join(tmp, "appdata")
    try:
        root, _ = build(tmp, install_name, appdata_name, **kw)
        check(title, root, expect)
    finally:
        if old is not None:
            os.environ["APPDATA"] = old
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    print("ZBrush 插件目录布局回归测试")
    scenario("A 默认安装名带空格 Maxon ZBrush 2026", "Maxon ZBrush 2026", "Maxon ZBrush 2026_9F8E7D6C",
             ["FragClean.zsc", "GoZ.zsc"])
    scenario("B 安装名 ZBrush 2026.2.1", "ZBrush 2026.2.1", "ZBrush 2026.2.1_AB12CD34",
             ["FragClean.zsc", "GoZ.zsc"])
    scenario("C 安装目录里又有 ZStartup", "zb2026.2.1", "zb2026.2.1_11223344",
             ["FragClean.zsc"], zstartup_in_install=True, builtin_in_zdata=False)
    scenario("D 用户目录里没有 installpath.txt", "zb2026.2.1", "zb2026.2.1_55667788",
             ["FragClean.zsc"], installpath=False, zstartup_in_install=True, builtin_in_zdata=False)
    scenario("E 旧版 2025 布局（安装目录 ZStartup\\ZPlugs64）", "Zbrush2025.0.1", "Zbrush2025.0.1_831AA97E",
             ["FragClean.zsc", "GoZ.zsc"], legacy=True, plugin_in_appdata=False)
    print()
    print("全部通过" if not FAILED else f"{len(FAILED)} 个场景失败: {FAILED}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
