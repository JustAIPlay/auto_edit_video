import subprocess
import os
import sys
from pathlib import Path

# Get project root (from scripts/ directory, go up 4 levels to project root)
# scripts are at: .claude/skills/auto_edit_video/scripts/
# project root is at: the parent of .claude/
_SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = _SCRIPT_DIR.parent.parent.parent.parent

# Try to use local FFmpeg installation
FFMPEG_LOCAL_PATH = PROJECT_ROOT / "tools" / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffmpeg.exe"
FFMPEG_CMD = str(FFMPEG_LOCAL_PATH) if FFMPEG_LOCAL_PATH.exists() else "ffmpeg"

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

def get_ffmpeg_cmd():
    """获取 FFmpeg 命令路径（优先使用本地安装）"""
    if FFMPEG_LOCAL_PATH.exists():
        return str(FFMPEG_LOCAL_PATH)
    return "ffmpeg"

def check_env():
    """检查必要的工具是否安装"""
    ffmpeg_cmd = get_ffmpeg_cmd()
    if not run_command([ffmpeg_cmd, '-version'], "未检测到 FFmpeg"):
        print(f"请先安装 FFmpeg 到: {FFMPEG_LOCAL_PATH}")
        print("或运行: python tools/download_ffmpeg.py")
        return False
    return True