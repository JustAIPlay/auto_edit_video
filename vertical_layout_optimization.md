# 📱 竖屏视频布局优化方案

**对比时间**: 2026-01-29  
**目标**: 使当前布局更接近参考图1的效果

---

## 📊 对比分析

### 当前配置 vs 优化方案

| 区域 | 当前配置 | 优化方案A | 优化方案B |
|------|---------|----------|----------|
| 上方黑底 | 350px | 300px | 320px |
| 图片区域 | 810px (4:3) | 900px | 860px |
| 下方黑底 | 760px | 720px | 740px |
| 总高度 | 1920px | 1920px | 1920px |

---

## 🎨 详细优化项

### 1. 布局比例调整

#### 当前问题
- 上方黑底可能过高，压缩了图片展示空间
- 下方黑底内容过多，可能显得拥挤

#### 优化方案A（激进调整）
```python
# vertical_layout.py
TOP_AREA_HEIGHT = 300      # 从 350 改为 300
IMAGE_HEIGHT = 900         # 从 810 改为 900
BOTTOM_AREA_HEIGHT = 720   # 从 760 改为 720
```

**调整后的 Y 坐标**：
- 上方主标题：60px（从 80）
- 上方副标题：160px（从 200）
- 图片顶部：300px（从 350）
- 图片底部：1200px（从 1160）
- 字幕中心：~1450px
- 免责声明行1：1600px（从 1700）
- 免责声明行2：1640px（从 1740）
- 免责声明行3：1680px（从 1780）

#### 优化方案B（温和调整）
```python
# vertical_layout.py
TOP_AREA_HEIGHT = 320      # 从 350 改为 320
IMAGE_HEIGHT = 860         # 从 810 改为 860
BOTTOM_AREA_HEIGHT = 740   # 从 760 改为 740
```

---

### 2. 字体大小调整

#### 当前配置
```python
主标题：64px
副标题：40px
字幕：48px
免责声明：24px
```

#### 优化建议（如果觉得文字过大）
```python
# 方案A：整体缩小
主标题：56px（减小8px）
副标题：36px（减小4px）
字幕：44px（减小4px）
免责声明：22px（减小2px）

# 方案B：保持标题，缩小正文
主标题：64px（保持）
副标题：38px（减小2px）
字幕：48px（保持）
免责声明：22px（减小2px）
```

---

### 3. Y 坐标精确调整

#### 优化方案A对应的 Y 坐标
```python
# 上方区域
TOP_TITLE_Y = 60           # 从 80
TOP_SUBTITLE_Y = 160       # 从 200
IMAGE_TOP_Y = 300          # 从 350

# 下方区域
SUBTITLE_MARGIN = 520      # 从 570（距离底部）
DISCLAIMER_LINE1_Y = 1600  # 从 1700
DISCLAIMER_LINE2_Y = 1640  # 从 1740
DISCLAIMER_LINE3_Y = 1680  # 从 1780
```

---

### 4. 字幕样式优化

#### 当前配置
```python
SUBTITLE_FONTSIZE = 48
SUBTITLE_MARGIN = 570  # 距离底部
```

#### 如果字幕显示位置不理想
```python
# 调整方案
SUBTITLE_MARGIN = 520  # 让字幕更靠下（方案A）
# 或
SUBTITLE_MARGIN = 540  # 温和调整（方案B）
```

---

### 5. 文案长度优化

#### 免责声明（可选）
如果觉得免责声明文字过多，可以精简：

**当前**：
```
本视频基于<<身体重置>>及相关研究资料整理。
仅用于科普分享，不构成任何建议或行为引导。
如需具体诊断或干预，请根据自身情况线下专业咨询。
```

**精简版**：
```
本视频基于<<身体重置>>整理，仅供科普分享。
不构成任何医疗建议，如需诊疗请咨询专业医生。
```

---

## 🚀 实施步骤

### 步骤1：选择优化方案

根据你的视觉偏好选择：
- **方案A**：图片更大、上下黑底更小（更接近图1的紧凑感）
- **方案B**：温和调整，保持相对平衡

### 步骤2：修改配置文件

编辑 `vertical_layout.py`：

```python
# 在文件顶部找到这些常量并修改

# 方案A（激进）
LAYOUT_WIDTH = 1080
LAYOUT_HEIGHT = 1920
TOP_AREA_HEIGHT = 300       # 改这里
IMAGE_HEIGHT = 900          # 改这里
BOTTOM_AREA_HEIGHT = 720    # 改这里

# Y 坐标
TOP_TITLE_Y = 60           # 改这里
TOP_SUBTITLE_Y = 160       # 改这里
IMAGE_TOP_Y = TOP_AREA_HEIGHT
IMAGE_BOTTOM_Y = TOP_AREA_HEIGHT + IMAGE_HEIGHT
DISCLAIMER_LINE1_Y = 1600  # 改这里
DISCLAIMER_LINE2_Y = 1640  # 改这里
DISCLAIMER_LINE3_Y = 1680  # 改这里

# 字幕配置
SUBTITLE_FONTSIZE = 48      # 可选：改为 44
SUBTITLE_MARGIN = 520       # 改这里
```

### 步骤3：测试单帧预览

```bash
cd d:\channel\video_projects\2nd_video\.claude\skills\auto_edit_video\scripts

# 快速生成预览图对比
python test_vertical_layout.py AITSmx000087 2 --preview
```

### 步骤4：满意后重新生成视频

```bash
# 删除旧的视频片段（可选）
rmdir /s finals\AITSmx000087_temp_segments

# 重新合成
python compose_video.py AITSmx000087 --vertical
```

---

## 📝 快速对比测试

### 方法1：生成多个预览图对比

```bash
# 修改前：生成预览
python test_vertical_layout.py AITSmx000087 5 --preview
# 输出：test_outputs/AITSmx000087_scene_005_vertical_preview.png

# 修改配置...

# 修改后：生成预览
python test_vertical_layout.py AITSmx000087 5 --preview
# 对比两张图片选择最佳方案
```

### 方法2：生成短视频快速测试

```bash
# 只测试前3个场景（快速验证）
# 注：需要修改 compose_video.py 添加 --limit 参数
```

---

## 💡 推荐优化顺序

1. **先调整布局比例**（方案B温和调整）
2. **生成预览图对比**
3. **如果还不够理想，再尝试方案A**
4. **最后微调字体大小和 Y 坐标**

---

## 🎯 参考图1的关键特征

根据目标效果图，重点关注：

1. **上方标题紧凑**：不要占用过多空间
2. **图片尽量大**：这是视觉焦点
3. **下方内容清晰**：字幕要醒目，免责声明不要抢视线
4. **整体平衡感**：三段区域的视觉权重要合理

---

**建议从方案B开始尝试，逐步调优到最佳效果！**
