r"""Minimal Google Colab GPU/CPU POC verification script.

Usage:
    .\.venv\Scripts\colab.exe run --gpu T4 examples\poc_gpu_check.py
    # Or fallback to CPU if GPU quota is temporarily unavailable:
    .\.venv\Scripts\colab.exe run examples\poc_gpu_check.py
"""

import os
import platform
import sys


def main() -> None:
    print("=== Google Colab Runtime POC Check ===")
    print(f"Python   : {sys.version.split()[0]}")
    print(f"Platform : {platform.platform()}")
    print(f"CWD      : {os.getcwd()}")
    print(f"CPU Cores: {os.cpu_count()}")

    try:
        import torch

        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"GPU      : {gpu_name} ({vram_gb:.1f} GB VRAM)")
            # Minimal tensor op to prove CUDA execution works end-to-end
            x = torch.randn((2048, 2048), device="cuda")
            y = (x @ x).mean().item()
            print(f"CUDA Op  : OK (2048x2048 matmul mean={y:.6f})")
        else:
            print("GPU      : None (CPU runtime)")
    except ImportError:
        print("GPU      : PyTorch not installed in this runtime")

    print("=== POC Complete (colab run will auto-terminate this runtime) ===")


if __name__ == "__main__":
    main()
