#!/usr/bin/env bash
# One-time setup per workspace for analyze.py. Needs Python 3.10+, ffmpeg, curl. Usage: bash setup.sh [DIR]   (default ~/.rsm)
set -euo pipefail
D="${1:-$HOME/.rsm}"; mkdir -p "$D/models"; cd "$D"
[ -x venv/bin/python ] || python3 -m venv venv
venv/bin/pip install -q numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 librosa==1.1.0 praat-parselmouth==0.4.7 pyloudnorm==0.2.0 opencv-python==5.1.0.95 scenedetect==0.7.4 pillow==13.0.0 sherpa-onnx==2.0.4   # versions tested 27 Dec 2026
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
get(){                                                                    # unpack beside the target and rename at the end: an interrupted download never counts as finished
  [ -e "models/$2" ] && return 0
  t="models/.part-$2"; rm -rf "$t"; mkdir -p "$t"; curl -sSfL --retry 3 -o "$t/file" "$1"
  case "$1" in *.tar.bz2) tar xjf "$t/file" -C "$t"; mv "$t/$2" "models/$2";; *) mv "$t/file" "models/$2";; esac; rm -rf "$t"
}
get $R/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 & P1=$!   # English speech to text with word times (NVIDIA Parakeet, CC-BY-4.0)
get $R/source-separation-models/sherpa-onnx-spleeter-2stems-fp16.tar.bz2 sherpa-onnx-spleeter-2stems-fp16 & P2=$!   # voice / background split (Spleeter, MIT)
get $R/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx spk.onnx & P3=$!   # voice similarity (WeSpeaker)
for p in $P1 $P2 $P3; do wait "$p" || { echo "a download failed, run this script again"; exit 1; }; done
ls models; echo "ready: RSM_HOME=$D"
