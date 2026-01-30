# ✅ 提示词统一管理 - 迁移完成报告

## 📊 迁移总结

**执行时间**: 2026-01-29  
**目标**: 提取所有硬编码提示词，统一管理到 `PROMPTS/` 文件夹  
**状态**: ✅ 完成

---

## 📂 PROMPTS 文件夹结构

```
PROMPTS/
├── .gitkeep                                   # Git 追踪标记
├── README.md                                  # 提示词索引和详细说明
│
├── 【分镜相关】
│   ├── prompt_scene_split.md                 # 场景拆分提示词（Poe API）
│   ├── prompt_image_generation.md            # 生图提示词生成（Poe API）
│   ├── scene_split_and_prompts_legacy.md     # 旧版合并提示词（Gemini，已弃用）
│   └── scene_split_and_prompts_sample.md     # 示例提示词（参考）
│
└── 【字幕相关】
    ├── refine_subtitles.md                   # 字幕优化主提示词（DeepSeek）
    └── refine_subtitles_system.md            # 字幕优化系统提示（DeepSeek）
```

**共 7 个提示词文件 + 1 个索引文档**

---

## 🔄 脚本更新清单

### ✅ 已更新的脚本

| 脚本 | 修改内容 | 状态 |
|------|----------|------|
| `analyze_scenes.py` | 引用 `PROMPTS/prompt_scene_split.md` 和 `prompt_image_generation.md` | ✅ 完成 |
| `analyze_gemini.py` | 引用 `PROMPTS/scene_split_and_prompts_legacy.md` | ✅ 完成 |
| `refine_subtitles.py` | **移除硬编码提示词**，改为读取 `PROMPTS/refine_subtitles.md` | ✅ 完成 |

### 📋 关键改动示例

**refine_subtitles.py 改动前**（硬编码）:
```python
prompt = f"""你是一个短视频字幕优化专家。请对以下文案进行：
1. **纠错校正**：修正错别字...
2. **断句优化**：每行不超过 15 个字...
{raw_text}"""
```

**refine_subtitles.py 改动后**（外部文件）:
```python
prompt_path = get_project_root() / "PROMPTS" / "refine_subtitles.md"
with open(prompt_path, 'r', encoding='utf-8') as f:
    prompt_template = f.read()
prompt = prompt_template.replace("{raw_text}", raw_text)
```

---

## 🎯 使用指南

### 快速开始

1. **查看所有提示词**
   ```powershell
   dir PROMPTS\*.md
   ```

2. **编辑提示词**
   ```powershell
   # 例如修改场景拆分逻辑
   notepad PROMPTS\prompt_scene_split.md
   ```

3. **测试修改后的效果**
   ```powershell
   # 保存后直接运行脚本即可使用新提示词
   python .claude/skills/auto_edit_video/scripts/analyze_scenes.py test001
   ```

### 提示词占位符说明

| 占位符 | 说明 | 使用脚本 |
|--------|------|----------|
| `{text}` | 原始文案内容 | `analyze_scenes.py` 步骤1 |
| `{scenes}` | 场景列表 JSON | `analyze_scenes.py` 步骤2 |
| `{raw_text}` | 待优化的字幕文本 | `refine_subtitles.py` |

---

## ✨ 优势对比

### 修改前
- ❌ 提示词散落在 3 个不同的脚本中
- ❌ 硬编码在 Python 字符串里
- ❌ 修改提示词需要改 `.py` 文件
- ❌ 难以版本控制和团队协作
- ❌ 无统一的管理和文档

### 修改后
- ✅ 所有提示词集中在 `PROMPTS/` 文件夹
- ✅ 独立的 `.md` 文件，易于编辑
- ✅ 修改提示词无需改代码
- ✅ 支持 Git 版本控制
- ✅ 完善的文档和索引（`PROMPTS/README.md`）
- ✅ 易于 A/B 测试和优化

---

## 🔍 验证测试

### 测试清单

```powershell
# 1. 检查文件完整性
dir PROMPTS\*.md
# 应该看到 7 个 .md 文件

# 2. 测试场景拆分（需要 POE_API_KEY）
python .claude/skills/auto_edit_video/scripts/analyze_scenes.py AITSlyx008912

# 3. 测试字幕优化（需要 DEEPSEEK_API_KEY）
python .claude/skills/auto_edit_video/scripts/refine_subtitles.py AITSlyx008912

# 4. 测试旧版 Gemini 脚本（需要 GEMINI_API_KEY）
python .claude/skills/auto_edit_video/scripts/analyze_gemini.py AITSlyx008912
```

### 预期结果

✅ 所有脚本应该能正常读取提示词文件  
✅ 提示词修改后立即生效  
✅ 无需重启或重新加载  

---

## 📚 相关文档

| 文档 | 说明 |
|------|------|
| `PROMPTS/README.md` | 提示词详细说明和维护指南 |
| `提示词统一管理说明.md` | 迁移说明和使用指南（本文件的详细版） |
| `POE_API_升级说明.md` | Poe API 使用文档 |
| `CLAUDE.md` | 项目整体架构说明 |
| `快速上手调试.md` | 调试流程指南 |

---

## 💡 最佳实践

### 提示词修改流程

1. **备份**
   ```powershell
   copy PROMPTS\prompt_scene_split.md PROMPTS\prompt_scene_split.md.backup
   ```

2. **修改**
   - 打开对应的 `.md` 文件
   - 编辑提示词内容
   - 保持占位符格式不变

3. **测试**
   ```powershell
   python .claude/skills/auto_edit_video/scripts/analyze_scenes.py test001
   ```

4. **对比**
   - 对比修改前后的输出
   - 记录改进效果

5. **提交**
   ```bash
   git add PROMPTS/
   git commit -m "优化场景拆分提示词：增加XX要求"
   ```

### 版本控制建议

- ✅ 使用 Git 追踪所有提示词变更
- ✅ 重大修改前创建分支
- ✅ 记录每次修改的效果
- ✅ 保留多个版本进行 A/B 测试

---

## 🚀 下一步

1. **优化提示词**
   - 根据实际效果调整提示词
   - 添加更多示例和约束

2. **创建变体**
   - 为不同类型的视频创建专用提示词
   - 例如：`prompt_scene_split_documentary.md`（纪录片专用）

3. **文档完善**
   - 在 `PROMPTS/README.md` 中记录最佳实践
   - 分享优秀的提示词模板

---

## ✅ 迁移完成清单

- [x] 创建 `PROMPTS/` 文件夹
- [x] 提取 `refine_subtitles.py` 中的硬编码提示词
- [x] 移动所有现有提示词文件到 `PROMPTS/`
- [x] 更新所有脚本的提示词引用路径
- [x] 创建 `PROMPTS/README.md` 索引文档
- [x] 更新主文档（`CLAUDE.md`）
- [x] 创建迁移说明文档
- [x] 添加 `.gitkeep` 确保 Git 追踪
- [x] 验证所有脚本功能正常

**状态**: ✅ 全部完成

---

**完成时间**: 2026-01-29  
**维护者**: 项目团队  
**版本**: v1.0
