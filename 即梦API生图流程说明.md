# 📸 即梦API生图流程说明

**更新时间**: 2026-01-29  
**API地址**: http://101.33.249.64:8001

---

## 📋 完整流程概览

```
输入 scenes.json
    ↓
读取场景配置
    ↓
遍历每个场景
    ↓
调用即梦API (text_to_image)
    ↓
下载生成的图片
    ↓
更新 scene['image_path']
    ↓
保存更新后的 scenes.json
```

---

## 🔧 核心组件

### 1. JimengClient 类 (`jimeng_client.py`)

封装了即梦API的调用逻辑。

#### 初始化
```python
client = JimengClient(base_url="http://101.33.249.64:8001")
```

**配置加载**：
- 从环境变量 `.env` 读取 `JIMENG_SESSION_ID`
- Session ID 用于 API 认证

---

### 2. 生图主函数 (`generate_images.py`)

#### 函数签名
```python
def generate_images(script_id, limit=None):
    """
    根据分镜脚本生成图片
    Args:
        script_id: 项目ID（如 AITSmx000087）
        limit: 限制生成数量（None=全部，1=测试第一张）
    """
```

---

## 📥 输入说明

### 1. 环境变量配置 (`.env`)

```bash
# 必需配置
JIMENG_SESSION_ID=your_session_id_here

# 可选配置（有默认值）
JIMENG_MODEL=jimeng-4.0           # 生图模型
JIMENG_RATIO=4:3                  # 画幅比例
JIMENG_RESOLUTION=2k              # 分辨率
```

#### Session ID 获取方式：
1. 打开即梦网站 (http://101.33.249.64:8001)
2. 登录账号
3. 打开浏览器开发者工具 (F12)
4. 查看 Cookie 中的 `session_id`
5. 复制到 `.env` 文件

---

### 2. 分镜配置文件 (`scenes.json`)

**路径**: `raw_materials/copys/{script_id}_scenes.json`

#### 输入格式：
```json
[
  {
    "scene": 1,
    "text": "场景文案",
    "prompt": "【m1】具体画面描述，油画质感，厚涂笔触...",
    "effect": {
      "type": "zoom_in",
      "zoom_start": 1.0,
      "zoom_end": 1.3
    }
  },
  {
    "scene": 2,
    "text": "场景文案2",
    "prompt": "【m2】具体画面描述，油画质感，厚涂笔触...",
    "effect": {...}
  }
]
```

#### 必需字段：
- `scene`: 场景编号（整数）
- `prompt`: 生图提示词（字符串）

#### 可选字段：
- `text`: 场景文案
- `effect`: 动效配置
- `image_path`: 图片路径（生成后自动添加）

---

## 🔄 API 调用流程

### 1. 读取配置
```python
# 读取 scenes.json
with open(scenes_json, 'r', encoding='utf-8') as f:
    scenes = json.load(f)

# 初始化客户端
client = JimengClient()
```

---

### 2. 遍历场景生成图片

```python
for scene in scenes:
    idx = scene['scene']
    prompt = scene['prompt']
    
    # 调用 API 生成图片
    images = client.text_to_image(
        prompt=prompt,
        output_dir=str(images_dir),
        filename_prefix=f"scene_{idx:03d}"
    )
    
    # 更新图片路径
    if images and len(images) > 0:
        scene['image_path'] = images[0]['local_path']
```

---

### 3. text_to_image() 方法详解

#### 函数签名：
```python
def text_to_image(
    prompt: str,                    # 生图提示词
    model: str = "jimeng-4.0",      # 模型名称
    ratio: str = "4:3",             # 画幅比例
    resolution: str = "2k",         # 分辨率
    sample_strength: float = 0.5,   # 采样强度
    output_dir: str = "./output/images",  # 输出目录
    filename_prefix: str = "text2img"     # 文件名前缀
) -> List[Dict[str, Any]]
```

#### 参数说明：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `prompt` | str | 必需 | 生图提示词 |
| `model` | str | jimeng-4.0 | 生图模型 |
| `ratio` | str | 4:3 | 画幅比例（1:1, 4:3, 16:9, 9:16） |
| `resolution` | str | 2k | 分辨率（540p, 720p, 1080p, 2k） |
| `sample_strength` | float | 0.5 | 采样强度（0.0-1.0） |
| `output_dir` | str | ./output/images | 图片保存目录 |
| `filename_prefix` | str | text2img | 文件名前缀 |

---

### 4. HTTP 请求详解

#### 请求信息：
```python
URL: http://101.33.249.64:8001/v1/images/generations
Method: POST
Content-Type: application/json
Authorization: Bearer {JIMENG_SESSION_ID}
Timeout: 300秒 (5分钟)
```

#### 请求体（Request Body）：
```json
{
  "model": "jimeng-4.0",
  "prompt": "【m1】具体画面描述，油画质感，厚涂笔触...",
  "ratio": "4:3",
  "resolution": "2k",
  "sample_strength": 0.5
}
```

#### 响应体（Response Body）：
```json
{
  "data": [
    {
      "url": "http://101.33.249.64:8001/path/to/image.png",
      "revised_prompt": "优化后的提示词（可选）"
    }
  ]
}
```

---

### 5. 图片下载流程

```python
# 从响应中提取图片 URL
for i, item in enumerate(result.get("data", [])):
    img_url = item.get("url")
    
    # 下载到本地
    local_path = self._download_file(
        url=img_url,
        output_dir=output_dir,
        filename=f"{filename_prefix}_{i}.png"
    )
    
    # 返回结果
    output_files.append({
        "url": img_url,
        "local_path": local_path,
        "revised_prompt": item.get("revised_prompt", prompt)
    })
```

**下载特性**：
- 支持重试（最多3次）
- 超时时间：60秒
- 分块下载（chunk_size=8192）

---

## 📤 输出说明

### 1. 生成的图片文件

**保存路径**：`raw_materials/images/{script_id}/`

**文件命名**：`scene_{场景编号:03d}_0.png`

**示例**：
```
raw_materials/images/AITSmx000087/
  ├── scene_001_0.png  # 第1个场景
  ├── scene_002_0.png  # 第2个场景
  ├── scene_003_0.png  # 第3个场景
  └── ...
```

---

### 2. 更新后的 scenes.json

生成完成后，`scenes.json` 会自动添加 `image_path` 字段：

```json
[
  {
    "scene": 1,
    "text": "场景文案",
    "prompt": "【m1】具体画面描述...",
    "effect": {...},
    "image_path": "D:/channel/video_projects/2nd_video/raw_materials/images/AITSmx000087/scene_001_0.png"
  },
  {
    "scene": 2,
    "text": "场景文案2",
    "prompt": "【m2】具体画面描述...",
    "effect": {...},
    "image_path": "D:/channel/video_projects/2nd_video/raw_materials/images/AITSmx000087/scene_002_0.png"
  }
]
```

---

### 3. 函数返回值

#### generate_images() 返回：
- `True`: 生成成功
- `False`: 生成失败

#### client.text_to_image() 返回：
```python
[
  {
    "url": "http://...",
    "local_path": "D:/channel/.../scene_001_0.png",
    "revised_prompt": "优化后的提示词"
  }
]
```

---

## 🚀 使用方法

### 1. 完整生成所有图片
```bash
python .claude/skills/auto_edit_video/scripts/generate_images.py AITSmx000087
```

### 2. 测试模式（仅生成第一张）
```bash
python .claude/skills/auto_edit_video/scripts/generate_images.py AITSmx000087 --test-first
```

### 3. 重新生成指定场景
```bash
python .claude/skills/auto_edit_video/scripts/test_one_image.py AITSmx000087 3 5 10
```
- 重新生成第 3、5、10 个场景的图片

---

## ⚙️ 高级配置

### 1. 断点续传

如果某个场景已经有 `image_path` 且文件存在，会自动跳过：

```python
if scene.get('image_path') and Path(scene['image_path']).exists():
    print(f"⏩ 分镜 {idx} 已有图片，跳过")
    continue
```

### 2. 错误重试

API 调用失败会自动重试 2 次：
- 第1次失败：等待 5 秒后重试
- 第2次失败：抛出异常

图片下载失败会自动重试 3 次：
- 每次失败：等待 2 秒后重试

### 3. 超时设置

- API 请求超时：300 秒（5 分钟）
- 图片下载超时：60 秒

---

## 🔍 完整示例

### 输入示例：

**scenes.json**:
```json
[
  {
    "scene": 1,
    "text": "1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。",
    "prompt": "【m1】一位气质非凡的美国女性乔丹·菲利普斯医生，在柔和的晨光中...",
    "effect": {
      "type": "zoom_in",
      "zoom_start": 1.0,
      "zoom_end": 1.3,
      "speed": "slow"
    }
  }
]
```

### 执行命令：
```bash
python .claude/skills/auto_edit_video/scripts/generate_images.py AITSmx000087
```

### 控制台输出：
```
🚀 正在为项目 AITSmx000087 生成图片...
🎨 正在生成分镜 1 的图片: 【m1】一位气质非凡的美国女性乔丹·菲利普斯医生，在柔和的晨光中...
✅ 分镜 1 生图成功
✅ 图片生成尝试完成。
```

### 输出文件：
```
raw_materials/images/AITSmx000087/scene_001_0.png
```

### 更新后的 scenes.json：
```json
[
  {
    "scene": 1,
    "text": "1979年4月的一个清晨，美国妇科专家乔丹·菲利普斯把机票塞进公文包。",
    "prompt": "【m1】一位气质非凡的美国女性乔丹·菲利普斯医生，在柔和的晨光中...",
    "effect": {
      "type": "zoom_in",
      "zoom_start": 1.0,
      "zoom_end": 1.3,
      "speed": "slow"
    },
    "image_path": "D:/channel/video_projects/2nd_video/raw_materials/images/AITSmx000087/scene_001_0.png"
  }
]
```

---

## 🐛 常见问题

### 1. Session ID 无效
**错误**: `❌ 错误: 未在 .env 中设置 JIMENG_SESSION_ID`

**解决**:
- 检查 `.env` 文件是否存在
- 确认 `JIMENG_SESSION_ID` 已设置
- 重新从浏览器获取 Session ID

### 2. API 请求超时
**错误**: `⚠️ 生成请求失败: timeout`

**解决**:
- 检查网络连接
- 确认 API 地址可访问
- 可能是 2K 分辨率生成时间较长，等待重试

### 3. 图片下载失败
**错误**: `❌ 下载最终失败: http://...`

**解决**:
- 检查输出目录是否有写入权限
- 检查磁盘空间是否充足
- 检查图片 URL 是否有效

### 4. 提示词过长
**限制**: 提示词长度可能有限制（通常 1000-2000 字符）

**解决**:
- 精简提示词
- 删除重复描述
- 保留关键视觉元素

---

## 📊 性能指标

| 指标 | 数值 | 说明 |
|------|------|------|
| 单张生成时间 | 30-120秒 | 取决于分辨率和复杂度 |
| 2K 分辨率生成 | 60-180秒 | 推荐超时设置 300秒 |
| 下载速度 | 2-10MB/s | 取决于网络状况 |
| 并发限制 | 1 | 当前脚本是串行处理 |

---

## 🔐 安全说明

1. **Session ID 保护**
   - 不要将 `.env` 文件提交到 Git
   - Session ID 具有时效性，过期需重新获取

2. **API 访问限制**
   - 可能有频率限制（Rate Limit）
   - 建议添加重试延迟

3. **文件权限**
   - 确保输出目录有写入权限
   - 图片文件大小可能较大（2-10MB）

---

## 📝 扩展功能

### 1. 批量生成优化
可以修改代码实现并发生成：
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(generate_one_scene, scene) for scene in scenes]
```

### 2. 图片质量检查
添加图片质量检查逻辑：
```python
from PIL import Image

img = Image.open(local_path)
if img.width < 1000 or img.height < 1000:
    print(f"⚠️ 警告：图片分辨率过低")
```

### 3. 提示词优化
在生成前自动优化提示词：
```python
def optimize_prompt(prompt):
    # 去除重复内容
    # 添加关键词
    # 调整顺序
    return optimized_prompt
```

---

## 📚 相关文档

- `jimeng_client.py` - 即梦API客户端实现
- `generate_images.py` - 生图主脚本
- `test_one_image.py` - 单张图片测试工具
- `.env.example.txt` - 环境变量配置示例
- `CLAUDE.md` - 项目完整文档

