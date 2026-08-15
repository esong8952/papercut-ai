# -*- coding: utf-8 -*-
"""
为千问办公（QwenWork Pages）打包 yqkz-next 发布包 deploy.zip。

为什么不能整目录直接压：
  dist/assets 里 noto-serif-sc 被 fontsource 切成 100+ 个 unicode-range
  分片，浏览器只按页面实际字符按需拉取，但 zip 里它们全是死重。
  这里先按全站文案字符集裁掉永远用不到的分片（含站点用不到的
  西里尔/越南语子集），再对保留分片逐个就地子集化（见 subset_font.py，
  文件名不变、CSS 零改动）。缺字时 font-display:swap 回退系统衬线体，页面不破。

用法：先在 yqkz-next 里跑 npm run build，再运行本脚本，产出 deploy.zip。
依赖：fonttools + brotli（pip install fonttools brotli）；缺失时降级为裁剪不子集。
"""
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
NEXT = ROOT / "yqkz-next"
DIST = NEXT / "dist"
STORY = ROOT.parent / "故事页"
OUT = ROOT / "deploy.zip"

# 全站可能出现汉字的源文件：只有这些文件里的字符会触发字体分片加载
# （含 src/data/*.json 作品库数据、三语 locales 与故事页文案，字符集以它们为准）
TEXT_GLOBS = ["src/**/*.vue", "src/**/*.ts", "src/**/*.json", "index.html"]
STORY_GLOBS = ["*.html"]

# 站点只有 zh-CN / en / ja 三语，这些子集的字符永远不会出现在页面上，
# 浏览器不会请求对应分片，直接裁掉
DROP_SUBSETS = ("cyrillic", "vietnamese")


def collect_chars() -> set:
    chars = set()
    for pat in TEXT_GLOBS:
        for f in NEXT.glob(pat):
            try:
                chars |= set(f.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, OSError):
                pass
    # 故事页用系统衬线体，本身不依赖分片；但把它的文案并入字符集，
    # 主站将来内嵌/链接时字体依然齐全
    if STORY.exists():
        for pat in STORY_GLOBS:
            for f in STORY.glob(pat):
                try:
                    chars |= set(f.read_text(encoding="utf-8"))
                except (UnicodeDecodeError, OSError):
                    pass
    # 兜底：浏览器会先拉 latin 基础分片；CJK 标点也普遍会用到
    chars |= set("。、，：；？！“”‘’（）—…·")
    return chars


def main():
    if not DIST.exists():
        raise SystemExit("[中止] 未找到 dist/，请先在 yqkz-next 里跑 npm run build")

    css_files = list((DIST / "assets").glob("index-*.css"))
    if not css_files:
        raise SystemExit("[中止] dist/assets 里没有 index-*.css，构建产物异常")
    css_text = "".join(f.read_text(encoding="utf-8") for f in css_files)

    chars = collect_chars()
    # parse_ranges 返回的是码位 int，交集运算须同型，先统一转成码位集
    char_codes = {ord(c) for c in chars}
    print(f"全站字符集：{len(char_codes)} 个码位")

    try:
        from subset_font import parse_ranges, subset_slices
        have_ft = True
    except ImportError:
        have_ft = False
        print("[提示] fonttools 不可用，跳过子集化，只做分片裁剪")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "site"
        shutil.copytree(DIST, work)
        assets = work / "assets"

        # 零、故事页（独立 HTML，自包含）整目录并入，发布后访问 /story/
        if STORY.exists():
            shutil.copytree(STORY, work / "story",
                            ignore=shutil.ignore_patterns("*.bak", "__pycache__"))
        else:
            print("[提示] 未找到 故事页/，包内不含叙事页")

        # 一、站点用不到的子集整段删（浏览器永远不会请求）
        dropped = 0
        for f in list(assets.glob("*.woff2")):
            if any(s in f.name for s in DROP_SUBSETS):
                f.unlink()
                dropped += 1

        # 二、与全站字符集无交集的分片删掉
        css_files = list(assets.glob("index-*.css"))
        css_text = "".join(f.read_text(encoding="utf-8") for f in css_files)
        removed = 0
        for f in list(assets.glob("noto-serif-sc-*.woff2")):
            rng = parse_ranges(css_text, f.name) if have_ft else None
            if rng is not None and not (rng & char_codes):
                f.unlink()
                removed += 1

        # 三、保留的分片就地裁剪（文件名不变，CSS 零改动）
        if have_ft:
            n, before, after = subset_slices(assets, css_text, char_codes)
            print(f"字体：整段删 {dropped + removed} 片；"
                  f"子集化 {n} 片（{before / 1048576:.1f} MB → {after / 1048576:.2f} MB）")
        else:
            print(f"字体：整段删 {dropped + removed} 片（未子集化）")

        if OUT.exists():
            OUT.unlink()
        total = count = 0
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(work.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(work).as_posix())
                    total += f.stat().st_size
                    count += 1

    print(f"发布包就绪：{OUT}（{count} 个文件，"
          f"原始 {total / 1048576:.1f} MB → 压缩 {OUT.stat().st_size / 1048576:.2f} MB）")
    print("把 deploy.zip 拖进千问办公对话框即可发布新版本。")


if __name__ == "__main__":
    main()
