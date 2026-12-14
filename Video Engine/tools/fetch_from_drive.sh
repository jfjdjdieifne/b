#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# fetch_from_drive.sh — تنزيل الملفات الثقيلة اللي ما انرفعت على GitHub
#
# كل الملفات اللي هون لسا موجودة على Google Drive تبعك. السكربت بيستخدم
# gdown (أسهل) أو rclone (لو عندك remote مضبوط).
#
#   الاستخدام:
#     ./fetch_from_drive.sh --list            # اطبع كل العناصر مع الـ ID
#     ./fetch_from_drive.sh --all             # نزّل كل شي (≈1.3 GB)
#     ./fetch_from_drive.sh youtube-ww2-p1    # نزّل عنصر واحد بالاسم
#     DEST=/data/refs ./fetch_from_drive.sh --all
#
#   التجهيز:
#     pip install -U gdown
#     # أو: rclone config   ثم  RCLONE_REMOTE=gdrive ./fetch_from_drive.sh --all
#
# ملاحظة حقوق: فيديوهات يوتيوب الأصلية للدراسة عندك فقط — لا تعيد نشرها.
# ---------------------------------------------------------------------------
set -euo pipefail

DEST="${DEST:-./_drive_media}"
RCLONE_REMOTE="${RCLONE_REMOTE:-gdrive}"

# key|drive_id|filename
ITEMS=(
  "youtube-ww2-p1|10ZD7FJwSS9J5JSkbB2SQeDs_LwJ-FyCs|_uk_6vfqwTA - WW2 - OverSimplified (Part 1).mp4"
  "youtube-ww2-p2|1NPzS-IOkUlEFHrWd392WY7KLQtvSFylj|fo2Rb9h788s - WW2 - OverSimplified (Part 2).mp4"
  "youtube-apple|1CUqnN4cpDb-ZSEGNPFlPiKscNI264un3|jnQBhiipsQM - Apple Is Now Completely F_cked.mp4"
  "youtube-vaping|117J6M88EstNWF6NOcHRm1fmfLmu5C0vh|xkfctt5038w - The Disturbing TRUTH About Vaping.mp4"

  "wwi-teaser-v1|1SwYb2JNXoDKrQ11RFCodH7a3hyzbGicn|NULTRACE_WWI_Intro_Teaser_V1.mp4"
  "wwi-teaser-v2-final|1NitFr6kYbgLGCu0zDbqs0cgZ90iuIlvB|NULTRACE_WWI_Intro_Teaser_V2_FINAL.mp4"
  "wwi-teaser-v5-1|19mcsae0zxnSOeg81OpwBNqJt2i9A8aOs|NULTRACE_WWI_Intro_Teaser_V5_1.mp4"
  "wwi-act02|1Iq2_d-o661vcOeNmQlA_OAloIho7LJ0j|NULTRACE_WWI_Act02_Sarajevo_video_only_v2_84s.mp4"
  "wwi-act03|1K3tDTjdJLUk9aY_J5XKW1v_dsuK7Ly9b|NULTRACE_WWI_Act03_July_Crisis_video_only_working.mp4"
  "wwi-vo-22clips|1KQ5dgYhT2j2VKS_8nM8YWSf0q4RRC-IB|WWI_VO_CHECKPOINT_2026-10-19_COMPLETE_22_CLIPS.zip"
  "wwi-hook-mix-wav|1PjmmpLVwVwt092GJmc5LPFWuBfvOeSCz|hook_mix_v2.wav"

  "gold-explainer-fingerprint|1WTA9fSn5ddMFQEnUNmKqzfxv2GLHsQBP|GOLD_Explainer_Engine_FORENSIC_PROGRESS_2026-10-23.zip"
  "gold-explainer-wwi-preview|10sLX12VraDOQlj81L01YYviWLDUCW2A3|GOLD_Explainer_Engine_WWI_PREVIEW_2026-10-23.zip"
  "studio-source-bundle|1LrPU-rfCg0ZcQodID0BnAwb8b2c0Q7Ao|00_STUDIO_SOURCE_AND_ONBOARDING_2026-10-16_v1.zip"

  "escobar-provenance|1s3igyX80z99SyoBGns2FTkveOsWj6oon|Escobar_Review_Provenance.zip"
  "titan-v2-wip|1fNAUQnUYLFJIo5-hpgJI4z5hy5ZOLMkl|Titan_V2_WORK_IN_PROGRESS_source_voice_workflow.zip"
  "titan-warning|1u8L2WyeVdM7OMxtYOwU6zPZf6bxl6Bh-|Titan_Warning_Complete_Source_Approved_Voice03.zip"
  "escobar-review-evidence|1FwiyXZgRFJJ36Jii7B3K1UetXiO2Eb4s|Escobar_Final_Encoded_Review_Evidence.zip"
  "escobar-sources-p1|1SteQgpBbQy0kQDttnLsPEWazwGE2Xd_Z|Escobar_Full_Original_Sources_Part1.zip"
  "escobar-sources-p2|1ptQVHBqzYPcbqXOvWpiZZOg-elwSszrQ|Escobar_Full_Original_Sources_Part2.zip"
  "escobar-sources-p3|1A8ovaYxAMrZGv1OaDL_DlCHlAMa6hfUL|Escobar_Full_Original_Sources_Part3.zip"
  "escobar-full-review|1xCd3MbgY00MhV57FQIzL3_0Ydj28-zNw|Escobar_Full_Film_Review.mp4"
  "titan-film|1oQuS3Up0RcGEDkQYxa-jN7qKj9YxG61i|Titan_The_Warning_Before_the_Last_Dive_1080p.mp4"
  "blackhole-film|14Iew5HQ8gxORHRgA3pviQj1dFvBEpbNx|What_If_You_Fell_Into_a_Black_Hole_1080p.mp4"
  "five-skills-final|193xXWC2PQM0xB2a4BIDX1BytOUDr778F|5_Skills_Final_1080p.mp4"
)

# مجلدات كاملة (لو بدك كل محتوى مجلد مرة وحدة)
FOLDERS=(
  "ref-clips-16|1b4wtrSarcin4XFfANLDtK63Yvxp_Q4jr|مراجع تعليمية (كليبـات المراجع الـ16)"
  "youtube-downloads|1E0hB3aF-_oJ3l45NC_NmPmAZAwmPcf4V|YouTube Downloads"
  "gold-engine|17ic1VjyRhaBh_dAE6XpIu_MbF2euvali|GOLD ENGINE — script→video"
  "gold-explainer|1LKhjUpjC_1X9uv6vcKXc5zYYxT-6JLln|GOLD Explainer Engine"
  "ref-studies|1hYHn40_IawAQkBO1u0zoFPU1h4-6KXYC|Ref Studies — دراسات المراجع"
  "video-studio|1wyEvNfgln5bvlquVQwKmhl2N0xEQepNp|VIDEO STUDIO — START HERE"
  "autovideo-v6|1zzINUmipU18_wd5eHB-h_fOkKYYdZE-b|AutoVideo Engine — V6 Multi-Style Studio"
  "escobar-v5|1TdMTFMsIvv8cCqpp2HAfA30quRykJzPo|Pablo Escobar V5 — Motion Style"
)

usage() {
  cat <<EOF
fetch_from_drive.sh — تنزيل مواد الفيديو اللي ما انرفعت على GitHub

  --list              اطبع العناصر والمجلدات مع الـ Drive IDs
  --all               نزّل كل العناصر (~1.3 GB) إلى \$DEST
  --folders           نزّل المجلدات الكاملة (يحتاج rclone؛ gdown ما بينزّل مجلدات)
  <key>               نزّل عنصر واحد بالاسم من القائمة
  --help              هاي الرسالة

  DEST=$DEST
  RCLONE_REMOTE=$RCLONE_REMOTE
EOF
}

require_tool() {
  if command -v gdown >/dev/null 2>&1; then echo gdown
  elif command -v rclone >/dev/null 2>&1; then echo rclone
  else
    echo "!! ما في gdown ولا rclone. ثبّت واحد:" >&2
    echo "   pip install -U gdown    # الأسهل" >&2
    echo "   # أو rclone config ثم RCLONE_REMOTE=اسمك" >&2
    exit 1
  fi
}

list_items() {
  printf '%-28s %-12s %s\n' "KEY" "SIZE" "NAME / DRIVE ID"
  for row in "${ITEMS[@]}"; do
    IFS='|' read -r key id name <<<"$row"
    printf '%-28s %-12s %s\n' "$key" "" "$name"
    printf '%-28s %-12s https://drive.google.com/file/d/%s/view\n\n' "" "" "$id"
  done
  echo "---- مجلدات (تحتاج rclone) ----"
  for row in "${FOLDERS[@]}"; do
    IFS='|' read -r key id label <<<"$row"
    printf '%-28s %s  https://drive.google.com/drive/folders/%s\n' "$key" "$label" "$id"
  done
}

download_one() {
  local id="$1" name="$2" tool="$3"
  mkdir -p "$DEST"
  if [[ "$tool" == "gdown" ]]; then
    gdown --id "$id" -O "$DEST/$name"
  else
    rclone copyto "$RCLONE_REMOTE:$id" "$DEST/$name" 2>/dev/null \
      || rclone copy "$RCLONE_REMOTE:$id" "$DEST" --drive-root-folder-id "$id"
  fi
}

cmd="${1:---help}"
case "$cmd" in
  --help|-h|help) usage ;;
  --list|-l) list_items ;;
  --all)
    tool="$(require_tool)"
    for row in "${ITEMS[@]}"; do
      IFS='|' read -r key id name <<<"$row"
      echo "==> [$key] $name"
      download_one "$id" "$name" "$tool" || echo "   !! فشل $key (شيك الصلاحيات أو الاسم)"
    done
    echo "خلص. الملفات في: $DEST"
    ;;
  --folders)
    if ! command -v rclone >/dev/null 2>&1; then
      echo "!! تنزيل المجلدات يحتاج rclone: rclone config" >&2; exit 1
    fi
    for row in "${FOLDERS[@]}"; do
      IFS='|' read -r key id label <<<"$row"
      echo "==> [$key] $label"
      mkdir -p "$DEST/$key"
      rclone copy --drive-root-folder-id "$id" "$RCLONE_REMOTE:" "$DEST/$key" -P \
        || echo "   !! فشل $key — جرّب gdown على الملفات المنفردة"
    done
    ;;
  *)
    tool="$(require_tool)"
    found=0
    for row in "${ITEMS[@]}"; do
      IFS='|' read -r key id name <<<"$row"
      if [[ "$key" == "$cmd" ]]; then download_one "$id" "$name" "$tool"; found=1; fi
    done
    [[ $found -eq 1 ]] || { echo "!! مفتاح غير معروف: $cmd (جرّب --list)" >&2; exit 2; }
    ;;
esac
