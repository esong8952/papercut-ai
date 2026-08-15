# -*- coding: utf-8 -*-
"""
noto-serif-sc 分片就地子集化（供 make_deploy.py 调用）。

fontsource 把可变字体切成 100+ 个 unicode-range 分片，每个分片约 70KB。
浏览器只按页面实际字符按需拉取，但千问办公要的是整个 zip，分片全在包里
就是死重。这里按「分片的 unicode-range ∩ 全站字符集」逐片裁剪，
原地覆盖、文件名不变——CSS 一个字都不用改，浏览器行为与线上一致。
（曾试过 fontTools.merge 合并成单文件，可变字体的 VarStore 合并不支持，放弃。）
"""
import re
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont


def parse_ranges(css_text: str, name: str) -> set:
    """取某个分片在 CSS 里声明的 unicode-range 码位集合"""
    m = re.search(
        r"url\(/assets/" + re.escape(name) + r"\)[^}]*?unicode-range:([^}]+)\}",
        css_text,
    )
    if not m:
        return set()
    codes = set()
    for part in m.group(1).split(","):
        part = part.strip()
        if not part.upper().startswith("U+"):
            continue
        body = part[2:]
        if "?" in body:  # 通配段如 U+4E??：无法精确展开，保守视为需要
            return None  # type: ignore[return-value]
        if "-" in body:
            a, b = body.split("-", 1)
            codes.update(range(int(a, 16), int(b, 16) + 1))
        else:
            codes.add(int(body, 16))
    return codes


def _subset_inplace(path: Path, chars: set) -> int:
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_glyph = True
    opts.notdef_outline = True
    sub = Subsetter(options=opts)
    sub.populate(unicodes=chars)
    font = TTFont(path)
    sub.subset(font)
    font.save(path)
    font.close()
    return path.stat().st_size


def subset_slices(assets_dir: Path, css_text: str, chars: set) -> tuple:
    """
    对 assets_dir 里所有 noto-serif-sc-* 分片就地裁剪。
    返回 (处理片数, 裁剪前字节, 裁剪后字节)。与字符集无交集的分片由调用方删除。
    """
    n = before = after = 0
    for f in sorted(assets_dir.glob("noto-serif-sc-*.woff2")):
        rng = parse_ranges(css_text, f.name)
        if rng is None:  # 通配段，保守不动
            continue
        hit = rng & chars
        if not hit:
            continue
        before += f.stat().st_size
        after += _subset_inplace(f, hit)
        n += 1
    return n, before, after
