---
name: auto-edit-video
description: >
  自动化视频剪辑工具。从原始视频提取音频、通过 Whisper 转录文案、使用 Poe API 分析分镜并生成生图提示词、
  调用即梦 API 生图，最后合成包含新画面、原音频和字幕的新视频。
  使用场景：将口播视频或长视频自动转化为带有 AI 生成画面的新视频。
  关键词：自动剪辑、Whisper、Poe API、即梦 API、视频合成、ffmpeg
allowed-tools:
  - Read
  - Write
  - Bash
  - Glob
  - AskUserQuestion
---

# 自动化视频剪辑工具

此技能通过 AI 流程将原始视频转化为全新的视觉作品。

## 工作流程

你将按照以下 6 个阶段执行自动化剪辑任务：

### 阶段 1: 环境检测与准备

**目标**: 确保所有必需工具、API 配置和网络环境都已就绪。

1. **基础工具检查**
   - FFmpeg: `ffmpeg -version` (用于音视频处理)
   - Python: `python --version` (建议 3.10+)

2. **GPU 加速检查**
   - 运行 `python check_cuda.py` 确认 PyTorch 和 ctranslate2 是否能识别 RTX 4070 Ti SUPER。

3. **配置文件与 API 检查**
   - 检查根目录是否存在 `.env` 文件。
   - 确认 `.env` 中的 `POE_API_KEY`（推荐）或 `GEMINI_API_KEY`（已弃用）和 `JIMENG_SESSION_ID` 已填写。
   - 确认 `DEEPSEEK_API_KEY`（字幕优化）已配置（如使用字幕优化功能）。

4. **网络环境检查 (关键)**
   - 确认是否能访问 Poe API 或 Gemini API (若不能访问，需检查 `.env` 中的 `http_proxy` 设置)。

5. **核心依赖库验证**
   ```bash
   python -c "import google.generativeai; import faster_whisper; import cv2; print('核心库加载成功')"
   ```

3. 目录结构确认
   - **项目根目录**：使用当前工作目录（CWD），例如：`D:\work\ai\auto_edit_video`
   - 输入视频：`{CWD}/raw_materials/videos/`
   - 中间音频：`{CWD}/raw_materials/audios/`
   - 文本/文案：`{CWD}/raw_materials/copys/`
   - 生成图片：`{CWD}/raw_materials/images/`
   - 字幕文件：`{CWD}/raw_materials/captions/`
   - 最终视频：`{CWD}/finals/`

---

### 阶段 2: 音频提取与转录

**目标**: 从原视频提取音频，使用 Whisper 转录并优化字幕。

1. **提取音频**: `scripts/extract_audio.py <video_path> <script_id>`
   - 输出：`raw_materials/audios/{script_id}.mp3`

2. **Whisper 转录**: `scripts/transcribe_whisper.py <script_id>`
   - 输出：`captions/{id}_whisper.json`（字级时间轴）

3. **语义断句优化**: `scripts/refine_subtitles.py <script_id>`
   - 调用 DeepSeek 纠错并按语义断句（每行 ≤15 字）
   - 输出：`copys/{id}_refined.txt`

4. **重建字幕**: `scripts/rebuild_srt.py <script_id>`
   - 基于字级时间轴和优化断句生成 SRT
   - 输出：`captions/{id}_final.srt`

---

### 阶段 3: 分镜分析与提示词生成

**目标**: 使用 Poe API 分析文案，生成油画风分镜提示词。

1. **推荐方式**: 运行 `scripts/analyze_scenes.py`（使用 Poe API，两步分离流程）。
   - 步骤 1: 场景拆分（使用 `PROMPTS/prompt_scene_split.md`）
   - 步骤 2: 生成生图提示词（使用 `PROMPTS/prompt_image_generation.md`）
   - 输出路径：`raw_materials/copys/{id}_scenes.json`
   
2. **旧版方式**（已弃用）: 运行 `scripts/analyze_gemini.py`。
   - 模型：`gemini-2.5-pro`（已弃用，推荐使用 Poe API）
   - 风格：统一设定为 **【油画风 (Oil Painting Style)】**
   - 输出路径：`raw_materials/copys/{id}_scenes.json`

---

### 阶段 4: AI 图像生成

**目标**: 调用即梦 API 生成高质量分镜图片。

1. 运行 `scripts/generate_images.py`。
2. 生图参数设定：
   - **尺寸**: 4:3
   - **分辨率**: 2K
   - **风格**: 油画风
3. 图片保存至 `raw_materials/images/{id}/`。

---

### 阶段 5: 视频合成

**目标**: 将图片、音频和字幕合成最终视频。

1. 运行 `scripts/compose_video.py`。
2. 逻辑：
   - 将图片序列转为视频流。
   - 结合 `raw_materials/audios/` 中的原声。
   - 烧录 `raw_materials/captions/` 中的字幕。
3. 输出至 `finals/` 目录。

---

### 阶段 6: 结果交付

1. 展示生成的视频路径。
2. 简要说明处理过程中的关键点。