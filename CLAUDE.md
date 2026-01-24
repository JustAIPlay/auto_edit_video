# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个 AI 驱动的自动化视频剪辑工具。主要功能是将口播视频或长视频自动转化为带有 AI 生成画面的新视频。工作流程：提取音频 → Whisper 转录 → Gemini 分析分镜 → 即梦 API 生图 → FFmpeg 合成最终视频。

## 环境准备

### 系统依赖
- **FFmpeg**: 必须在系统 PATH 中可用（用于视频/音频处理）
  ```bash
  ffmpeg -version  # 验证安装
  ```

### Python 依赖
```bash
pip install -r requirements.txt
```

### 环境变量 (.env)
```
# 必需
GEMINI_API_KEY=your_gemini_api_key_here
JIMENG_SESSION_ID=your_jimeng_session_id_here

# 可选 - 模型配置
GEMINI_MODEL=gemini-2.0-pro-exp-02-05
JIMENG_MODEL=jimeng-4.0
JIMENG_RATIO=4:3
JIMENG_RESOLUTION=2k
```

## 目录结构

```
raw_materials/              # 原始素材及中间产物目录
  ├── audios/               # 提取的音频 ({script_id}.mp3)
  ├── captions/             # SRT 字幕 ({script_id}.srt)
  ├── copys/                # 转录文本 ({script_id}.txt) 和分镜 JSON ({script_id}_scenes.json)
  ├── images/               # AI 生成的图片（按 script_id 分文件夹）
  └── videos/               # 原始视频输入目录

finals/                     # 最终成品输出目录 ({script_id}_final.mp4)

.claude/skills/auto_edit_video/scripts/  # 核心处理脚本
```

## 工作流程

项目采用 5 阶段流水线架构，所有脚本基于 `script_id`（项目标识符）管理文件：

| 阶段 | 脚本 | 输入 | 输出 |
|------|------|------|------|
| 1 | extract_audio.py | 视频文件 | raw_materials/audios/{id}.mp3 |
| 2 | transcribe_whisper.py | script_id | captions/{id}.srt, copys/{id}.txt |
| 3 | analyze_gemini.py | script_id | copys/{id}_scenes.json |
| 4 | generate_images.py | script_id | images/{id}/scene_*.png |
| 5 | compose_video.py | script_id | finals/{id}_final.mp4 |

### 运行各阶段脚本

```bash
# 所有脚本都在项目根目录执行，使用 script_id 作为参数

# 阶段1: 提取音频 (需手动指定视频路径)
python .claude/skills/auto_edit_video/scripts/extract_audio.py <video_path> <script_id>

# 阶段2-5: 使用 script_id 自动查找输入文件
python .claude/skills/auto_edit_video/scripts/transcribe_whisper.py <script_id>
python .claude/skills/auto_edit_video/scripts/analyze_gemini.py <script_id>
python .claude/skills/auto_edit_video/scripts/generate_images.py <script_id>
python .claude/skills/auto_edit_video/scripts/compose_video.py <script_id>
```

## 架构说明

### 数据流与文件定位

所有脚本通过 `script_id` 作为唯一标识符，自动定位输入/输出文件：

```
脚本通过 Path(__file__).parent.parent.parent.parent 定位项目根目录
  ↓
基于 script_id 构建文件路径:
  - 音频: raw_materials/audios/{script_id}.mp3
  - 文本: raw_materials/copys/{script_id}.txt
  - 分镜: raw_materials/copys/{script_id}_scenes.json
  - 图片: raw_materials/images/{script_id}/
  - 字幕: raw_materials/captions/{script_id}.srt
```

### Whisper 双引擎架构

`transcribe_whisper.py` 实现了智能降级策略：

1. **优先使用 faster-whisper** (GPU 加速)
   - 尝试 CUDA + float16 精度
   - 失败时降级到 CPU + int8 量化

2. **回退到 openai-whisper** (标准模式)
   - 当 faster-whisper 不可用时使用

输出三种格式：
- `copys/{id}.txt` - 纯文本
- `captions/{id}.srt` - 字幕（带时间线）
- `captions/{id}.json` - 结构化数据

### Gemini 分镜分析

`analyze_gemini.py` 的关键特性：

1. **Prompt 强制油画风格**
   - 统一视觉风格：Oil Painting Style
   - 电影感构图、高质量、艺术感

2. **输出格式处理**
   - 自动清理 markdown 代码块标记（```json）
   - 容错 JSON 解析

3. **模型可配置**
   - 默认: `gemini-2.0-pro-exp-02-05`
   - 通过 `GEMINI_MODEL` 环境变量覆盖

### jimeng_client.py 设计

即梦 API 客户端 (`scripts/jimeng_client.py`)：

- **环境变量搜索**: 向上递归查找项目根目录的 `.env` 文件
- **路径兼容**: Windows/Linux 路径自动处理
- **返回格式**: `[{'url': '...', 'local_path': '...', 'revised_prompt': '...'}]`
- **集成方式**: 被 `generate_images.py` 调用，生图后更新 scenes.json 添加图片路径

### FFmpeg 路径处理

Windows 平台特殊处理（`utils.py:format_ffmpeg_path()`）：
- 反斜杠转正斜杠
- 冒号转义 (`D:` → `D\:`) 用于 FFmpeg 滤镜

### 关键设计决策

1. **script_id 统一管理**: 所有中间文件通过 script_id 关联，便于追踪和重试
2. **模块化脚本**: 每个阶段独立脚本，支持单独调试和重试
3. **JSON 单一数据源**: scenes.json 同时存储分镜数据和图片路径
4. **智能降级**: Whisper GPU 失败自动切换 CPU

## 工具函数

`scripts/utils.py` 提供：

- `run_command(cmd, error_msg)` - 统一的命令行执行
- `format_ffmpeg_path(path)` - Windows FFmpeg 路径转义
- `check_env()` - 环境检查

## 技术栈

- **转录**: faster-whisper (GPU) / openai-whisper (CPU)
- **分镜**: Google Gemini (可配置模型)
- **生图**: 即梦 API (jimeng-4.0)
- **合成**: FFmpeg (subprocess 调用)
- **配置**: python-dotenv
