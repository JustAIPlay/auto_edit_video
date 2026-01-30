# Whisper 转录生成文件说明

## 🎯 一句话总结

**Whisper 转录音频后会生成 3 个文件：**
1. `_whisper.txt` - 纯文本（在 copys 目录）
2. `_whisper.srt` - SRT 字幕文件（在 captions 目录）
3. `_whisper.json` - 结构化 JSON 数据（在 captions 目录）

---

## 📁 生成的文件清单

### 命令执行
```bash
python transcribe_whisper.py AITSmx000087
```

### 生成的文件

| 文件路径 | 文件类型 | 用途 | 大小示例 |
|---------|---------|------|---------|
| `raw_materials/copys/AITSmx000087_whisper.txt` | 纯文本 | 完整转录文本（无时间轴） | 1KB |
| `raw_materials/captions/AITSmx000087_whisper.srt` | SRT字幕 | 标准字幕格式（带时间轴） | 8KB |
| `raw_materials/captions/AITSmx000087_whisper.json` | JSON数据 | 结构化数据（程序使用） | 12KB |

---

## 📄 文件 1：_whisper.txt（纯文本）

### 文件位置
```
d:\channel\video_projects\2nd_video\raw_materials\copys\AITSmx000087_whisper.txt
```

### 文件内容示例
```txt
1979年4月的一个清晨,美国复科专家乔丹·菲利普斯把机票塞进公文包。妻子指着电视里播放的中国新闻叹气,那个地方连手术刀都缺,你去能做什么?她默默取出三台腹腔镜设备装箱。这些精密仪器在美国值20万美元,此刻却和方便面积在一起。那年她49岁...
```

### 特点
- ✅ 纯文本，无时间轴
- ✅ 全部内容连在一起
- ✅ 没有断句优化
- ❌ **有识别错误**（如："复科" 应该是 "妇科"）

### 用途
- ⚠️ **基本不使用**
- 仅供快速预览转录结果

### 生成代码（第166-169行）
```python
# 保存纯文本到 copys 目录
txt_path = paths["copy_whisper"]
with open(txt_path, "w", encoding="utf-8") as f:
    f.write(full_text)
```

---

## 📄 文件 2：_whisper.srt（SRT 字幕）

### 文件位置
```
d:\channel\video_projects\2nd_video\raw_materials\captions\AITSmx000087_whisper.srt
```

### 文件内容示例
```srt
1
00:00:00,000 --> 00:00:02,229
1979年4月的一个清晨,

2
00:00:02,229 --> 00:00:04,113
美国复科专家乔丹·菲利

3
00:00:04,113 --> 00:00:04,971
普斯把机票

4
00:00:04,971 --> 00:00:06,000
塞进公文包。
```

### 特点
- ✅ 标准 SRT 格式
- ✅ 带时间轴（精确到毫秒）
- ✅ 每段不超过 9 个字（代码中设置）
- ❌ **断句很短**（一句话被拆成多段）
- ❌ **有识别错误**（"复科" → "妇科"）

### 统计数据（AITSmx000087）
```
文件大小：约 8KB
字幕条数：65 条
总时长：103 秒
```

### 用途
- ⚠️ **中间产物，不直接使用**
- 会被 DeepSeek 进一步优化（→ `_refined.json`）
- 然后重建为 `_final.srt`（最终字幕）

### 生成代码（第259-264行）
```python
with open(srt_path, "w", encoding="utf-8") as f:
    for seg in structured_segments:
        # 写入 SRT
        start_str = format_timestamp(seg['start'])
        end_str = format_timestamp(seg['end'])
        f.write(f"{seg['id']}\n{start_str} --> {end_str}\n{seg['text']}\n\n")
```

---

## 📄 文件 3：_whisper.json（结构化数据）⭐ 最重要

### 文件位置
```
d:\channel\video_projects\2nd_video\raw_materials\captions\AITSmx000087_whisper.json
```

### 文件内容示例
```json
{
  "script_id": "AITSmx000087",
  "full_text": "1979年4月的一个清晨,美国复科专家...",
  "segments": [
    {
      "id": 1,
      "start": 0.0,
      "end": 2.229,
      "text": "1979年4月的一个清晨,"
    },
    {
      "id": 2,
      "start": 2.229,
      "end": 4.114,
      "text": "美国复科专家乔丹·菲利"
    },
    {
      "id": 3,
      "start": 4.114,
      "end": 4.971,
      "text": "普斯把机票"
    }
  ]
}
```

### 数据结构
```
{
  "script_id": "脚本ID",
  "full_text": "完整文本（无时间轴）",
  "segments": [
    {
      "id": 序号,
      "start": 开始时间（秒）,
      "end": 结束时间（秒）,
      "text": "这段文本"
    }
  ]
}
```

### 特点
- ✅ 标准 JSON 格式
- ✅ 带完整时间轴（精确到毫秒）
- ✅ **程序易读**（后续脚本都用它）
- ✅ 结构化数据
- ❌ 有识别错误（需要 DeepSeek 优化）

### 统计数据（AITSmx000087）
```
文件大小：约 12KB
segments 数量：65 个
时间范围：0.0 - 103.0 秒
```

### 用途 ⭐⭐⭐
1. **被 `refine_subtitles.py` 读取**
   - 提取 segments 的时间轴
   - 提取 full_text 给 DeepSeek 优化
   - 生成 `_refined.json`（时间轴不变，文本优化）

2. **间接影响后续所有步骤**
   - `_refined.json` → 用于计算图片时长
   - `_refined.json` + `_refined.txt` → 重建 `_final.srt`

### 生成代码（第266-273行）
```python
# 保存 JSON (包含完整的结构化数据，供 compose_video.py 使用)
output_data = {
    "script_id": script_id,
    "full_text": full_text,
    "segments": structured_segments
}
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)
```

---

## 🔄 Whisper 文件的生命周期

### 生成流程
```
音频文件 (AITSmx000087.mp3)
    ↓
【Whisper 转录】transcribe_whisper.py
    ↓
生成 3 个文件：
    ├─ _whisper.txt   (纯文本，基本不用)
    ├─ _whisper.srt   (SRT字幕，中间产物)
    └─ _whisper.json  (JSON数据，⭐核心文件)
```

### 后续使用流程
```
_whisper.json
    ↓
【DeepSeek 优化】refine_subtitles.py
    ↓
生成：
    ├─ _refined.json  (优化后的时间轴数据)
    └─ _refined.txt   (优化后的断句)
    ↓
【重建 SRT】rebuild_srt.py
    ↓
生成：
    └─ _final.srt     (最终字幕)
    ↓
【合成视频】compose_video.py
    ├─ 读取 _refined.json (计算图片时长)
    └─ 烧录 _final.srt (显示字幕)
```

---

## 📊 3 个文件对比

| 特性 | _whisper.txt | _whisper.srt | _whisper.json |
|------|-------------|-------------|--------------|
| **格式** | 纯文本 | SRT字幕 | JSON |
| **时间轴** | ❌ 无 | ✅ 有 | ✅ 有 |
| **断句** | ❌ 无 | ✅ 有（很短） | ✅ 有（很短） |
| **程序易读** | ⚠️ 一般 | ⚠️ 需解析 | ✅ 优秀 |
| **后续使用** | ❌ 不用 | ❌ 不用 | ✅ **核心文件** |
| **识别错误** | ✅ 有 | ✅ 有 | ✅ 有 |

---

## 🎯 重点总结

### 最重要的文件
```
⭐⭐⭐ _whisper.json
```

**原因**：
- ✅ 后续所有步骤都依赖它
- ✅ 结构化数据，程序易处理
- ✅ 时间轴精确
- ✅ 可被 DeepSeek 优化

### 其他文件
```
⚠️ _whisper.txt  - 基本不用，仅供预览
⚠️ _whisper.srt  - 中间产物，不直接使用
```

---

## 🔍 常见问题

### Q1：为什么有识别错误？
**A**：Whisper 是 AI 模型，不是 100% 准确。

**示例错误**：
- "复科" → 应该是 "妇科"
- "她" → 应该是 "他"（乔丹是男性）
- "方便面积" → 应该是 "方便面挤"

**解决方案**：
- 后续由 `refine_subtitles.py` 调用 DeepSeek API 优化
- 生成 `_refined.json` 和 `_refined.txt`

---

### Q2：为什么断句这么短？
**A**：代码中设置了 `MAX_CHARS = 9`（第191行）

```python
MAX_CHARS = 9  # 每段不超过 9 个字
```

**目的**：
- 避免字幕在屏幕上显示太拥挤
- 提高阅读体验

**后续优化**：
- DeepSeek 会重新断句（语义完整）
- 生成 `_refined.txt`（更长、更完整的断句）

---

### Q3：这 3 个文件会被替换吗？
**A**：不会！它们是**原始转录结果**，会被保留。

**文件演进**：
```
_whisper.json (原始)
    ↓ 优化
_refined.json (优化后，保留时间轴)
    ↓ 重建
_final.srt (最终字幕)
```

**所有文件都保留**，方便调试和追溯。

---

## 📝 总结

### Whisper 生成的 3 个文件

| 文件 | 格式 | 时间轴 | 用途 | 重要性 |
|------|------|-------|------|--------|
| `_whisper.txt` | 纯文本 | ❌ | 预览 | ⭐ |
| `_whisper.srt` | SRT字幕 | ✅ | 中间产物 | ⭐⭐ |
| `_whisper.json` | JSON | ✅ | **核心数据源** | ⭐⭐⭐ |

### 文件流转
```
Whisper 转录
    ↓
生成 _whisper.json（核心）
    ↓
DeepSeek 优化
    ↓
生成 _refined.json（用于时间计算）
    ↓
重建 _final.srt（用于字幕显示）
    ↓
合成视频
```

### 关键点
- ✅ **_whisper.json** 是最重要的文件
- ✅ 所有文件都会被保留（不会覆盖）
- ✅ 有识别错误，但会被后续步骤优化
- ✅ 断句很短，但会被 DeepSeek 重新组织
