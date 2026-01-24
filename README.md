# Auto Edit Video Skill 🎬

这是一个基于 AI 的自动化视频剪辑与字幕生成工具，专门优化了中文解说类视频的制作流程。

## 🌟 核心功能

- **智能转录**：使用 `fast-whisper` 实现高精度的语音转文字。
- **语义字幕切分**：
  - 优先在标点符号（逗号、句号）处断句。
  - 使用 `jieba` 分词确保不会从词语中间切断。
  - 智能规避“的、了、着”等助词出现在行首。
- **音画自动对齐**：根据音频时间戳自动编排图片序列，支持帧对齐（30FPS）以消除长视频的累计误差。
- **一键合成**：自动调用 FFmpeg 将音频、图片、字幕合成 H.264 编码的高清视频。

## 🛠️ 安装要求

1. **FFmpeg**: 系统需安装 FFmpeg 并配置到环境变量。
2. **Python 依赖**:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 使用方法

### 1. 生成字幕
```bash
python scripts/transcribe_whisper.py <音频路径> --output_dir <输出目录>
```

### 2. 合成视频
准备好图片素材并命名为 `1.jpg`, `2.jpg`... 放入素材目录，然后运行：
```bash
python scripts/compose_video.py <素材根目录>
```

## 📂 目录结构

- `scripts/`: 核心处理脚本。
- `definitions.json`: Skill 定义文件（用于 Claude 扩展）。
- `requirements.txt`: 依赖列表。

## ⚖️ 许可证

MIT License