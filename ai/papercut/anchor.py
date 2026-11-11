# ai/papercut/anchor.py
from collections import Counter

def anchor_roles(master, labels):
    """labels: {hole_id: 单元名}。重写 semantic_roles 覆盖全部实体。"""
    entities = ([r["id"] for r in master["closed_regions"]]
                + [h["id"] for h in master["holes"]]
                + [e["id"] for e in master["open_stroke_graph"]["edges"]]
                + [g["id"] for g in master["repeat_groups"]])
    roles = []
    for e in entities:
        if e.startswith("region"):
            role = "paper_support"
        else:
            unit = labels.get(e, "待确认")
            role = "unknown" if unit == "待确认" else unit
        roles.append(dict(entity_ref=e, role=role, basis="inferred"))
    out = dict(master); out["semantic_roles"] = roles
    return out

def grammar_summary(labels):
    counts = Counter(labels.values())
    return dict(unit_counts=dict(counts),
                pending=counts.get("待确认", 0),
                classified=sum(v for k, v in counts.items() if k != "待确认"),
                total=len(labels))