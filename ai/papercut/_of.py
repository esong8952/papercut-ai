# -*- coding: utf-8 -*-
"""OrnamentForge 源码路径引导（唯一出处，extract/pipeline/测试 conftest 共用）。

OF 是外部仓库依赖（不在 PyPI）：默认指向本机 checkout，可用环境变量
ORNAMENTFORGE_SRC 覆盖。缺失时运行时导入会报错；测试侧由各依赖模块
pytest.importorskip 守卫，优雅 skip 而非 collection error。
"""
import os
import sys

OF_SRC = os.environ.get(
    "ORNAMENTFORGE_SRC",
    r"D:\des\临时\ref-repos\OrnamentForge\scripts\runtime\src",
)


def ensure_of():
    """把 OF 源码路径加入 sys.path（幂等）。只引导路径，导入是否可用由调用方判断。"""
    if OF_SRC not in sys.path:
        sys.path.insert(0, OF_SRC)