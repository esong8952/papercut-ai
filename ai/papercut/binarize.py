# -*- coding: utf-8 -*-
"""刻纸颜色二值化：PIL 载入（中文路径安全）+ 彩度阈值提取红纸前景。"""
import numpy as np
import cv2
from PIL import Image

CHROMA_THR = 30  # 彩度阈值（max-min），extract 的 provenance 亦引用此常量


def load_rgb(path, work=2048):
    rgb = np.array(Image.open(path).convert("RGB"))
    h, w = rgb.shape[:2]
    sc = work / max(h, w)
    if sc < 1:
        rgb = cv2.resize(rgb, (int(w*sc), int(h*sc)), interpolation=cv2.INTER_AREA)
    return rgb


def paper_mask(rgb, chroma_thr=CHROMA_THR):
    mx = rgb.max(2).astype(int); mn = rgb.min(2).astype(int)
    paper = (((mx-mn) > chroma_thr) & (mx < 250)).astype(np.uint8)
    paper = cv2.morphologyEx(paper, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(paper, 8)
    big = stats[1:, cv2.CC_STAT_AREA] >= 50   # 跳过背景连通块 0
    keep = np.zeros(n, bool); keep[1:] = big
    clean = keep[labels].astype(np.uint8)
    components = int(big.sum())
    return clean, components