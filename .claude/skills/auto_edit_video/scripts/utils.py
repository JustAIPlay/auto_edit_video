import subprocess
import os
import sys
from pathlib import Path

def run_command(cmd, error_msg="命令执行失败"):
    """通用的命令行执行工具"""
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {error_msg}")
        print(f"错误详情: {e.stderr}")
        return None

def format_ffmpeg_path(path):
    """处理 Windows 下 FFmpeg 滤镜路径的特殊转义"""
    abs_path = str(Path(path).absolute()).replace("\\", "/")
    if ":" in abs_path:
        abs_path = abs_path.replace(":", "\\:")
    return abs_path

def check_env():
    """检查必要的工具是否安装"""
    if not run_command(['ffmpeg', '-version'], "未检测到 FFmpeg"):
        print("请先安装 FFmpeg 并添加到系统路径")
        return False
    return True