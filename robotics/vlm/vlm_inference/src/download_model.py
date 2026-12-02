"""Explicit download for the Python and C++ SmolVLM backends."""
import os
from pathlib import Path
from huggingface_hub import hf_hub_download, snapshot_download

root = Path(__file__).resolve().parents[1] / 'model' / 'pretrained'
mode = os.environ.get('MODE') or 'all'
if mode not in ('all', 'python', 'cpp'):
    raise SystemExit('MODE must be all, python or cpp')
if mode in ('all', 'python'):
    folder = root/'python'
    snapshot_download('HuggingFaceTB/SmolVLM-256M-Instruct', local_dir=folder,
                      allow_patterns=['*.json', '*.safetensors', '*.model', '*.txt', '*.jinja'])
    (folder/'.download-complete').touch()
    print('Python weights:', folder)
if mode in ('all', 'cpp'):
    folder = root/'cpp'
    for filename in ('SmolVLM-256M-Instruct-Q8_0.gguf', 'mmproj-SmolVLM-256M-Instruct-Q8_0.gguf'):
        print(hf_hub_download('ggml-org/SmolVLM-256M-Instruct-GGUF', filename=filename, local_dir=folder))
