# 即梦API生图流程 - 快速参考

## 🎯 一句话总结
读取 `scenes.json` → 遍历场景 → 调用即梦API生成图片 → 下载保存 → 更新 `image_path`

---

## 📥 输入

### 1. 环境配置 (`.env`)
```bash
JIMENG_SESSION_ID=your_session_id_here  # 必需
JIMENG_MODEL=jimeng-4.0                 # 可选
JIMENG_RATIO=4:3                        # 可选
JIMENG_RESOLUTION=2k                    # 可选
```

### 2. 场景配置 (`scenes.json`)
```json
[
  {
    "scene": 1,
    "prompt": "【m1】画面描述，油画质感..."
  }
]
```

---

## 🔄 流程

```
┌─────────────────────────────────────────────┐
│ 1. 读取 scenes.json                         │
│    - 获取所有场景配置                        │
│    - 提取 prompt 字段                        │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 2. 初始化 JimengClient                       │
│    - 加载 JIMENG_SESSION_ID                 │
│    - 设置 API 地址                           │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 3. 遍历每个场景                             │
│    for scene in scenes:                     │
│        - 检查是否已有图片（断点续传）         │
│        - 提取 scene['prompt']               │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 4. 调用 API 生成图片                        │
│    client.text_to_image(                    │
│        prompt=prompt,                       │
│        output_dir="images/AITSmx000087",    │
│        filename_prefix="scene_001"          │
│    )                                        │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 5. HTTP POST 请求                           │
│    URL: /v1/images/generations              │
│    Body: {                                  │
│        "model": "jimeng-4.0",               │
│        "prompt": "...",                     │
│        "ratio": "4:3",                      │
│        "resolution": "2k"                   │
│    }                                        │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 6. 获取响应                                 │
│    {                                        │
│        "data": [                            │
│            {                                │
│                "url": "http://..."          │
│            }                                │
│        ]                                    │
│    }                                        │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 7. 下载图片到本地                           │
│    - 从 URL 下载图片                        │
│    - 保存为 scene_001_0.png                │
│    - 支持断点续传和重试                      │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 8. 更新 scene['image_path']                 │
│    scene['image_path'] = "D:/...png"        │
└──────────────┬──────────────────────────────┘
               ↓
┌─────────────────────────────────────────────┐
│ 9. 保存更新后的 scenes.json                 │
│    - 写回文件                               │
│    - 包含所有 image_path                    │
└─────────────────────────────────────────────┘
```

---

## 📤 输出

### 1. 图片文件
```
raw_materials/images/AITSmx000087/
├── scene_001_0.png  (4:3, 2K)
├── scene_002_0.png
└── ...
```

### 2. 更新的 scenes.json
```json
[
  {
    "scene": 1,
    "prompt": "【m1】画面描述...",
    "image_path": "D:/channel/.../scene_001_0.png"
  }
]
```

---

## 🚀 快速使用

```bash
# 生成所有图片
python .claude/skills/auto_edit_video/scripts/generate_images.py AITSmx000087

# 测试第一张
python .claude/skills/auto_edit_video/scripts/generate_images.py AITSmx000087 --test-first

# 重新生成指定场景
python .claude/skills/auto_edit_video/scripts/test_one_image.py AITSmx000087 3 5 10
```

---

## 🔑 关键代码

### API 调用核心代码
```python
# 初始化客户端
client = JimengClient()

# 调用生图 API
images = client.text_to_image(
    prompt=scene['prompt'],
    output_dir="images/AITSmx000087",
    filename_prefix=f"scene_{scene_num:03d}"
)

# 获取图片路径
if images and len(images) > 0:
    scene['image_path'] = images[0]['local_path']
```

### HTTP 请求详情
```python
# 请求配置
url = "http://101.33.249.64:8001/v1/images/generations"
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {session_id}"
}
data = {
    "model": "jimeng-4.0",
    "prompt": "【m1】画面描述...",
    "ratio": "4:3",
    "resolution": "2k",
    "sample_strength": 0.5
}

# 发送请求
response = requests.post(url, headers=headers, json=data, timeout=300)
result = response.json()

# 下载图片
img_url = result['data'][0]['url']
local_path = download_file(img_url, output_dir, filename)
```

---

## ⚙️ 重要参数

| 参数 | 默认值 | 可选值 | 说明 |
|------|--------|--------|------|
| model | jimeng-4.0 | jimeng-4.0 | 生图模型 |
| ratio | 4:3 | 1:1, 4:3, 16:9, 9:16 | 画幅比例 |
| resolution | 2k | 540p, 720p, 1080p, 2k | 分辨率 |
| sample_strength | 0.5 | 0.0-1.0 | 采样强度 |
| timeout | 300秒 | - | API 请求超时 |

---

## 🐛 故障排查

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| Session ID 无效 | 未配置或过期 | 从浏览器重新获取 |
| API 请求超时 | 网络慢或生成时间长 | 等待重试或增加超时 |
| 图片下载失败 | 网络问题或权限不足 | 检查网络和目录权限 |
| 提示词过长 | 超过字符限制 | 精简提示词内容 |

---

## 📊 性能数据

- **单张生成时间**: 30-120秒
- **2K 分辨率**: 60-180秒
- **图片大小**: 2-10MB
- **重试次数**: API 2次，下载 3次

---

## 📚 更多信息

详细说明请查看：`即梦API生图流程说明.md`
