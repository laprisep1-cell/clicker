set -e
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi opencv-python-headless numpy scipy pyworld setuptools
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || curl -fsSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
