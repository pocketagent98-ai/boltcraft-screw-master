# BoltCraft: Screw Master

Original 2.5D/3D Physics Screw, Nut & Bolt Puzzle Game — Built with Craft Anything Cleanroom Analysis + Godot 4.8.

## Architecture
- **Pipeline**: Thin Wrapper (`scripts/pipeline_entry.sh` + `TASK_QUEUE.json`) via GitHub Actions.
- **Cleanroom Spec**: 100% original specification in `docs/cleanroom_spec/` (zero reference assets, code, or binaries).
- **Engine**: Godot 4.8 (1080x1920 Portrait, `RigidBody2D` + `PinJoint2D` physics, custom shaders, 30+ solver-verified levels, 10+ languages, offline-safe).
- **QA Gates**:
  1. Godot 4.8 headless `SCRIPT ERROR = 0` + 30/30 level solvability verification.
  2. 4–10 minute autonomous gameplay walkthrough (`Xvfb` + `PulseAudio` virtual sink + `FFmpeg`).
  3. Native Video+Audio QA audit (`overall_score >= 8.0/10`).
- **Release**: Signed Android `.apk` + Play Store `.aab` + `walkthrough.mp4` + `qa_scorecard.json` published to GitHub Release `v1.0.0-boltcraft-screw-master` and archived on Hugging Face.
