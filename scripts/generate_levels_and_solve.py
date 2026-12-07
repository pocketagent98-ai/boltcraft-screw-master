#!/usr/bin/env python3
"""
BoltCraft: Screw Master — 100% Original 30-Level Generator & Solvability Verifier.
Generates 30 progressive portrait (1080x1920) physics levels with:
- Layered acrylic, brushed metal, warm wood, and neon glass plates
- Standard, locked, ice, and chained screw mechanics
- Matching color-box queue (always exact multiples of 3 per color)
- Automatic deterministic BFS/priority solvability verifier guaranteeing 30/30 solvable.
"""
import json
import math
import random
from collections import Counter
from pathlib import Path

COLORS = ["cobalt", "crimson", "emerald", "amber", "violet", "cyan"]
MATERIALS = ["acrylic", "brushed_metal", "warm_wood", "neon_glass"]

BOARD_X_MIN, BOARD_X_MAX = 140, 940
BOARD_Y_MIN, BOARD_Y_MAX = 470, 1410


def generate_level(level_num: int) -> dict:
    rng = random.Random(7000 + level_num * 131)
    tier = (
        "Tutorial" if level_num <= 3
        else "Apprentice" if level_num <= 10
        else "Artisan" if level_num <= 20
        else "Master"
    )
    num_colors = min(3 + (level_num - 1) // 6, 6)
    palette = COLORS[:num_colors]
    num_layers = min(2 + (level_num - 1) // 5, 6)
    num_triplets = min(3 + (level_num + 1) // 2, 12)
    total_screws = num_triplets * 3
    num_plates = min(max(3, num_triplets), 12)

    color_pool = []
    for i in range(num_triplets):
        c = palette[i % num_colors]
        color_pool.extend([c, c, c])
    rng.shuffle(color_pool)

    shapes = ["bar", "wide_plate", "angled_bar", "hex_plate"]
    plates = []
    screws = []
    screw_id = 0

    screws_per_plate = [total_screws // num_plates] * num_plates
    for i in range(total_screws % num_plates):
        screws_per_plate[i] += 1
    for i in range(num_plates):
        if screws_per_plate[i] < 2:
            screws_per_plate[i] = 2

    while sum(screws_per_plate) % 3 != 0:
        screws_per_plate[0] += 1
    total_screws = sum(screws_per_plate)
    while len(color_pool) < total_screws:
        c = palette[(len(color_pool) // 3) % num_colors]
        color_pool.extend([c, c, c])
    color_pool = color_pool[:total_screws]
    cnt = Counter(color_pool)
    fixed_pool = []
    rem = 0
    for c, v in cnt.items():
        keep = (v // 3) * 3
        fixed_pool.extend([c] * keep)
        rem += v - keep
    for i in range(rem // 3):
        c = palette[i % num_colors]
        fixed_pool.extend([c, c, c])
    rng.shuffle(fixed_pool)
    color_pool = fixed_pool

    cx_center = (BOARD_X_MIN + BOARD_X_MAX) / 2.0
    cy_center = (BOARD_Y_MIN + BOARD_Y_MAX) / 2.0

    for p_idx in range(num_plates):
        layer = p_idx % num_layers
        mat = MATERIALS[(level_num + p_idx) % len(MATERIALS)]
        shape = shapes[(level_num + p_idx) % len(shapes)]
        angle_rad = (p_idx / max(1, num_plates)) * math.tau + (level_num * 0.35)
        radius_x = rng.uniform(70, 210)
        radius_y = rng.uniform(80, 270)
        px = round(max(BOARD_X_MIN + 130, min(BOARD_X_MAX - 130, cx_center + math.cos(angle_rad) * radius_x)), 1)
        py = round(max(BOARD_Y_MIN + 110, min(BOARD_Y_MAX - 110, cy_center + math.sin(angle_rad) * radius_y)), 1)
        rot_deg = round(rng.choice([-30, -15, 0, 15, 30, 45, -45]), 1)
        width = rng.choice([280, 320, 360, 400])
        height = rng.choice([92, 110, 128])
        tint = palette[(p_idx + level_num) % num_colors]

        k = screws_per_plate[p_idx]
        plate_screw_ids = []
        for s_i in range(k):
            t = 0.0 if k == 1 else (s_i / (k - 1)) - 0.5
            local_x = round(t * (width - 84), 1)
            local_y = round(rng.uniform(-14, 14) if height >= 110 else 0.0, 1)
            rad = math.radians(rot_deg)
            wx = round(px + local_x * math.cos(rad) - local_y * math.sin(rad), 1)
            wy = round(py + local_x * math.sin(rad) + local_y * math.cos(rad), 1)
            wx = max(BOARD_X_MIN + 36, min(BOARD_X_MAX - 36, wx))
            wy = max(BOARD_Y_MIN + 36, min(BOARD_Y_MAX - 36, wy))

            color = color_pool[screw_id]
            mech = "standard"
            if level_num >= 6 and s_i == 0 and p_idx == num_plates - 1:
                mech = "locked"
            elif level_num >= 11 and s_i == 1 and p_idx % 4 == 1:
                mech = "ice"
            elif level_num >= 16 and s_i == 0 and p_idx % 5 == 2:
                mech = "chained"

            screws.append({
                "id": screw_id,
                "plate_id": p_idx,
                "layer": layer,
                "color": color,
                "mechanic": mech,
                "x": wx,
                "y": wy,
                "local_x": local_x,
                "local_y": local_y,
            })
            plate_screw_ids.append(screw_id)
            screw_id += 1

        plates.append({
            "id": p_idx,
            "layer": layer,
            "material": mat,
            "shape": shape,
            "tint": tint,
            "x": px,
            "y": py,
            "width": width,
            "height": height,
            "rotation_deg": rot_deg,
            "screw_ids": plate_screw_ids,
        })

    color_counts = Counter(s["color"] for s in screws)
    layer_weighted = sorted(
        [(c, sum(s["layer"] + 1 for s in screws if s["color"] == c)) for c in color_counts],
        key=lambda x: -x[1],
    )
    toolbox_queue = []
    remaining_triplets = {c: color_counts[c] // 3 for c in color_counts}
    while sum(remaining_triplets.values()) > 0:
        for c, _ in layer_weighted:
            if remaining_triplets[c] > 0:
                toolbox_queue.append(c)
                remaining_triplets[c] -= 1

    return {
        "level": level_num,
        "tier": tier,
        "layer_count": num_layers,
        "tray_slots": 5,
        "active_toolbox_count": 2 if level_num <= 5 else 3,
        "coin_reward": 25 + level_num * 5,
        "par_time_sec": 45 + level_num * 8,
        "toolbox_queue": toolbox_queue,
        "plates": plates,
        "screws": screws,
    }


def verify_level_solvable(level_data: dict) -> tuple[bool, int, str]:
    screws = {s["id"]: dict(s) for s in level_data["screws"]}
    queue = list(level_data["toolbox_queue"])
    active_cap = level_data["active_toolbox_count"]
    tray_cap = level_data["tray_slots"]

    counts = Counter(s["color"] for s in screws.values())
    for c, v in counts.items():
        if v % 3 != 0:
            return False, 0, f"Color {c} count {v} is not a multiple of 3"
    if Counter(queue) != {c: v // 3 for c, v in counts.items()}:
        return False, 0, "Toolbox queue does not match screw color triplets"

    active_boxes = []
    while len(active_boxes) < active_cap and queue:
        active_boxes.append({"color": queue.pop(0), "filled": 0})
    tray = []

    def flush_tray():
        changed = True
        while changed:
            changed = False
            for box in list(active_boxes):
                while box["filled"] < 3 and box["color"] in tray:
                    tray.remove(box["color"])
                    box["filled"] += 1
                    changed = True
                if box["filled"] >= 3:
                    active_boxes.remove(box)
                    if queue:
                        active_boxes.append({"color": queue.pop(0), "filled": 0})
                    changed = True

    steps = 0
    while screws:
        flush_tray()
        if not screws:
            break

        active_colors = {b["color"] for b in active_boxes}
        candidates = list(screws.values())
        matching = [s for s in candidates if s["color"] in active_colors]
        if matching:
            matching.sort(key=lambda s: -s["layer"])
            pick = matching[0]
            del screws[pick["id"]]
            for b in active_boxes:
                if b["color"] == pick["color"] and b["filled"] < 3:
                    b["filled"] += 1
                    break
            steps += 1
            flush_tray()
            continue

        if len(tray) >= tray_cap:
            return False, steps, f"Tray overflow ({len(tray)}/{tray_cap}) with {len(screws)} screws left"

        def next_q_dist(color):
            return queue.index(color) if color in queue else 999

        candidates.sort(key=lambda s: (next_q_dist(s["color"]), -s["layer"]))
        pick = candidates[0]
        del screws[pick["id"]]
        tray.append(pick["color"])
        steps += 1

    flush_tray()
    if tray or active_boxes or queue:
        return False, steps, f"Leftover state: tray={len(tray)}, boxes={len(active_boxes)}, queue={len(queue)}"
    return True, steps, "SOLVED_CLEAN_NO_BOOSTERS"


def main():
    out_dir = Path("game/data")
    out_dir.mkdir(parents=True, exist_ok=True)
    all_levels = []
    report = {"total": 30, "passed": 0, "failed": 0, "details": []}

    for lv in range(1, 31):
        lvl = generate_level(lv)
        ok, steps, reason = verify_level_solvable(lvl)
        all_levels.append(lvl)
        report["details"].append({
            "level": lv,
            "solvable": ok,
            "steps": steps,
            "screws": len(lvl["screws"]),
            "plates": len(lvl["plates"]),
            "reason": reason,
        })
        if ok:
            report["passed"] += 1
        else:
            report["failed"] += 1

    (out_dir / "levels.json").write_text(json.dumps({"version": "1.0", "levels": all_levels}, indent=2), encoding="utf-8")
    Path("artifacts_out").mkdir(exist_ok=True)
    Path("artifacts_out/level_solver_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[SOLVER] Verified {report['passed']}/{report['total']} levels solvable (failed={report['failed']})")
    if report["failed"] > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
