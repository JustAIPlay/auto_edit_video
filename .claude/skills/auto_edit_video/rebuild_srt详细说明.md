# rebuild_srt.py 详细说明 - 重建 SRT 字幕

## 🎯 核心功能

**将 DeepSeek 优化后的断句与 Whisper 的时间轴进行映射，生成最终的 SRT 字幕文件。**

---

## 📊 输入和输出

### 输入文件

#### 1. refined.json（时间轴数据）
```json
{
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 2.229,
      "text": "1979年4月的一个清晨,"
    },
    {
      "id": 1,
      "start": 4.113,
      "end": 8.913,
      "text": "美国妇科专家乔丹·菲利普斯把机票塞进公文包。"
    },
    {
      "id": 2,
      "start": 12.0,
      "end": 15.907,
      "text": "他默默取出三台腹腔镜设备装箱。"
    }
  ]
}
```

**特点：**
- ✅ 包含精确的时间轴（start/end）
- ✅ 文本已被 DeepSeek 优化
- ✅ 断句较短（Whisper 自动断句）

---

#### 2. refined.txt（优化后的断句）
```txt
1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。
他默默取出三台腹腔镜设备装箱。这些精密仪器在美国值20万美元，此刻却和方便面挤在一起。
那年他49岁，是美国妇科腹腔镜学会主席。
```

**特点：**
- ✅ 由 DeepSeek 重新断句
- ✅ 更符合语义完整性
- ✅ 更适合阅读
- ❌ **没有时间轴信息**

---

### 输出文件

#### final.srt（标准字幕格式）
```srt
1
00:00:00,000 --> 00:00:08,913
1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。

2
00:00:12,000 --> 00:00:20,000
他默默取出三台腹腔镜设备装箱。这些精密仪器在美国值20万美元，此刻却和方便面挤在一起。

3
00:00:20,000 --> 00:00:24,000
那年他49岁，是美国妇科腹腔镜学会主席。
```

**特点：**
- ✅ 标准 SRT 格式
- ✅ 使用 refined.txt 的断句（语义完整）
- ✅ 使用 refined.json 的时间轴（精确）
- ✅ 可直接用于 FFmpeg 字幕烧录

---

## 🔑 核心问题

### 为什么需要重建？

#### 问题1：Whisper 断句太短
```
Whisper 输出：
segment 1: "1979年4月的一个清晨,"           (0.0-2.229)
segment 2: "美国妇科专家乔丹·菲利普斯..."   (4.113-8.913)

问题：一句话被拆成两段，阅读体验差
```

#### 问题2：DeepSeek 没有时间轴
```
DeepSeek 输出：
"1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。"

问题：这句话应该对应哪个时间段？
```

#### 解决方案：映射
```
refined.txt 的断句 + refined.json 的时间轴 = final.srt
```

---

## 🧮 核心算法

### 算法流程（5步）

#### 步骤1：加载时间轴数据（第27-30行）
```python
with open('refined.json', 'r') as f:
    segments = json.load(f)['segments']

# segments = [
#   {"start": 0.0, "end": 2.229, "text": "1979年4月的一个清晨,"},
#   {"start": 4.113, "end": 8.913, "text": "美国妇科专家乔丹·菲利普斯..."},
#   ...
# ]
```

---

#### 步骤2：加载优化后的断句（第32-34行）
```python
with open('refined.txt', 'r') as f:
    refined_lines = [line.strip() for line in f if line.strip()]

# refined_lines = [
#   "1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。",
#   "他默默取出三台腹腔镜设备装箱。这些精密仪器在美国值20万美元...",
#   ...
# ]
```

---

#### 步骤3：文本匹配和时间轴映射（第36-88行）

##### 核心逻辑：
```python
seg_ptr = 0  # 当前 segment 指针

for line in refined_lines:  # 遍历每一行优化后的文本
    # 3.1 清理文本（去除标点符号）
    line_clean = re.sub(r'[^\w]', '', line)
    # "1979年4月的一个清晨，美国妇科..." → "1979年4月的一个清晨美国妇科..."
    
    # 3.2 在 segments 中查找匹配的开始位置
    for i in range(seg_ptr, total_segments):
        seg_text = segments[i]['text']
        
        # 模糊匹配（包含关系）
        if line_clean in seg_text or seg_text in line_clean:
            start_time = segments[i]['start']  # 🔥 获取开始时间
            
            # 3.3 计算需要多少个 segments 来覆盖这一行
            accum_chars = 0
            end_idx = i
            
            for j in range(i, total_segments):
                accum_chars += len(segments[j]['text'])
                end_idx = j
                
                # 字符数累加够了，停止
                if accum_chars >= len(line_clean):
                    break
            
            end_time = segments[end_idx]['end']  # 🔥 获取结束时间
            
            # 3.4 记录映射结果
            line_data.append({
                "text": line,
                "start": start_time,
                "end": end_time
            })
            
            seg_ptr = end_idx + 1  # 移动指针
            break
```

---

#### 步骤4：生成 SRT 格式（第89-96行）
```python
srt_content = []
for i, line in enumerate(line_data):
    srt_content.append(f"{i+1}")  # 序号
    srt_content.append(f"{format_time(line['start'])} --> {format_time(line['end'])}")
    srt_content.append(line['text'])  # 文本
    srt_content.append("")  # 空行分隔
```

---

#### 步骤5：保存文件（第97-99行）
```python
with open('final.srt', 'w', encoding='utf-8') as f:
    f.write("\n".join(srt_content))
```

---

## 📐 实际案例分析

### 输入数据

#### refined.json 的 segments：
```json
[
  {"id": 0, "start": 0.0, "end": 2.229, "text": "1979年4月的一个清晨,"},
  {"id": 1, "start": 4.113, "end": 8.913, "text": "美国妇科专家乔丹·菲利普斯把机票塞进公文包。"},
  {"id": 2, "start": 12.0, "end": 15.907, "text": "他默默取出三台腹腔镜设备装箱。"}
]
```

#### refined.txt 的断句：
```
1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。
他默默取出三台腹腔镜设备装箱。
```

---

### 映射过程

#### 第1行映射
```
refined.txt 第1行：
"1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。"

步骤：
1. 清理文本：
   "1979年4月的一个清晨美国妇科专家乔丹菲利普斯把机票塞进公文包"
   字符数：32

2. 查找起始 segment：
   segment[0]: "1979年4月的一个清晨,"
   匹配成功！ ✅
   start_time = 0.0

3. 计算需要的 segments：
   segment[0]: len=11, 累计=11
   segment[1]: len=23, 累计=34 ✅ (>= 32)
   end_idx = 1
   end_time = 8.913

4. 结果：
   {
     "text": "1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。",
     "start": 0.0,
     "end": 8.913
   }
```

#### 第2行映射
```
refined.txt 第2行：
"他默默取出三台腹腔镜设备装箱。"

步骤：
1. 清理文本：
   "他默默取出三台腹腔镜设备装箱"
   字符数：15

2. 查找起始 segment：
   seg_ptr = 2（从上次结束位置继续）
   segment[2]: "他默默取出三台腹腔镜设备装箱。"
   匹配成功！ ✅
   start_time = 12.0

3. 计算需要的 segments：
   segment[2]: len=17, 累计=17 ✅ (>= 15)
   end_idx = 2
   end_time = 15.907

4. 结果：
   {
     "text": "他默默取出三台腹腔镜设备装箱。",
     "start": 12.0,
     "end": 15.907
   }
```

---

### 最终输出

#### final.srt
```srt
1
00:00:00,000 --> 00:00:08,913
1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。

2
00:00:12,000 --> 00:00:15,907
他默默取出三台腹腔镜设备装箱。
```

---

## 🔍 关键技术点

### 1. 文本清理（第50行）
```python
line_clean = re.sub(r'[^\w]', '', line)
```

**目的**：去除标点符号，提高匹配准确率

**示例**：
```
原文："1979年4月的一个清晨，美国妇科..."
清理后："1979年4月的一个清晨美国妇科..."
```

**为什么**：
- Whisper 的标点可能不准确
- DeepSeek 会修正标点
- 去除标点后更容易匹配

---

### 2. 模糊匹配（第63行）
```python
if line_clean in seg_text or seg_text in line_clean:
```

**策略**：包含关系，而非精确匹配

**示例**：
```
✅ 成功案例：
line_clean = "1979年4月的一个清晨美国妇科..."
seg_text = "1979年4月的一个清晨,"
结果：seg_text in line_clean → True

✅ 也能匹配：
line_clean = "1979年4月"
seg_text = "1979年4月的一个清晨,"
结果：line_clean in seg_text → True
```

---

### 3. 字符累加（第73-78行）
```python
accum_chars = 0
for j in range(i, total_segments):
    accum_chars += len(segments[j]['text'])
    end_idx = j
    if accum_chars >= seg_len:
        break
```

**目的**：确定需要多少个 segment 来覆盖完整的一行

**示例**：
```
refined.txt 第1行：32个字符
segment[0]：11个字符（不够）
segment[1]：23个字符（累计34个 ✅）
结果：需要 segment[0] + segment[1]
```

---

### 4. 时间格式转换（第15-20行）
```python
def format_time(seconds):
    millis = int((seconds - int(seconds)) * 1000)
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
```

**转换示例**：
```
输入：8.913（秒）
输出：00:00:08,913

输入：125.456（秒）
输出：00:02:05,456
```

---

## 📊 映射结果对比

### 优化前（refined.json 的原始 segments）
```
1. 00:00:00,000 --> 00:00:02,229
   1979年4月的一个清晨,

2. 00:00:04,113 --> 00:00:08,913
   美国妇科专家乔丹·菲利普斯把机票塞进公文包。

3. 00:00:12,000 --> 00:00:15,907
   他默默取出三台腹腔镜设备装箱。
```

**问题**：断句太短，不完整

---

### 优化后（final.srt）
```
1. 00:00:00,000 --> 00:00:08,913
   1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。

2. 00:00:12,000 --> 00:00:15,907
   他默默取出三台腹腔镜设备装箱。
```

**改进**：
- ✅ 语义完整
- ✅ 时间轴精确
- ✅ 更适合阅读

---

## ⚠️ 边界情况处理

### 1. 文本不匹配
```python
if seg_ptr >= total_segments:
    break  # 没有更多 segment 了，停止
```

### 2. 空行处理
```python
line_clean = re.sub(r'[^\w]', '', line)
if not line_clean:
    continue  # 跳过空行
```

### 3. 指针移动
```python
seg_ptr = end_idx + 1  # 下次从下一个 segment 开始
```

---

## 🎯 总结

### 核心逻辑
```
refined.txt 的每一行 → 在 refined.json 中找到对应的 segments
                     → 获取起始和结束时间
                     → 生成 SRT 格式
```

### 关键步骤
1. **文本清理**：去除标点，便于匹配
2. **模糊匹配**：使用包含关系，提高准确率
3. **字符累加**：确定需要多少个 segment
4. **时间提取**：获取第一个和最后一个 segment 的时间
5. **格式转换**：生成标准 SRT 格式

### 优势
- ✅ 保留 Whisper 的精确时间轴
- ✅ 使用 DeepSeek 的优化断句
- ✅ 自动映射，无需手动调整
- ✅ 处理一对多的关系（一行对应多个 segment）

### 使用场景
```bash
python rebuild_srt.py AITSmx000087
```

**输入**：
- refined.json（时间轴）
- refined.txt（断句）

**输出**：
- final.srt（最终字幕）
