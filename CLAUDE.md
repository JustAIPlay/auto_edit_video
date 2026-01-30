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

# 可选 - Poe API 分镜分析（推荐，替代 Gemini）
POE_API_KEY=your_poe_api_key_here
POE_BASE_URL=https://api.poe.com/v1
POE_BOT_NAME=Claude-3.5-Sonnet

# 可选 - DeepSeek 字幕优化（如不使用字幕优化功能可不配置）
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://maas-api.lanyun.net/v1
DEEPSEEK_MODEL=/maas/deepseek-ai/DeepSeek-V3.2

# 可选 - 模型配置
GEMINI_MODEL=gemini-2.0-pro-exp-02-05  # 已弃用，推荐使用 Poe API
JIMENG_MODEL=jimeng-4.0
JIMENG_RATIO=4:3
JIMENG_RESOLUTION=2k
```

## 目录结构

```
PROMPTS/                    # 【新增】AI 提示词统一管理文件夹
  ├── README.md             # 提示词索引和使用说明
  ├── prompt_scene_split.md              # 场景拆分提示词
  ├── prompt_image_generation.md         # 生图提示词生成
  ├── refine_subtitles.md                # 字幕优化主提示词
  ├── refine_subtitles_system.md         # 字幕优化系统提示
  └── scene_split_and_prompts_legacy.md  # 旧版提示词（已弃用）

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

项目采用 5 阶段流水线架构（含 2 个可选字幕优化步骤），所有脚本基于 `script_id`（项目标识符）管理文件：

| 阶段 | 脚本 | 输入 | 输出 |
|------|------|------|------|
| 1 | extract_audio.py | 视频文件 | raw_materials/audios/{id}.mp3 |
| 2 | transcribe_whisper.py | script_id | captions/{id}_whisper.srt/json, copys/{id}_whisper.txt |
| 2.1 (可选) | refine_subtitles.py | script_id | copys/{id}_refined.txt, captions/{id}_refined.json |
| 2.2 (可选) | rebuild_srt.py | script_id | captions/{id}_final.srt |
| 3 | **analyze_scenes.py** (新) | script_id | copys/{id}_scenes.json |
| 3-旧 | analyze_gemini.py (已弃用) | script_id | copys/{id}_scenes.json |
| 4 | generate_images.py | script_id | images/{id}/scene_*.png |
| 5 | compose_video.py | script_id | finals/{id}_final.mp4 |

### 运行各阶段脚本

```bash
# 所有脚本都在项目根目录执行，使用 script_id 作为参数

# 阶段1: 提取音频 (需手动指定视频路径)
python .claude/skills/auto_edit_video/scripts/extract_audio.py <video_path> <script_id>

# 阶段2: Whisper 转录
python .claude/skills/auto_edit_video/scripts/transcribe_whisper.py <script_id>

# 阶段2.1-2.2 (可选): 字幕优化 - 使用 DeepSeek 纠错并优化断句
python .claude/skills/auto_edit_video/scripts/refine_subtitles.py <script_id>
python .claude/skills/auto_edit_video/scripts/rebuild_srt.py <script_id>

# 阶段3: 分镜分析（推荐使用 Poe API）
python .claude/skills/auto_edit_video/scripts/analyze_scenes.py <script_id>

# 或使用旧版 Gemini（已弃用）
# python .claude/skills/auto_edit_video/scripts/analyze_gemini.py <script_id>

# 阶段4-5: 生图、合成
python .claude/skills/auto_edit_video/scripts/generate_images.py <script_id>
python .claude/skills/auto_edit_video/scripts/compose_video.py <script_id>
```

## 架构说明

### 统一路径和配置管理（重要！）

**所有脚本使用 `utils.py` 提供的统一管理函数**，避免路径计算不一致：

#### 核心函数

```python
from utils import get_project_root, get_script_paths, get_env

# 1. 获取项目根目录（从 scripts/ 到根目录: 4 级 parent）
PROJECT_ROOT = get_project_root()  # D:/channel/video_projects/2nd_video

# 2. 获取所有相关文件路径（基于 script_id）
paths = get_script_paths('test')
# 返回字典包含: video, audio, scenes, images_dir, final_video 等

# 3. 获取环境变量（自动加载 .env）
api_key = get_env("GEMINI_API_KEY")
```

#### 路径层级结构

```
scripts/                           # 脚本所在目录
  ↑ 1 级 parent
auto_edit_video/
  ↑ 2 级 parent
skills/
  ↑ 3 级 parent
.claude/
  ↑ 4 级 parent
2nd_video/                         # 项目根目录（PROJECT_ROOT）
```

#### 文件路径命名规范

基于 `script_id` 自动生成：
- 音频: `raw_materials/audios/{script_id}.mp3`
- Whisper 输出: `captions/{script_id}_whisper.srt/json`
- 优化文案: `copys/{script_id}_refined.txt`
- 分镜 JSON: `copys/{script_id}_scenes.json`
- 图片目录: `images/{script_id}/`
- 最终视频: `finals/{script_id}_final.mp4`

### Whisper 双引擎架构

`transcribe_whisper.py` 实现了智能降级策略：

1. **优先使用 faster-whisper** (GPU 加速)
   - 尝试 CUDA + float16 精度
   - 失败时降级到 CPU + int8 量化

2. **回退到 openai-whisper** (标准模式)
   - 当 faster-whisper 不可用时使用

输出三种格式：
- `copys/{id}_whisper.txt` - 纯文本
- `captions/{id}_whisper.srt` - 字幕（带时间线）
- `captions/{id}_whisper.json` - 结构化数据

### DeepSeek 字幕优化（可选）

`refine_subtitles.py` 和 `rebuild_srt.py` 提供字幕优化功能：

1. **refine_subtitles.py** - AI 纠错与断句
   - 使用 DeepSeek V3.2 纠正错别字
   - 语义优化断句（每行 ≤15 字）
   - 保持原文顺序和语义完整性
   - 输出: `{id}_refined.txt` 和 `{id}_refined.json`

2. **rebuild_srt.py** - 重建时间轴
   - 基于原始字级时间戳重建 SRT
   - 将优化后的断句映射回时间轴
   - 输出: `{id}_final.srt`

**环境变量配置**:
```
DEEPSEEK_API_KEY=your_key          # 必需
DEEPSEEK_BASE_URL=蓝云 MaaS URL    # 可选
DEEPSEEK_MODEL=DeepSeek-V3.2       # 可选
```

### Poe API 分镜分析（新）⭐

`analyze_scenes.py` 实现了**两步分离**的分镜分析：

**步骤 1: 场景拆分**
- 读取文案 → 调用 Poe API → 生成场景列表
- 使用独立的 `prompt_scene_split.md`
- 输出: 带序号的场景 JSON

**步骤 2: 生成生图提示词**
- 读取场景列表 → 调用 Poe API → 为每个场景生成提示词
- 使用独立的 `prompt_image_generation.md`
- 输出: 完整的 `scenes.json`（包含 prompt）

**关键特性**：
1. **两步分离**: 更好的错误隔离和调试能力
2. **Prompt 独立**: 易于优化和维护
3. **模型灵活**: 支持多种 AI 模型（Claude、GPT-4 等）
4. **中间结果**: 保存临时文件便于排查

**环境变量配置**:
```
POE_API_KEY=your_key               # 必需
POE_BASE_URL=https://api.poe.com/v1  # 可选
POE_BOT_NAME=Claude-3.5-Sonnet     # 可选
```

### Gemini 分镜分析（已弃用）

`analyze_gemini.py` 仍然可用，但推荐使用新的 `analyze_scenes.py`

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
- **分镜**: Poe API (Claude/GPT-4) / Gemini API (已弃用)
- **字幕优化**: DeepSeek API
- **生图**: 即梦 API (jimeng-4.0)
- **合成**: FFmpeg (subprocess 调用)
- **配置**: python-dotenv
- **提示词管理**: 统一存储在 `PROMPTS/` 文件夹