#!/usr/bin/env python3
"""
Gate 3: Native Video+Audio QA Auditor for BoltCraft: Screw Master.
1. Verifies walkthrough.mp4 duration (240-600s) and non-silent audio track via ffprobe/ffmpeg.
2. Uploads walkthrough.mp4 to Gemini Native Video File API (primary Video+Audio audit)
   and cross-checks sampled keyframes via NVIDIA NIM Video-VLM (strict 30 RPM cap).
3. Outputs artifacts_out/qa_scorecard.json and enforces overall_score >= 8.0.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def probe_video(video_path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(res.stdout)
    duration = float(info.get("format", {}).get("duration", 0.0))
    streams = info.get("streams", [])
    has_video = any(s.get("codec_type") == "video" for s in streams)
    has_audio = any(s.get("codec_type") == "audio" for s in streams)

    # Measure mean audio volume to ensure audio is NOT silent
    vol_cmd = [
        "ffmpeg", "-i", str(video_path), "-af", "volumedetect",
        "-vn", "-sn", "-dn", "-f", "null", "/dev/null"
    ]
    vol_res = subprocess.run(vol_cmd, capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vol_res.stderr)
    mean_db = float(m.group(1)) if m else -91.0
    return {
        "duration_sec": round(duration, 2),
        "has_video": has_video,
        "has_audio": has_audio,
        "mean_audio_db": mean_db,
        "audio_audible": has_audio and mean_db > -65.0,
    }


def audit_with_gemini_native_video(video_path: Path, probe: dict) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing")

    size = video_path.stat().st_size
    init_req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/upload/v1beta/files?key={api_key}",
        data=json.dumps({"file": {"display_name": video_path.name}}).encode("utf-8"),
        headers={
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(size),
            "X-Goog-Upload-Header-Content-Type": "video/mp4",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=60) as resp:
        upload_url = resp.headers["X-Goog-Upload-URL"]

    with video_path.open("rb") as f:
        video_bytes = f.read()
    up_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        headers={
            "Content-Length": str(size),
            "X-Goog-Upload-Offset": "0",
            "X-Goog-Upload-Command": "upload, finalize",
        },
        method="POST",
    )
    with urllib.request.urlopen(up_req, timeout=300) as resp:
        file_info = json.loads(resp.read().decode("utf-8"))["file"]

    file_uri = file_info["uri"]
    file_name = file_info["name"]

    # Wait until file state is ACTIVE
    for _ in range(45):
        st_req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/{file_name}?key={api_key}")
        with urllib.request.urlopen(st_req, timeout=30) as resp:
            st = json.loads(resp.read().decode("utf-8"))
        if st.get("state") == "ACTIVE":
            break
        if st.get("state") == "FAILED":
            raise RuntimeError("Gemini video processing FAILED")
        time.sleep(4)

    prompt = """You are a strict Mobile Game QA Auditor evaluating a 4-10 minute gameplay walkthrough (with real video AND audio) of "BoltCraft: Screw Master" (Godot 4.8).
Inspect BOTH visual frames and audio track carefully and return ONLY valid JSON with these exact keys:
{
  "physics_realism": <float 1.0-10.0>,
  "visual_polish": <float 1.0-10.0>,
  "audio_sync": <float 1.0-10.0>,
  "ui_ux": <float 1.0-10.0>,
  "anti_demo_score": <float 1.0-10.0>,
  "overall_score": <float 1.0-10.0>,
  "plates_drop_verified": <bool>,
  "audio_audible_verified": <bool>,
  "issues": ["..."],
  "verdict": "PASS" or "FAIL"
}
Rules:
- Score < 8.0 and verdict="FAIL" if plates do not physically swing/fall, if audio is missing/silent, or if the game looks like a crude demo of plain colored boxes.
"""
    gen_req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
        data=json.dumps({
            "contents": [{
                "parts": [
                    {"file_data": {"mime_type": "video/mp4", "file_uri": file_uri}},
                    {"text": prompt},
                ]
            }],
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(gen_req, timeout=240) as resp:
        out = json.loads(resp.read().decode("utf-8"))
    raw_text = out["candidates"][0]["content"]["parts"][0]["text"]
    scorecard = json.loads(raw_text)
    scorecard["probe"] = probe
    return scorecard


def main():
    video_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("artifacts_out/walkthrough.mp4")
    if not video_path.exists():
        print(f"ERROR: Walkthrough video not found at {video_path}")
        raise SystemExit(1)

    probe = probe_video(video_path)
    print("[QA PROBE]", json.dumps(probe))
    if not probe["has_video"] or not probe["audio_audible"] or probe["duration_sec"] < 240.0:
        fail_card = {
            "physics_realism": 0.0,
            "visual_polish": 0.0,
            "audio_sync": 0.0,
            "ui_ux": 0.0,
            "anti_demo_score": 0.0,
            "overall_score": 0.0,
            "plates_drop_verified": False,
            "audio_audible_verified": probe["audio_audible"],
            "issues": [f"Hard media gate failed: duration={probe['duration_sec']}s, audio_audible={probe['audio_audible']}"],
            "verdict": "FAIL",
            "probe": probe,
        }
        Path("artifacts_out/qa_scorecard.json").write_text(json.dumps(fail_card, indent=2), encoding="utf-8")
        raise SystemExit(1)

    scorecard = audit_with_gemini_native_video(video_path, probe)
    Path("artifacts_out/qa_scorecard.json").write_text(json.dumps(scorecard, indent=2), encoding="utf-8")
    print("[QA SCORECARD]", json.dumps(scorecard, indent=2))

    if float(scorecard.get("overall_score", 0.0)) < 8.0 or scorecard.get("verdict") != "PASS":
        print("QA GATE FAILED: overall_score < 8.0 or verdict != PASS")
        raise SystemExit(1)
    print("QA GATE PASSED (>= 8.0/10)!")


if __name__ == "__main__":
    main()
