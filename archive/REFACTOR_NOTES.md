# 🔧 项目重构笔记

## 重构日期
2026-01-29

## 重构背景

### 发现的问题

1. **路径跳转不一致**
   - `utils.py`: 使用 4 级 parent（正确）
   - 其他脚本: 使用 5 级 parent（错误）
   - 问题：注释说在 `.claude/skills/auto_edit_video/scripts/`，但计算层级不统一

2. **配置管理分散**
   - `jimeng_client.py` 自己实现 `.env` 查找逻辑
   - 每个脚本重复加载环境变量
   - `refine_subtitles.py` 硬编码 API Key

## 重构方案

### 1. 统一路径管理 (`utils.py`)

#### 新增函数

```python
def get_project_root() -> Path:
    """获取项目根目录（统一路径计算）"""
    # 从 scripts/ 到根目录: 4 级 parent
    return PROJECT_ROOT

def get_raw_materials_dir() -> Path:
    """获取原始素材目录"""
    return PROJECT_ROOT / "raw_materials"

def get_finals_dir() -> Path:
    """获取最终输出目录"""
    return PROJECT_ROOT / "finals"

def get_script_paths(script_id: str) -> dict:
    """
    根据 script_id 生成所有相关文件路径
    返回包含所有路径的字典
    """
    return {
        "video": ...,
        "audio": ...,
        "scenes": ...,
        "final_video": ...,
        # ... 等 11 个路径
    }
```

### 2. 统一环境变量管理 (`utils.py`)

#### 新增函数

```python
def load_env():
    """加载 .env 文件（避免重复加载）"""
    # 全局标志避免重复加载
    
def get_env(key: str, default: Optional[str] = None) -> Optional[str]:
    """获取环境变量（自动加载 .env）"""
    # 统一的环境变量获取接口
```

### 3. 修改的文件清单

#### 核心模块
- ✅ `utils.py` - 新增统一的路径和配置管理函数

#### 脚本更新（全部使用 `utils.py` 的统一函数）
- ✅ `extract_audio.py` - 使用 `get_script_paths()`
- ✅ `transcribe_whisper.py` - 使用 `get_script_paths()`
- ✅ `refine_subtitles.py` - 使用 `get_env()` 和 `get_script_paths()`
- ✅ `rebuild_srt.py` - 使用 `get_script_paths()`
- ✅ `analyze_gemini.py` - 使用 `get_env()` 和 `get_script_paths()`
- ✅ `generate_images.py` - 使用 `get_script_paths()`
- ✅ `compose_video.py` - 使用 `get_project_root()` 和 `get_script_paths()`
- ✅ `jimeng_client.py` - 使用 `get_env()`（兼容模式）

#### 配置文件
- ✅ `.env` - 新增 DeepSeek API 配置
- ✅ `.env.example.txt` - 更新配置示例

#### 文档
- ✅ `CLAUDE.md` - 更新架构说明
- ✅ `REFACTOR_NOTES.md` - 本文档

## 重构效果

### 优势

1. **一致性** ✨
   - 所有脚本使用相同的路径计算方式
   - 统一从 `utils.py` 获取路径

2. **可维护性** 🔧
   - 目录结构调整时只需修改 `utils.py`
   - 不需要逐个修改所有脚本

3. **安全性** 🔒
   - 移除硬编码 API Key
   - 统一的环境变量管理

4. **可读性** 📖
   - `get_script_paths()` 返回清晰的路径字典
   - 代码意图更明确

### 迁移指南

#### 旧代码
```python
# ❌ 旧方式（不一致）
base_dir = Path(__file__).parent.parent.parent.parent.parent  # 5级？
video_path = base_dir / "raw_materials" / "videos" / f"{script_id}.mp4"
api_key = os.environ.get("GEMINI_API_KEY")
```

#### 新代码
```python
# ✅ 新方式（统一）
from utils import get_script_paths, get_env

paths = get_script_paths(script_id)
video_path = paths["video"]
api_key = get_env("GEMINI_API_KEY")
```

## 验证结果

运行验证脚本通过：
```
✅ 项目根目录: D:\channel\video_projects\2nd_video
✅ 环境变量加载: 已配置
✅ 路径生成: 正常
```

## 向后兼容性

- ✅ 所有原有功能保持不变
- ✅ 脚本调用方式不变
- ✅ 输入输出路径不变

## 未来优化建议

1. **类型提示**: 为 `utils.py` 添加完整的类型注解
2. **单元测试**: 为路径管理函数添加测试用例
3. **配置验证**: 在启动时检查必需的环境变量
4. **日志系统**: 统一的日志输出格式

## 总结

这次重构解决了**路径计算不一致**和**配置管理分散**两大架构问题，提升了代码的可维护性和安全性。所有脚本现在都使用统一的 `utils.py` 模块，确保了项目的长期可维护性。
