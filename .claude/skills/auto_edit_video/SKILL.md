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
---

# 自动化视频剪辑工具

此技能通过 AI 流程将原始视频转化为全新的视觉作品。

## 核心原则

请严格安装下面的工作流程来执行，不要遗漏任何一个步骤。

> **⚠️ 重要：Windows 环境**
> - 本项目运行在 **Windows** 系统上
> - 所有命令必须使用 **PowerShell 语法**，不要使用 Bash/Linux 语法
> - 路径使用 Windows 格式：`D:\channel\video_projects\2nd_video\`
> - 执行 Python 脚本时直接使用：`python scripts/xxx.py`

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
   - 确认 `.env` 中的 `POE_API_KEY`和 `JIMENG_SESSION_ID` 已填写。
   - 确认 `DEEPSEEK_API_KEY`（字幕优化）已配置（如使用字幕优化功能）。

4. **网络环境检查 (关键)**
   - 确认是否能访问 Poe API 或 Gemini API (若不能访问，需检查 `.env` 中的 `http_proxy` 设置)。

5. **核心依赖库验证**
   ```bash
   python -c "import openai; import faster_whisper; print('核心库加载成功')"
   ```

6. 目录结构确认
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

**规则**：


**输入类型自动检测**：
1. 优先检测 `raw_materials/audios/` 是否有音频文件
2. 若无音频，检测 `raw_materials/videos/` 是否有视频文件
3. 若两者都有，**优先选择音频**
4. 使用找到的文件名（不含后缀）作为 `script_id`

**输入类型判断**：
- **视频输入**: `raw_materials/videos/` 下的视频文件 → 需要提取音频
- **音频输入**: `raw_materials/audios/` 下的音频文件 → 跳过提取，直接转录

#### 阶段2执行流程，严格按顺序执行5个步骤：
1. **提取音频**: `scripts/extract_audio.py <script_id>`
   - 注意：脚本会自动从 `raw_materials/videos/{script_id}.mp4` 查找视频。
   - 输出：`raw_materials/audios/{script_id}.mp3`

2. **Whisper 转录**: `scripts/transcribe_whisper.py <script_id>`
   - 输出：`captions/{id}_whisper.json`（分词级时间轴）

3. **语义断句优化**: `scripts/refine_subtitles.py <script_id>`
   - 调用 DeepSeek 纠错并按语义断句（每行 ≤15 字）
   - 输出：`copys/{id}_refined.txt`

4. **构建词级时间字典**: `scripts/build_word_dict.py <script_id>` ⚠️ 关键步骤
   - 将优化后的断句映射回 Whisper 的分词时间轴
   - 输出：`captions/{id}_refined.json`（含 `segment_mode: word_level_refined`）

5. **重建字幕**: `scripts/rebuild_srt.py <script_id>`
   - 基于词级时间字典和优化断句生成精确 SRT
   - 输出：`captions/{id}_final.srt`


---

### 阶段 3: 分镜分析与提示词生成

**目标**: 使用 Poe API 分析文案，生成油画风分镜提示词。

1. **推荐方式**: 运行 `scripts/analyze_scenes.py`（使用 Poe API，两步分离流程）。
   - 步骤 1: 场景拆分（使用 `PROMPTS/prompt_scene_split.md`）
   - 步骤 2: 生成生图提示词（使用 `PROMPTS/prompt_image_generation.md`）
   - 输出路径：`raw_materials/copys/{id}_scenes.json`

2. **生图提示词合规检查**: 运行 `scripts/compliance_check.py <script_id>`
   - 读取 `references/compliance.md` 中的《即梦AI社区自律公约》作为合规标准
   - 自动检测并修正可能触发平台违规的提示词
   - 检查项包括：暴力血腥、色情低俗、政治敏感、医疗违规、未成年人保护等
   - 通过"柔性化处理"将危险词汇转化为意象化表达
   - 输出：更新后的 `{id}_scenes.json`（包含合规检查结果）

   > **⚠️ 重要**：如果有场景被标记为 `blocked`，需人工修改后重新运行此步骤。

---

### 阶段 4: AI 图像生成

**目标**: 调用即梦 API 生成高质量分镜图片。

#### 阶段4执行流程，严格按顺序执行5个步骤：
1. 从用户输入的指令中或者文案中提取全局唯一的书名（不含书名号等任何符号）。
2. 运行 `scripts/generate_images.py <script_id> --book-name <书名>`。
3. 生图参数设定：
   - **尺寸**: 4:3
   - **分辨率**: 2K
   - **风格**: 油画风
4. 脚本会自动在 `assets/` 目录下查找对应的书籍图片，flag=1 的分镜会使用书籍图片作为参考图。
5. 图片保存至 `raw_materials/images/{id}/`。

---

### 阶段 5: 视频合成

**目标**: 将图片、音频和字幕合成最终视频。

#### 阶段5执行流程，严格按顺序执行4个步骤：
1. 运行 `scripts/compose_video.py <script_id> --vertical --book <书名>`.
2. 参数：
   - `--vertical`, `-v`: 生成 9:16 竖屏视频
   - `--book`, `-b`: 从配置中加载对应书籍的文案
3. 逻辑：
   - 将图片序列转为视频流。
   - 结合 `raw_materials/audios/` 中的原声。
   - 烧录 `raw_materials/captions/` 中的字幕。
4. 输出至 `finals/` 目录。

---

### 阶段 6: 结果交付

1. 展示生成的视频路径。
2. 简要说明处理过程中的关键点。