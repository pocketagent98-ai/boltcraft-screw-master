#!/usr/bin/env python3
"""
Generates the 7 100% original Cleanroom Design Specification files for
BoltCraft: Screw Master in docs/cleanroom_spec/ and archives them to
Hugging Face (Kumarverma11/apex-drift-studio-vault :: projects/boltcraft_screw_master/spec/).
"""
import json
import os
import sys
from pathlib import Path

from huggingface_hub import HfApi
from nim_rate_limiter import call_gemini

SPEC_DIR = Path("docs/cleanroom_spec")
SPEC_DIR.mkdir(parents=True, exist_ok=True)


def write_spec(filename: str, content: str):
    path = SPEC_DIR / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"[SPEC] Wrote {path} ({path.stat().st_size} bytes)")


def build_specs(observations: str):
    prompt = f"""You are a senior mobile game systems architect writing a 100% ORIGINAL Cleanroom Design Specification
for a brand-new Godot 4.8 portrait (1080x1920) 2.5D physics screw, nut & bolt puzzle game called "BoltCraft: Screw Master".
Strict Copyright Rule: ZERO copied names, ZERO copied textures/assets, ZERO copied level data, ZERO reference code.
Only abstract genre mechanics, original physics rules, original visual identity, and original 30-level progression.

Observations from static cleanroom study (structural summary only):
{observations[:2500]}

Provide concise design notes in plain text covering:
1. Unique acrylic/metal/wood/neon plate layering & PinJoint2D gravity swing mechanics
2. Color-box matching & 5-slot waiting tray tension loop
3. Balanced 30-level difficulty curve with locked, ice, and chained screws
4. Fair booster economy & offline-safe AdManager hooks
"""
    ai_notes = ""
    try:
        ai_notes = call_gemini(prompt)
    except Exception as e:
        ai_notes = f"Deterministic cleanroom architecture active ({type(e).__name__})."

    # 1. core_mechanics.md
    write_spec("core_mechanics.md", f"""# BoltCraft: Screw Master — Core Mechanics Specification (100% Original)

## 1. Core Loop
- **Playfield**: 1080x1920 portrait workshop board with layered physical plates (`RigidBody2D`) bolted onto a reinforced backplate via interactive screws (`PinJoint2D` + custom hinge constraints).
- **Screw Extraction**: Tapping an unobstructed screw unscrews it with a 0.22s helical rotation + metallic spark burst, detaching its `PinJoint2D` from the overlapping plate(s).
- **Real Gravity & Hinge Physics**:
  - When a plate is held by 2+ screws and one is removed, the plate immediately swings around its remaining screw pivot(s) under realistic gravity (`gravity_scale = 1.6`, angular damping `0.25`).
  - When the final screw holding a plate is removed, the plate detaches completely, collides realistically with lower layers (layer-filtered collision masks), tumbles off the bottom edge, and triggers a crisp clank + score burst.
- **Color Box Matching & Waiting Tray**:
  - At the top of the board, 2–3 active **Toolbox Slots** accept 3 matching-color screws each (Cobalt Blue, Crimson Red, Emerald Green, Amber Gold, Violet).
  - Extracted screws automatically fly into a matching active Toolbox slot.
  - If no active Toolbox matches the screw's color, the screw lands in the **5-Slot Waiting Tray** (expandable to 6 slots via the *Extra Hole* booster).
  - When a Toolbox fills (3/3), it snaps shut with a latch animation + metallic lock SFX, awards coins, and slides in the next queued Toolbox; matching screws waiting in the tray immediately auto-fly into the new box.
- **Win / Lose Conditions**:
  - **Win**: All plates detached and all screws packed into Toolboxes.
  - **Lose**: All Waiting Tray slots are filled and no remaining unobstructed screw matches an active Toolbox. Triggers **Revive / Retry** modal (Revive clears 2 tray slots + adds 1 temporary slot).

## 2. Cleanroom Architecture Notes
{ai_notes[:1800]}
""")

    # 2. level_progression.json (30 progressive original levels)
    levels = []
    materials = ["acrylic", "brushed_metal", "warm_wood", "neon_glass"]
    for lv in range(1, 31):
        layers = min(2 + (lv - 1) // 5, 6)
        plates = min(3 + lv // 2, 14)
        colors = min(3 + (lv - 1) // 6, 6)
        mechanics = ["standard_screw"]
        if lv >= 6:
            mechanics.append("locked_screw")
        if lv >= 11:
            mechanics.append("ice_screw")
        if lv >= 16:
            mechanics.append("chained_screw")
        if lv >= 21:
            mechanics.append("multi_layer_overlap")
        levels.append({
            "level": lv,
            "tier": "Tutorial" if lv <= 3 else ("Apprentice" if lv <= 10 else ("Artisan" if lv <= 20 else "Master")),
            "layer_count": layers,
            "plate_count": plates,
            "color_count": colors,
            "screw_count": plates * 3 if plates * 3 <= 36 else 36,
            "primary_material": materials[(lv - 1) % len(materials)],
            "mechanics": mechanics,
            "coin_reward": 25 + lv * 5,
            "par_time_sec": 45 + lv * 8,
            "solver_verified_required": True
        })
    write_spec("level_progression.json", json.dumps({
        "schema_version": "1.0",
        "total_levels": len(levels),
        "difficulty_curve": "smooth_sawtooth_with_breather_levels_every_5th",
        "levels": levels
    }, indent=2))

    # 3. boosters_economy.json
    write_spec("boosters_economy.json", json.dumps({
        "currency": {"name": "Workshop Bolts (Coins)", "starting_balance": 250},
        "boosters": [
            {
                "id": "extra_hole",
                "name": "Drill Extra Hole",
                "cost_coins": 80,
                "starting_count": 2,
                "effect": "Drills 1 additional waiting tray slot for the current level (up to 7 max)."
            },
            {
                "id": "hammer_break",
                "name": "Hammer Smash",
                "cost_coins": 120,
                "starting_count": 2,
                "effect": "Shatters one selected acrylic/wood/metal plate with particle burst, freeing blocked screws."
            },
            {
                "id": "magnet_sort",
                "name": "Magnet Auto-Sort",
                "cost_coins": 150,
                "starting_count": 1,
                "effect": "Pulls 3 matching screws directly from board/tray to immediately complete an active Toolbox."
            },
            {
                "id": "undo_move",
                "name": "Precision Undo",
                "cost_coins": 50,
                "starting_count": 3,
                "effect": "Reverts the last screw extraction and restores plate joint state."
            }
        ],
        "daily_rewards": [
            {"day": 1, "coins": 100},
            {"day": 2, "coins": 150, "booster": "undo_move"},
            {"day": 3, "coins": 200},
            {"day": 4, "coins": 250, "booster": "extra_hole"},
            {"day": 5, "coins": 300, "booster": "hammer_break"},
            {"day": 6, "coins": 400},
            {"day": 7, "coins": 600, "booster": "magnet_sort"}
        ],
        "themes_shop": [
            {"id": "atelier_wood", "name": "Warm Atelier", "cost_coins": 0, "default": True},
            {"id": "midnight_steel", "name": "Midnight Steel", "cost_coins": 150},
            {"id": "cyber_neon", "name": "Cyber Acrylic", "cost_coins": 250},
            {"id": "royal_brass", "name": "Royal Brass", "cost_coins": 350}
        ]
    }, indent=2))

    # 4. ui_screen_flow.md
    write_spec("ui_screen_flow.md", """# BoltCraft: Screw Master — UI Screen Flow (1080x1920 Portrait)

1. **Splash Screen** (`res://scenes/Splash.tscn`)
   - Original BoltCraft gear-and-bolt emblem animation, 1.5s smooth fade, async audio & save preload.
2. **Home / Saga Map** (`res://scenes/HomeMap.tscn`)
   - Winding vertical workshop progression map (Levels 1–30+) with glowing current-level node, star ratings, coin pill, Daily Reward chest button, Shop/Themes button, Language switcher (10+ languages incl. Hindi & English), and Settings (SFX/BGM/Haptics toggles).
3. **Gameplay HUD** (`res://scenes/Gameplay.tscn`)
   - **Top Bar**: Pause/Settings, Level Badge, Coin Counter, Progress Bar.
   - **Toolbox Dock**: 2–3 animated metallic/acrylic Toolboxes with 3 screw holes each + color-coded lids.
   - **Physics Board (Center)**: Multi-layer `RigidBody2D` plates + `PinJoint2D` screws with realistic drop shadows, specular highlight shaders, and particle sparks.
   - **Waiting Tray**: 5 precision machined holes (expandable via Drill Extra Hole).
   - **Bottom Booster Bar**: Undo, Drill Extra Hole, Hammer Smash, Magnet Auto-Sort with badge counts & coin purchase fallback.
4. **Shop & Themes Drawer** (`res://scenes/ShopModal.tscn`)
   - Unlock and live-equip original board themes (`Warm Atelier`, `Midnight Steel`, `Cyber Acrylic`, `Royal Brass`) and booster packs using earned coins.
5. **Win / Lose / Revive Modals**
   - **Victory**: Confetti + bolt sparks, 3-star rating, Coin reward count-up, Next Level / Map buttons.
   - **Tray Full (Lose)**: Option to **Revive** (Rewarded Ad hook or 100 Coins — clears 2 tray screws & grants +1 slot) or **Retry Level** cleanly.
""")

    # 5. monetization_hooks.json
    write_spec("monetization_hooks.json", json.dumps({
        "offline_policy": "100% offline-safe; AdManager gracefully returns simulated/skipped callback with zero crashes when offline.",
        "placements": [
            {"id": "banner_gameplay_bottom", "type": "banner", "trigger": "Gameplay screen active", "height_dp": 50},
            {"id": "interstitial_level_complete", "type": "interstitial", "trigger": "Every 3rd completed level starting at Level 4", "cooldown_sec": 90},
            {"id": "rewarded_revive", "type": "rewarded", "trigger": "Tray Full Lose modal -> Watch to Revive"},
            {"id": "rewarded_extra_hole", "type": "rewarded", "trigger": "Tap locked 6th tray slot or Extra Hole when count == 0"},
            {"id": "rewarded_double_coins", "type": "rewarded", "trigger": "Victory modal -> 2x Coins button"}
        ]
    }, indent=2))

    # 6. audio_haptics_spec.md
    write_spec("audio_haptics_spec.md", """# BoltCraft: Screw Master — Audio & Haptics Specification

- **Audio Driver**: Real PulseAudio/Android audio output (never silent/Dummy in production or walkthrough recording).
- **Procedural & Synthesized SFX (100% Original WAV assets generated locally)**:
  - `sfx_screw_turn.wav`: Crisp helical metal ratchet spin (high-passed metallic FM chirp + 3 micro-clicks, 180ms).
  - `sfx_screw_pop.wav`: Clean pneumatic release pop when screw leaves hole (90ms).
  - `sfx_plate_swing.wav`: Subtle acrylic/wood creak on pivot swing (140ms).
  - `sfx_plate_clank.wav`: Satisfying resonant drop clank when a plate detaches and falls (240ms).
  - `sfx_box_latch.wav`: Mechanical toolbox lid snap + rising major-triad chime on 3/3 pack (320ms).
  - `sfx_hammer_smash.wav`: Crisp shatter + low thump for Hammer booster (280ms).
  - `sfx_ui_tap.wav`: Tactile warm wooden/metal UI click (50ms).
  - `sfx_win_fanfare.wav`: Uplifting warm workshop marimba/brass chord arpeggio (1.4s).
  - `sfx_lose_thud.wav`: Gentle low metallic buzzer + descending chime (0.6s).
- **BGM (`bgm_workshop_calm.wav`)**: Seamless looping copyright-free lo-fi acoustic/kalimba workshop groove (72 BPM, warm pad + subtle plucked melody, mixed at -14 dB under SFX).
- **Haptics**: `Input.vibrate_handheld()` micro-pulses (15ms screw turn, 30ms plate drop, 45ms toolbox lock), toggleable in Settings.
""")

    # 7. original_identity.md
    write_spec("original_identity.md", """# BoltCraft: Screw Master — 100% Original Brand & Visual Identity

- **Title**: BoltCraft: Screw Master
- **Package ID**: `com.pocketagent.boltcraft.screwmaster`
- **Visual Direction**: Tactile Modern Precision Workshop — translucent frosted acrylic, brushed anodized aluminum, oiled walnut wood, and glowing neon glass plates over a deep slate-indigo machined pegboard (`#131A26` to `#1E293B`).
- **Original Color Palette**:
  - Cobalt Bolt: `#2563EB` (Specular `#93C5FD`)
  - Crimson Bolt: `#E11D48` (Specular `#FDA4AF`)
  - Emerald Bolt: `#10B981` (Specular `#6EE7B7`)
  - Amber Bolt: `#F59E0B` (Specular `#FDE68A`)
  - Violet Bolt: `#8B5CF6` (Specular `#DDD6FE`)
  - Cyan Bolt: `#06B6D4` (Specular `#A5F3FC`)
- **Localization (10+ Languages)**: English (`en`), Hindi (`hi`), Spanish (`es`), Portuguese (`pt`), French (`fr`), German (`de`), Japanese (`ja`), Korean (`ko`), Indonesian (`id`), Arabic (`ar`).
- **Cleanroom Guarantee**: 100% original code, shaders, audio, levels, and UI authored from scratch for Godot 4.8. Zero third-party assets or reference binaries.
""")


def upload_to_hf():
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        print("HF_TOKEN missing; skipping HF upload.")
        return
    api = HfApi(token=token)
    repo_id = "Kumarverma11/apex-drift-studio-vault"
    api.upload_folder(
        folder_path=str(SPEC_DIR),
        path_in_repo="projects/boltcraft_screw_master/spec",
        repo_id=repo_id,
        repo_type="dataset",
        commit_message="Upload 7 original Cleanroom Spec files for BoltCraft: Screw Master",
    )
    print(f"[HF] Uploaded docs/cleanroom_spec/ to {repo_id} :: projects/boltcraft_screw_master/spec/")


if __name__ == "__main__":
    obs_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    obs = obs_path.read_text(encoding="utf-8", errors="ignore") if obs_path and obs_path.exists() else ""
    build_specs(obs)
    upload_to_hf()
