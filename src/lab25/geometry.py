"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    def _valid(box):
        if box is None:
            return None
        try:
            if len(box) != 4:
                return None
            x1, y1, x2, y2 = (float(v) for v in box)
        except (TypeError, ValueError):
            return None
        if not all(math.isfinite(v) for v in (x1, y1, x2, y2)):
            return None
        if x2 <= x1 or y2 <= y1:  # suy biến / diện tích 0 (kể cả góc đảo)
            return None
        return x1, y1, x2, y2

    a, b = _valid(box_a), _valid(box_b)
    if a is None or b is None:
        return 0.0
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    inter_w = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    inter_h = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = inter_w * inter_h
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    if union <= 0.0:
        return 0.0
    return min(1.0, max(0.0, inter / union))


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    if box is None or isinstance(box, (str, bytes, dict)):
        return ["box phải là list/tuple 4 số"]
    try:
        if len(box) != 4:
            return [f"box phải có đúng 4 phần tử, nhận {len(box)}"]
    except TypeError:
        return ["box phải là list/tuple 4 số"]
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool)
               and math.isfinite(v) for v in box):
        return ["box phải gồm 4 số int/float (không bool, không NaN)"]

    x1, y1, x2, y2 = (float(v) for v in box)
    errors: list[str] = []
    if not (0 <= x1 < x2 <= 1000):
        errors.append(f"x không hợp lệ: cần 0 <= xmin < xmax <= 1000, nhận {x1}, {x2}")
    if not (0 <= y1 < y2 <= 1000):
        errors.append(f"y không hợp lệ: cần 0 <= ymin < ymax <= 1000, nhận {y1}, {y2}")
    ratio = box_area_ratio(box)
    if not (BOX_AREA_MIN < ratio < BOX_AREA_MAX):
        errors.append(f"diện tích {ratio:.6f} ngoài khoảng ({BOX_AREA_MIN}, {BOX_AREA_MAX})")
    return errors


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction phải là dict"]
    errors: list[str] = []

    for field in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(field), str):
            errors.append(f"{field} phải là str")

    latency = pred.get("latency_ms")
    if not (isinstance(latency, (int, float)) and not isinstance(latency, bool)
            and math.isfinite(latency) and latency > 0):
        errors.append("latency_ms phải là số > 0")

    abstain = pred.get("abstain")
    if not isinstance(abstain, bool):
        return errors + ["abstain phải là bool thật"]
    decision = pred.get("decision")
    reason = pred.get("abstain_reason")
    box = pred.get("box_norm1000")

    if abstain:  # quy tắc 1
        if decision != "ABSTAIN":
            errors.append(f"abstain=True nhưng decision={decision!r} (cần 'ABSTAIN')")
        if reason not in ABSTAIN_REASONS:
            errors.append(f"abstain_reason={reason!r} không thuộc {ABSTAIN_REASONS}")
        if box is not None and box != []:
            errors.append("abstain=True nhưng box_norm1000 không phải None/[]")
    else:  # quy tắc 2
        if decision not in DECISIONS[:2]:  # APPROVE / REJECT
            errors.append(f"abstain=False nhưng decision={decision!r} (cần APPROVE/REJECT)")
        if reason is not None:
            errors.append(f"abstain=False nhưng abstain_reason={reason!r} (cần None)")
        if box is None:
            errors.append("abstain=False nhưng box_norm1000 là None")
        else:
            errors.extend(box_errors(box))
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = min(1.0, max(0.0, k / n))
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = z * math.sqrt(max(0.0, p * (1.0 - p) / n + z2 / (4.0 * n * n))) / denom
    low = 0.0 if k <= 0 else max(0.0, center - half)
    high = 1.0 if k >= n else min(1.0, center + half)
    return (low, high)
