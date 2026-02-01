# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个 AI 驱动的自动化视频剪辑工具。主要功能是将口播视频或长视频自动转化为带有 AI 生成画面的新视频。工作流程：提取音频 → Whisper 转录 → Poe API 分析分镜 → 即梦 API 生图 → FFmpeg 合成最终视频。

## 环境准备

### 系统依赖
- **FFmpeg**: 需要安装到 `C:\ffmpeg\bin\` 或项目的 `tools\ffmpeg\` 目录
  ```bash
  C:\ffmpeg\bin\ffmpeg.exe -version  # 验证安装
  ```

### Python 依赖
```bash
pip install -r requirements.txt
```

### 环境变量 (.env)
```
# 必需
POE_API_KEY=your_poe_api_key_here        # 分镜分析（必须）
JIMENG_SESSION_ID=your_jimeng_session_id # 即梦生图（必须）

# 必须 DeepSeek 字幕优化
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://maas-api.lanyun.net/v1
DEEPSEEK_MODEL=/maas/deepseek-ai/DeepSeek-V3.2

# 必须 Poe API 配置
POE_BASE_URL=https://api.poe.com/v1
POE_BOT_NAME=Claude-3.5-Sonnet

# 必须 生图参数
JIMENG_MODEL=jimeng-4.0
JIMENG_RATIO=4:3
JIMENG_RESOLUTION=2k
```

## 目录结构

```
2nd_video/
├── PROMPTS/                    # AI 提示词
│   ├── prompt_scene_split.md   # 场景拆分提示词
│   ├── prompt_image_generation.md # 生图提示词
│   ├── refine_subtitles.md     # 字幕优化
│   └── archive/                # 归档旧版提示词
│
├── raw_materials/              # 原始素材及中间产物
│   ├── audios/                 # {script_id}.mp3
│   ├── captions/               # 字幕文件
│   ├── copys/                  # 文案和分镜 JSON
│   ├── images/                 # AI 生成图片（按 script_id 分目录）
│   └── videos/                 # 原始视频
│
├── finals/                     # 最终输出 {script_id}_final.mp4
│
├── docs/                       # 项目文档
│   ├── vertical_video/         # 竖屏视频相关
│   ├── api/                    # API 集成说明
│   └── optimization/           # 优化记录
│
├── archive/                    # 归档文件
│
└── .claude/skills/auto_edit_video/
    ├── SKILL.md                # 详细工作流程
    ├── scripts/                # 核心脚本
    ├── assets/                 # 书籍封面图
    ├── video_text_config.json  # 书籍配置（标题、副标题、免责声明）
    ├── docs/                   # 脚本说明文档
    ├── tests/                  # 测试脚本
    └── archive/                # 备份文件
```

## 快速开始

### 执行自动剪辑指令

```
请执行自动视频剪辑：
- script_id: AITSlyx002974
- 书名：抗炎食物
```

### 工作流程概览

| 阶段 | 脚本 | 关键参数 |
|------|------|----------|
| 1 | extract_audio.py | script_id |
| 2 | transcribe_whisper.py | script_id |
| 2.1 | refine_subtitles.py | script_id |
| 2.2 | rebuild_srt.py | script_id |
| 3 | analyze_scenes.py | script_id, --book |
| 4 | generate_images.py | script_id, **--book-name** |
| 5 | compose_video.py | script_id, --book, --vertical |

### 关键参数说明

- `--book-name` / `--book`: 书名（用于参考图和视频文案）
- `--vertical` / `-v`: 生成 9:16 竖屏视频

## 架构说明

### 统一路径管理 (utils.py)

```python
from utils import get_project_root, get_script_paths, get_env, FFMPEG_CMD

# FFmpeg 路径优先级：
# 1. 项目本地: tools/ffmpeg/...
# 2. 系统安装: C:/ffmpeg/bin/ffmpeg.exe
# 3. PATH 环境变量
```

### 参考图功能 (flag=1)

当分镜 JSON 中 `flag=1` 时，`generate_images.py` 会：
1. 在 `assets/` 目录查找对应书籍图片
2. 使用图生图模式替换画面中的书籍

### 竖屏视频 (vertical_layout.py)

- 支持 9:16 比例，1080x1920 分辨率
- 从 `video_text_config.json` 读取标题、副标题、免责声明
- 自动添加动效（zoompan）和字幕样式

## 技术栈

- **转录**: faster-whisper (GPU) / openai-whisper (CPU)
- **分镜**: Poe API (Claude/GPT-4)
- **字幕优化**: DeepSeek API
- **生图**: 即梦 API (jimeng-4.0)，支持文生图和图生图
- **合成**: FFmpeg
- **配置**: python-dotenv