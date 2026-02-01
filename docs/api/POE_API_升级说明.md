# 🔄 Poe API 升级说明

## 📋 更新内容

### 原有实现（Gemini API）
- ❌ 使用 Gemini API 一次性完成场景拆分 + 生图提示词生成
- ❌ 单一 `prompt.md` 包含两个任务
- ❌ 单脚本 `analyze_gemini.py`

### 新实现（Poe API）
- ✅ 使用 Poe API，支持多种 AI 模型（Claude-3.5-Sonnet 等）
- ✅ **分两步执行**：
  1. 场景拆分（生成带序号的文案段落）
  2. 生成生图提示词（为每个场景生成 AI 绘图描述）
- ✅ 两个独立的 prompt 文件：
  - `prompt_scene_split.md` - 场景拆分提示词
  - `prompt_image_generation.md` - 生图提示词生成
- ✅ 新的统一脚本 `analyze_scenes.py`

---

## 🚀 快速开始

### 1. 配置 Poe API Key

编辑 `.env` 文件，添加 Poe API 配置：

```bash
# Poe API 配置
POE_API_KEY=your_poe_api_key_here       # 必需：从 https://poe.com/api_key 获取
POE_BASE_URL=https://api.poe.com/v1     # 可选：默认 Poe API 地址
POE_BOT_NAME=Claude-3.5-Sonnet          # 可选：使用的 AI 模型
```

**如何获取 Poe API Key**：
1. 访问 https://poe.com/api_key
2. 登录你的 Poe 账号
3. 创建新的 API Key
4. 复制 Key 到 `.env` 文件

### 2. 测试 Poe API 连接

```powershell
# 测试 Poe API 是否配置正确
python .claude/skills/auto_edit_video/scripts/poe_client.py
```

预期输出：
```
🤖 正在调用 Poe API (bot: Claude-3.5-Sonnet)...
✅ 测试成功！
响应: [AI 的自我介绍]
```

### 3. 使用新脚本进行分镜分析

```powershell
# 执行分镜分析（替换为你的 script_id）
python .claude/skills/auto_edit_video/scripts/analyze_scenes.py AITSlyx008912
```

---

## 📊 执行流程

### 完整流程图

```
原文案 (AITSlyx008912_refined.txt)
    ↓
【步骤 1】场景拆分 (使用 Poe API)
    ├─ 读取: prompt_scene_split.md
    ├─ 调用: Poe API (Claude-3.5-Sonnet)
    └─ 输出: 场景列表 JSON
        [
          {"scene": 1, "text": "..."},
          {"scene": 2, "text": "..."}
        ]
    ↓
【步骤 2】生成生图提示词 (使用 Poe API)
    ├─ 读取: prompt_image_generation.md
    ├─ 输入: 步骤 1 的场景列表
    ├─ 调用: Poe API (Claude-3.5-Sonnet)
    └─ 输出: 完整的分镜 JSON
        [
          {
            "scene": 1,
            "text": "...",
            "prompt": "【1】具体画面描述，油画风格..."
          }
        ]
    ↓
保存最终结果: AITSlyx008912_scenes.json
```

### 预期输出

**步骤 1 完成后**：
```
步骤 1/2: 场景拆分
====================================
📄 读取文案: ...AITSlyx008912_refined.txt
🤖 正在调用 Poe API 进行场景拆分...
✅ 场景拆分完成，共 45 个分镜
💾 中间结果已保存: AITSlyx008912_scenes_temp.json
```

**步骤 2 完成后**：
```
步骤 2/2: 生成生图提示词
====================================
🎨 正在为 45 个分镜生成生图提示词...
✅ 生图提示词生成完成
```

**最终输出**：
```
============================================
✅ 分镜分析完成！
📁 输出文件: D:\...\AITSlyx008912_scenes.json
📊 共 45 个分镜
============================================
```

---

## 📁 新增/修改的文件

### 新增文件
1. **`prompt_scene_split.md`** - 场景拆分提示词模板
2. **`prompt_image_generation.md`** - 生图提示词生成模板
3. **`poe_client.py`** - Poe API 客户端封装
4. **`analyze_scenes.py`** - 新的分镜分析主脚本

### 保留文件（旧版本，可选使用）
- `prompt.md` / `sample.md` - 原有的合并提示词
- `analyze_gemini.py` - 原有的 Gemini API 脚本

---

## 🔧 可用的 Poe Bot 模型

在 `.env` 中可以配置不同的 Bot：

| Bot 名称 | 特点 | 适用场景 |
|---------|------|----------|
| `Claude-3.5-Sonnet` | 推荐，平衡性能和质量 | 通用场景 |
| `GPT-4` | OpenAI 最强模型 | 需要高质量输出 |
| `Claude-Opus` | Claude 最强模型 | 复杂任务 |
| `Claude-Instant` | 速度快，成本低 | 简单任务，快速迭代 |
| `Gemini-Pro` | Google 模型 | 多模态任务 |

**修改方式**：
```bash
# .env 文件
POE_BOT_NAME=GPT-4  # 修改为你想用的模型
```

---

## 🐛 常见问题

### 1. API Key 无效
```
❌ 请在 .env 中设置 POE_API_KEY
```
**解决**：检查 `.env` 文件中的 `POE_API_KEY` 是否正确配置。

### 2. 请求超时
```
❌ 请求 Poe API 失败: timeout
```
**解决**：
- 检查网络连接
- 增加超时时间（修改 `poe_client.py` 中的 `timeout` 参数）

### 3. JSON 解析失败
```
❌ 解析 JSON 失败: Expecting value: line 1 column 1 (char 0)
```
**解决**：
- AI 输出格式不符合预期
- 查看打印的原始输出，手动修复或调整 prompt
- 尝试更换其他 Bot 模型

### 4. 场景数量不匹配
```
⚠️ 警告: 输入场景数 (45) 与输出场景数 (43) 不一致
```
**解决**：
- 这可能是 AI 合并或拆分了某些场景
- 检查输出的 JSON，确认是否符合预期
- 如果不符合，可以手动调整或重新运行

---

## 💡 优化建议

### 1. 调整 Prompt
如果生成的场景拆分或提示词不满意，可以编辑：
- `prompt_scene_split.md` - 调整场景拆分逻辑
- `prompt_image_generation.md` - 调整生图提示词风格

### 2. 调整 AI 参数
在 `analyze_scenes.py` 中修改：
```python
response = poe_client.chat(
    prompt,
    temperature=0.5,      # 降低随机性（0-1）
    max_tokens=20000      # 增加输出长度
)
```

### 3. 批量处理
如果有多个项目需要处理，可以创建批量脚本：
```bash
# batch_analyze.bat
python analyze_scenes.py AITSlyx008912
python analyze_scenes.py AITSlyx008913
python analyze_scenes.py AITSlyx008914
```

---

## 🔄 从 Gemini 迁移

如果你之前使用 `analyze_gemini.py`，现在切换到新脚本：

**旧命令**：
```bash
python .claude/skills/auto_edit_video/scripts/analyze_gemini.py AITSlyx008912
```

**新命令**：
```bash
python .claude/skills/auto_edit_video/scripts/analyze_scenes.py AITSlyx008912
```

**注意**：
- 输出 JSON 格式完全兼容，不影响后续生图步骤
- 旧脚本仍然可用，不会删除

---

## 📞 技术支持

如果遇到问题：
1. 查看完整的错误信息和堆栈跟踪
2. 检查 `.env` 配置是否正确
3. 测试 Poe API 连接是否正常
4. 查看生成的中间文件（`*_scenes_temp.json`）

---

## ✨ 总结

✅ **优势**：
- 两步分离，更好的错误隔离和调试
- 支持多种 AI 模型，更灵活
- Prompt 分离，更易于优化和维护
- 保存中间结果，方便排查问题

✅ **向后兼容**：
- 输出格式与原版本完全一致
- 不影响后续的生图和合成流程
