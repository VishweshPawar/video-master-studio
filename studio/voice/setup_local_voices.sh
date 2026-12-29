#!/usr/bin/env bash
# One-time setup in a Linux workspace (cloud chat). ~8 GB of downloads, needs ~4.5 GB free memory when the voice model runs.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p models cache src refs
command -v uv >/dev/null || pip install -q --break-system-packages uv
[ -d venv ] || uv venv -q --python 3.11 venv
uv pip install -q --python venv/bin/python "setuptools<81" numpy scipy soundfile librosa pyworld==0.3.5 onnxruntime faster-whisper huggingface_hub psutil pyloudnorm transformers tokenizers
if [ ! -x src/qwen3-tts-c/qwen_tts ]; then
  dpkg -s libopenblas-dev >/dev/null 2>&1 || apt-get install -y -q libopenblas-dev || true
  [ -d src/qwen3-tts-c ] || git clone -q https://github.com/gabriele-mastrapasqua/qwen3-tts src/qwen3-tts-c
  (cd src/qwen3-tts-c && git checkout -q ef339be58a778b062e1c14382347964552eae007 && make blas)
fi
H=venv/bin/hf
$H download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --local-dir models/qwen3-vd
$H download ResembleAI/chatterbox-turbo-ONNX --local-dir models/cbturbo
mkdir -p ../sound/models; M=../sound/models
[ -f $M/wav2vec2_int8.onnx ] || curl -sfL -o $M/wav2vec2_int8.onnx https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/onnx/model_quantized.onnx
[ -f $M/wav2vec2_fp32.onnx ] || curl -sfL -o $M/wav2vec2_fp32.onnx https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/onnx/model.onnx
[ -f $M/wav2vec2_vocab.json ] || curl -sfL -o $M/wav2vec2_vocab.json https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/vocab.json
pip install -q --break-system-packages numpy scipy soundfile onnxruntime pocketsphinx pyloudnorm pillow faster-whisper || true
echo READY
