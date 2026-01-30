# Whisper 文件后续用途详解

## 🎯 一句话总结

Whisper 生成的 3 个文件在后续流程中的用途：
- **_whisper.txt** → 场景拆分（analyze_scenes.py 的备用文本源）
- **_whisper.srt** → 不使用（仅保留）
- **_whisper.json** → 字幕优化（refine_subtitles.py 的主数据源）⭐

---

## 📊 3个文件的后续使用详情

### 文件 1：_whisper.txt（纯文本）

#### 使用场景
```
步骤：场景拆分
脚本：analyze_scenes.py
```

#### 代码位置
```python
# analyze_scenes.py 第58-68行
paths = get_script_paths(script_id)
transcript_path = paths["copy_refined"]

# 如果 refined.txt 不存在，回退到 whisper.txt
if not transcript_path.exists():
    transcript_path = paths["copy_whisper"]  # 👈 使用 _whisper.txt
    
with open(transcript_path, 'r', encoding='utf-8') as f:
    text = f.read()  # 读取文案内容
```

#### 用途
1. **作为场景拆分的文本输入**
   - 调用 Poe API 进行场景拆分
   - 生成 `_scenes.json`
   
2. **作为备用文本源**
   - 优先使用 `_refined.txt`（DeepSeek 优化后）
   - 如果 `_refined.txt` 不存在，才使用 `_whisper.txt`

#### 流程示意
```
_whisper.txt
    ↓
analyze_scenes.py（场景拆分）
    ↓
调用 Poe API
    ↓
生成 _scenes.json
    ↓
后续生成图片（jimeng_client.py）
```

#### 重要性
```
⭐⭐ 重要（但通常被 refined.txt 替代）
```

---

### 文件 2：_whisper.srt（SRT 字幕）

#### 使用场景
```
❌ 不使用
```

#### 代码搜索结果
```bash
# 搜索结果显示：
# 只有 transcribe_whisper.py 生成它，没有其他脚本读取它
```

#### 用途
```
⚠️ 仅作为中间产物保留
- 不被任何后续脚本使用
- 可能用于手动检查 Whisper 转录质量
- 可以删除（但建议保留用于调试）
```

#### 为什么不用？
```
原因1：断句太短（每段不超过9个字）
原因2：有识别错误（需要 DeepSeek 优化）
原因3：已被 _whisper.json 替代（JSON 格式更易处理）

结论：_whisper.json 已经包含了所有信息，SRT 格式冗余
```

#### 重要性
```
⭐ 不重要（可选）
```

---

### 文件 3：_whisper.json（结构化数据）⭐ 核心

#### 使用场景
```
步骤：字幕优化
脚本：refine_subtitles.py
```

#### 代码位置
```python
# refine_subtitles.py 第143行
paths = get_script_paths(script_id)
input_json = paths["caption_whisper_json"]  # 👈 读取 _whisper.json

# 第69-73行：读取数据
with open(input_json, 'r', encoding='utf-8') as f:
    data = json.load(f)
    raw_text = data.get("full_text", "")      # 提取完整文本
    segments = data.get("segments", [])       # 提取时间轴数据
```

#### 用途

##### 1️⃣ 提取 full_text（完整文本）
```python
raw_text = data.get("full_text", "")
# "1979年4月的一个清晨,美国复科专家乔丹·菲利普斯..."
```

**用于**：
- 发送给 DeepSeek API 进行文本优化
- 修正识别错误（"复科" → "妇科"）
- 优化断句（语义完整）

---

##### 2️⃣ 提取 segments（时间轴数据）
```python
segments = data.get("segments", [])
# [
#   {"id": 1, "start": 0.0, "end": 2.229, "text": "1979年4月的一个清晨,"},
#   {"id": 2, "start": 2.229, "end": 4.114, "text": "美国复科专家乔丹·菲利"},
#   ...
# ]
```

**用于**：
- **保留精确的时间轴**（start/end）
- 将 DeepSeek 优化后的文本映射回时间轴
- 生成 `_refined.json`（优化文本 + 原始时间轴）

---

#### 完整流程
```
_whisper.json
    ↓
refine_subtitles.py
    ├─ 提取 full_text → 发送给 DeepSeek API
    │                  ↓
    │              优化后的文本（修正错误 + 重新断句）
    │                  ↓
    └─ 提取 segments → 保留时间轴 + 映射优化文本
                       ↓
                  生成 _refined.json（优化后的时间轴数据）
                  生成 _refined.txt（优化后的断句文本）
                       ↓
                  后续使用：
                  ├─ _refined.json → compose_video.py（计算图片时长）
                  └─ _refined.txt + _refined.json → rebuild_srt.py（生成最终字幕）
```

#### 重要性
```
⭐⭐⭐ 极其重要（核心数据源）
```

---

## 🔄 完整的文件流转图

### 阶段1：Whisper 转录
```
音频文件 (AITSmx000087.mp3)
    ↓
【Whisper 转录】transcribe_whisper.py
    ↓
生成 3 个文件：
    ├─ _whisper.txt   (纯文本)
    ├─ _whisper.srt   (SRT字幕) ❌ 不用
    └─ _whisper.json  (JSON数据) ⭐ 核心
```

---

### 阶段2：字幕优化
```
_whisper.json
    ↓
【DeepSeek 优化】refine_subtitles.py
    ├─ 读取 full_text → 修正识别错误
    └─ 读取 segments → 保留时间轴
    ↓
生成 2 个文件：
    ├─ _refined.json  (优化后的时间轴数据)
    └─ _refined.txt   (优化后的断句文本)
```

---

### 阶段3：场景拆分
```
_refined.txt（优先）或 _whisper.txt（备用）
    ↓
【场景拆分】analyze_scenes.py
    ↓
调用 Poe API
    ↓
生成 _scenes.json
```

---

### 阶段4：图片生成
```
_scenes.json
    ↓
【生成图片提示词】analyze_scenes.py
    ↓
【调用即梦 API】jimeng_client.py
    ↓
生成图片（保存到 images 目录）
```

---

### 阶段5：重建字幕
```
_refined.json + _refined.txt
    ↓
【重建 SRT】rebuild_srt.py
    ↓
生成 _final.srt（最终字幕）
```

---

### 阶段6：合成视频
```
_refined.json + _final.srt + 图片 + 音频
    ↓
【合成视频】compose_video.py
    ├─ 读取 _refined.json（计算图片时长）
    └─ 烧录 _final.srt（显示字幕）
    ↓
生成最终视频 (AITSmx000087.mp4)
```

---

## 📋 3个文件的使用对比表

| 文件 | 被哪个脚本使用 | 用途 | 优先级 | 可删除 |
|------|--------------|------|--------|--------|
| **_whisper.txt** | analyze_scenes.py | 场景拆分（备用） | 第2选择 | ⚠️ 不建议 |
| **_whisper.srt** | 无 | 仅保留 | - | ✅ 可以 |
| **_whisper.json** | refine_subtitles.py | 字幕优化（核心） | ⭐ 必需 | ❌ 不可 |

---

## 🎯 关键总结

### 最重要的文件
```
⭐⭐⭐ _whisper.json
```

**原因**：
- ✅ 是 `refine_subtitles.py` 的唯一数据源
- ✅ 包含完整文本 + 精确时间轴
- ✅ 所有后续步骤都依赖它的产物（_refined.json）

---

### _whisper.txt 的作用
```
⭐⭐ _whisper.txt（重要但非首选）
```

**用途**：
- ✅ 场景拆分的备用文本源
- ✅ 通常被 `_refined.txt` 替代
- ✅ 如果跳过 DeepSeek 优化，它会被使用

**使用场景**：
```bash
# 场景1：正常流程（优先使用 refined.txt）
python transcribe_whisper.py AITSmx000087    # 生成 _whisper.txt
python refine_subtitles.py AITSmx000087      # 生成 _refined.txt ✅
python analyze_scenes.py AITSmx000087        # 使用 _refined.txt ✅

# 场景2：跳过优化（回退到 whisper.txt）
python transcribe_whisper.py AITSmx000087    # 生成 _whisper.txt
# (跳过 refine_subtitles.py)
python analyze_scenes.py AITSmx000087        # 使用 _whisper.txt ⚠️
```

---

### _whisper.srt 的作用
```
⭐ _whisper.srt（可选）
```

**用途**：
- ❌ 不被任何脚本使用
- ⚠️ 仅用于手动检查 Whisper 质量
- ✅ 可以安全删除

---

## 🔍 常见问题

### Q1：如果删除 _whisper.txt 会怎样？
**A**：通常不影响，因为会使用 `_refined.txt`。

**但是**：
- 如果你跳过了 `refine_subtitles.py`
- 那么 `analyze_scenes.py` 会因找不到文本而报错

**建议**：保留它作为备份

---

### Q2：如果删除 _whisper.json 会怎样？
**A**：❌ **严重影响**！

**后果**：
- `refine_subtitles.py` 无法运行（找不到输入文件）
- 无法生成 `_refined.json` 和 `_refined.txt`
- 整个流程中断

**建议**：**绝对不能删除**

---

### Q3：如果删除 _whisper.srt 会怎样？
**A**：✅ 完全不影响

**原因**：
- 没有任何脚本读取它
- 仅作为中间产物保留

**建议**：可以删除，但建议保留用于调试

---

### Q4：这3个文件会被覆盖吗？
**A**：会！如果你重新运行 `transcribe_whisper.py`

```bash
# 第1次运行
python transcribe_whisper.py AITSmx000087
# 生成 _whisper.txt, _whisper.srt, _whisper.json

# 第2次运行（会覆盖）
python transcribe_whisper.py AITSmx000087
# 覆盖 _whisper.txt, _whisper.srt, _whisper.json ⚠️
```

**注意**：
- 如果你手动修改了这些文件
- 重新运行会丢失修改
- 建议备份或重命名

---

## 📝 推荐工作流

### 标准流程（推荐）
```bash
# 1. Whisper 转录
python transcribe_whisper.py AITSmx000087
# 生成：_whisper.txt, _whisper.srt, _whisper.json ✅

# 2. DeepSeek 优化
python refine_subtitles.py AITSmx000087
# 读取：_whisper.json ✅
# 生成：_refined.txt, _refined.json ✅

# 3. 场景拆分
python analyze_scenes.py AITSmx000087
# 读取：_refined.txt（优先）或 _whisper.txt（备用）✅
# 生成：_scenes.json ✅

# 4. 生成图片
python jimeng_client.py AITSmx000087
# 读取：_scenes.json ✅

# 5. 重建字幕
python rebuild_srt.py AITSmx000087
# 读取：_refined.json + _refined.txt ✅
# 生成：_final.srt ✅

# 6. 合成视频
python compose_video.py AITSmx000087 --vertical
# 读取：_refined.json + _final.srt + 图片 + 音频 ✅
# 生成：AITSmx000087.mp4 ✅
```

---

### 快速流程（跳过优化）⚠️ 不推荐
```bash
# 1. Whisper 转录
python transcribe_whisper.py AITSmx000087

# 2. 直接场景拆分（使用 _whisper.txt）
python analyze_scenes.py AITSmx000087

# 问题：
# - 文本有识别错误
# - 没有 _refined.json（无法计算图片时长）
# - 无法合成视频
```

---

## 🎯 总结

### 3个文件的命运

| 文件 | 后续用途 | 被替代者 | 最终去向 |
|------|---------|---------|---------|
| **_whisper.txt** | 场景拆分（备用） | → _refined.txt | 保留 |
| **_whisper.srt** | 无 | → _final.srt | 可删 |
| **_whisper.json** | 字幕优化（核心） | → _refined.json | 保留⭐ |

### 核心要点
1. **_whisper.json 最重要**，是整个优化流程的起点
2. **_whisper.txt 有备用价值**，但通常被 refined.txt 替代
3. **_whisper.srt 基本不用**，可以删除

### 推荐做法
- ✅ 保留所有 Whisper 文件（用于调试）
- ✅ 始终运行 `refine_subtitles.py`（生成优化版本）
- ✅ 使用 refined 版本的文件，而非 whisper 版本
