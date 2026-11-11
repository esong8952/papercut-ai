# -*- coding: utf-8 -*-
"""pytest 全局引导：把 OrnamentForge 源码路径加入 sys.path（与 ai/papercut/_of.py 共用）。

OF 缺失时这里不报错：依赖 OF 的测试模块各自用 pytest.importorskip 守卫，
优雅 skip 而非 collection error；纯单元测试（test_units）不受影响。
"""
from ai.papercut._of import ensure_of

ensure_of()
