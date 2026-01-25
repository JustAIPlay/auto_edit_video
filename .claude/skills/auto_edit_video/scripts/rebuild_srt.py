import json
import os
import sys
import re
import io
from pathlib import Path

# 修复 Windows 控制台编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# ================= 配置区 =================
INPUT_JSON = r"d:\channel\video_projects\2nd_video\output\subtitles.json"
REFINED_TXT = r"d:\channel\video_projects\2nd_video\output\refined_text.txt"
OUTPUT_SRT = r"d:\channel\video_projects\2nd_video\output\subtitles_final.srt"
# ==========================================

def format_time(seconds):
    millis = int((seconds - int(seconds)) * 1000)
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def rebuild(input_json=INPUT_JSON, refined_txt=REFINED_TXT, output_srt=OUTPUT_SRT):
    if not os.path.exists(input_json) or not os.path.exists(refined_txt):
        print("错误：找不到输入文件，请确保前几步已运行成功。")
        return

    # 1. 加载 segment 级别时间轴
    with open(input_json, 'r', encoding='utf-8') as f:
        data = json.load(f)
        segments = data['segments']

    # 2. 加载大模型优化后的断句
    with open(refined_txt, 'r', encoding='utf-8') as f:
        refined_lines = [line.strip() for line in f if line.strip()]

    # 3. 将优化后的断句与 segments 进行映射
    # 策略：基于字符位置逐行匹配 segments
    line_data = []
    seg_ptr = 0
    total_segments = len(segments)

    # 构建全局字符流
    all_text = ''.join([seg['text'] for seg in segments])

    for line in refined_lines:
        if seg_ptr >= total_segments:
            break

        # 找到当前行的开始位置
        line_clean = re.sub(r'[^\w]', '', line)
        if not line_clean:
            continue

        # 在全局文本中定位
        current_pos = sum(len(segments[i]['text']) for i in range(seg_ptr))

        # 找到匹配的 segment 起始
        start_time = None
        temp_pos = 0

        for i in range(seg_ptr, total_segments):
            seg_text = segments[i]['text']
            if line_clean in seg_text or seg_text in line_clean:
                start_time = segments[i]['start']
                # 累计时长估算
                seg_len = len(line_clean)
                total_chars = sum(len(segments[j]['text']) for j in range(i, min(i + 5, total_segments)))
                duration_ratio = seg_len / total_chars if total_chars > 0 else 0

                # 简单估算结束时间
                start_idx = i
                end_idx = i
                accum_chars = 0
                for j in range(i, total_segments):
                    accum_chars += len(segments[j]['text'])
                    end_idx = j
                    if accum_chars >= seg_len:
                        break

                end_time = segments[end_idx]['end']
                line_data.append({
                    "text": line,
                    "start": start_time,
                    "end": end_time
                })
                seg_ptr = end_idx + 1
                break

    # 4. 生成 SRT
    srt_content = []
    for i, line in enumerate(line_data):
        srt_content.append(f"{i+1}")
        srt_content.append(f"{format_time(line['start'])} --> {format_time(line['end'])}")
        srt_content.append(line['text'])
        srt_content.append("")

    # 5. 保存最终结果
    with open(output_srt, 'w', encoding='utf-8') as f:
        f.write("\n".join(srt_content))

    print(f"🎉 成功！最终优化版字幕已生成：{output_srt}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python rebuild_srt.py <script_id>")
        sys.exit(1)

    script_id = sys.argv[1]
    # 脚本在 .claude/skills/auto_edit_video/scripts/ 下，需要向上跳 5 级
    base_dir = Path(__file__).parent.parent.parent.parent.parent

    input_json = base_dir / "raw_materials" / "captions" / f"{script_id}_refined.json"
    refined_txt = base_dir / "raw_materials" / "copys" / f"{script_id}_refined.txt"
    output_srt = base_dir / "raw_materials" / "captions" / f"{script_id}_final.srt"

    rebuild(str(input_json), str(refined_txt), str(output_srt))