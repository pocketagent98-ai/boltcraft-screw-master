#!/usr/bin/env bash
set -euo pipefail

TARGET_STAGE="${1:-auto}"
mkdir -p artifacts_out

echo "=== BoltCraft: Screw Master — Thin Wrapper Pipeline ==="
echo "Requested Stage: ${TARGET_STAGE}"
echo "Timestamp (UTC): $(date -u '+%Y-%m-%dT%H:%M:%SZ')"

# 1. Safe Secrets Check (NEVER print secret values)
MISSING_SECRETS=()
check_secret() {
  local name="$1"
  local val="${!name:-}"
  if [[ -z "${val}" ]]; then
    MISSING_SECRETS+=("${name}")
    echo "[SECRET CHECK] ${name}: MISSING"
  else
    echo "[SECRET CHECK] ${name}: PRESENT"
  fi
}

check_secret "NVIDIA_API_KEY"
check_secret "GEMINI_API_KEY"
check_secret "HF_TOKEN"
check_secret "STUDIO_PAT"

python3 - << 'PYEOF'
import json, os
status = {
    "NVIDIA_API_KEY": bool(os.environ.get("NVIDIA_API_KEY")),
    "GEMINI_API_KEY": bool(os.environ.get("GEMINI_API_KEY")),
    "HF_TOKEN": bool(os.environ.get("HF_TOKEN")),
    "STUDIO_PAT": bool(os.environ.get("STUDIO_PAT")),
}
status["all_present"] = all(status.values())
with open("artifacts_out/SECRETS_STATUS.json", "w", encoding="utf-8") as f:
    json.dump(status, f, indent=2)
PYEOF

if [[ ${#MISSING_SECRETS[@]} -gt 0 ]]; then
  echo "SECRETS_MISSING_GATE: Missing required secrets: ${MISSING_SECRETS[*]}"
  echo "Action Required: Add these 4 Actions Secrets in repository Settings -> Secrets and variables -> Actions."
  exit 2
fi

echo "[SECRET CHECK] All 4 required secrets are present!"

if [[ "${TARGET_STAGE}" == "secrets_check" ]]; then
  echo "Secrets check passed."
  exit 0
fi

# 2. Determine next pending stage if TARGET_STAGE == auto
NEXT_STAGE="${TARGET_STAGE}"
if [[ "${TARGET_STAGE}" == "auto" ]]; then
  NEXT_STAGE=$(python3 - << 'PYEOF'
import json
with open("TASK_QUEUE.json", "r", encoding="utf-8") as f:
    q = json.load(f)
for st in q.get("stages", []):
    if st["id"] == "stage_0_secrets_check":
        continue
    if st.get("status") != "completed":
        print(st["id"])
        break
else:
    print("all_completed")
PYEOF
)
fi

echo "Selected Stage to Run: ${NEXT_STAGE}"

case "${NEXT_STAGE}" in
  stage_1_cleanroom_spec)
    bash scripts/stage_1_cleanroom.sh
    ;;
  stage_2_godot_build)
    if [[ -f scripts/stage_2_godot_build.sh ]]; then
      bash scripts/stage_2_godot_build.sh
    else
      echo "Stage 2 script not yet generated; ready for Stage 2 commit."
      exit 0
    fi
    ;;
  stage_3_qa_walkthrough)
    if [[ -f scripts/stage_3_qa_walkthrough.sh ]]; then
      bash scripts/stage_3_qa_walkthrough.sh
    else
      echo "Stage 3 script not yet generated; ready for Stage 3 commit."
      exit 0
    fi
    ;;
  stage_4_android_export_release)
    if [[ -f scripts/stage_4_export_release.sh ]]; then
      bash scripts/stage_4_export_release.sh
    else
      echo "Stage 4 script not yet generated; ready for Stage 4 commit."
      exit 0
    fi
    ;;
  all_completed)
    echo "All stages in TASK_QUEUE.json are already completed!"
    ;;
  *)
    echo "Unknown stage: ${NEXT_STAGE}"
    exit 1
    ;;
esac
