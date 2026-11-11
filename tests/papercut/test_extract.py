# tests/papercut/test_extract.py
from pathlib import Path
from ai.papercut.extract import extract_master

SRC = Path(r"D:\des\PR\to circle\样本\导出\图片\00-未标注_卢发良馆孤儿图\LF-11.jpeg")

def test_lf11_contract_pass():
    result = extract_master(SRC)
    assert result["contract"] == "PASS"
    m = result["master"]
    assert len(m["closed_regions"]) == 1
    assert len(m["holes"]) > 400
    assert result["paper_components"] == 1   # 刻断检测