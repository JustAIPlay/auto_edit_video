import json
import os
import re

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

def rebuild():
    if not os.path.exists(INPUT_JSON) or not os.path.exists(REFINED_TXT):
        print("错误：找不到输入文件，请确保前几步已运行成功。")
        return

    # 1. 加载字级时间轴库
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
        # 提取所有单词/字的时间轴，平铺成一个列表
        all_words = []
        for segment in data['segments']:
            all_words.extend(segment['words'])
    
    # 2. 加载大模型优化后的断句
    with open(REFINED_TXT, 'r', encoding='utf-8') as f:
        refined_lines = [line.strip() for line in f if line.strip()]

    # 3. 预计算每一行字幕的开始时间
    line_data = []
    word_ptr = 0
    total_words = len(all_words)

    for line in refined_lines:
        clean_line = re.sub(r'[^\w]', '', line)
        line_len = len(clean_line)
        
        if word_ptr < total_words:
            # 记录当前行的开始时间和对应的文字
            start_time = all_words[word_ptr]['start']
            # 记录当前行最后一个字的原始结束时间（备用，用于最后一行）
            end_ptr = min(word_ptr + line_len - 1, total_words - 1)
            last_word_end = all_words[end_ptr]['end']
            
            line_data.append({
                "text": line,
                "start": start_time,
                "last_word_end": last_word_end
            })
            word_ptr += line_len

    # 4. 根据“下一条开始即为本条结束”的逻辑生成 SRT
    srt_content = []
    total_lines = len(line_data)

    for i in range(total_lines):
        current = line_data[i]
        start_time = current['start']
        
        # 核心逻辑：如果不是最后一行，结束时间 = 下一行的开始时间
        if i < total_lines - 1:
            end_time = line_data[i+1]['start']
        else:
            # 如果是最后一行，使用其最后一个字的原始结束时间
            end_time = current['last_word_end']

        # 生成 SRT 条目
        srt_content.append(f"{i+1}")
        srt_content.append(f"{format_time(start_time)} --> {format_time(end_time)}")
        srt_content.append(current['text'])
        srt_content.append("")

    # 5. 保存最终结果
    with open(OUTPUT_SRT, 'w', encoding='utf-8') as f:
        f.write("\n".join(srt_content))
    
    print(f"🎉 成功！最终优化版字幕已生成：{OUTPUT_SRT}")

if __name__ == "__main__":
    rebuild()