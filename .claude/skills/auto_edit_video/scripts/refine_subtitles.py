import json
import os
import sys
import io
from pathlib import Path
from openai import OpenAI

# 修复 Windows 控制台编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# ================= 配置区 =================
API_KEY = "sk-cp62qokdskryp7xah4tgprthyflgvnbkbmv3jf3cvqnz4v5w"  # 请替换为实际的 API Key
BASE_URL = "https://maas-api.lanyun.net/v1"
MODEL_NAME = "/maas/deepseek-ai/DeepSeek-V3.2"

INPUT_JSON = r"d:\channel\video_projects\2nd_video\output\subtitles.json"
OUTPUT_TXT = r"d:\channel\video_projects\2nd_video\output\refined_text.txt"
# ==========================================

def get_refined_text(raw_text):
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    
    prompt = f"""你是一个短视频字幕优化专家。请对以下文案进行：
1. **纠错校正**：修正错别字，确保语境正确（例如将“辅科”修正为“妇科”）。
2. **断句优化**：每行不超过 15 个字，根据语义自然断句，不要打断词组。

**要求：**
- **严禁**增加、删除或大幅修改原意，必须保持文字基本顺序与原话一致。
- 只返回断句后的结果，每行一句，不要带任何序号或解释。
- **保留原有的标点符号**，确保语义完整。

**待处理文案：**
{raw_text}"""

    try:
        print("正在调用 DeepSeek 进行语义优化...")
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个专业的数据处理助手，严格遵守输出格式。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3, # 降低随机性，保证稳定性
            stream=False
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"调用失败: {e}")
        return None

def improve(input_json, output_txt, output_json):
    if not os.path.exists(input_json):
        print(f"错误：找不到输入文件 {input_json}")
        return

    # 1. 读取原始 JSON
    with open(input_json, 'r', encoding='utf-8') as f:
        data = json.load(f)
        raw_text = data.get("full_text", "")
        segments = data.get("segments", [])

    if not raw_text:
        print("错误：JSON 文件中没有文字内容")
        return

    # 2. 调用大模型优化
    refined_result = get_refined_text(raw_text)

    if not refined_result:
        print("处理失败。")
        return

    # 3. 将优化后的文本映射回 segments
    # 策略：保持 segments 的时间戳不变，根据字符位置更新文本
    refined_chars = list(refined_result.replace('\n', ''))  # 移除换行符进行字符映射

    # 计算每个 segment 在原始文本中的字符范围
    char_positions = []
    current_pos = 0
    for seg in segments:
        seg_text = seg['text']
        seg_len = len(seg_text)
        char_positions.append((current_pos, current_pos + seg_len))
        current_pos += seg_len

    # 根据字符位置分配优化后的文本到 segments
    refined_segments = []
    for i, seg in enumerate(segments):
        start_pos, end_pos = char_positions[i]
        # 分配对应位置的优化文本
        refined_seg_text = ''.join(refined_chars[start_pos:min(end_pos, len(refined_chars))])

        refined_segments.append({
            "id": seg['id'],
            "start": seg['start'],
            "end": seg['end'],
            "text": refined_seg_text
        })

    # 4. 生成 refined.json
    refined_data = {
        "script_id": data.get("script_id"),
        "full_text": refined_result,
        "segments": refined_segments
    }

    # 5. 保存结果
    with open(output_txt, 'w', encoding='utf-8') as f:
        f.write(refined_result)

    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(refined_data, f, ensure_ascii=False, indent=2)

    print(f"✅ 优化完成！")
    print(f"   - 断句文本: {output_txt}")
    print(f"   - 优化时间轴: {output_json}")
    print("-" * 30)
    print("预览前几行内容：")
    print("\n".join(refined_result.splitlines()[:5]))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python refine_subtitles.py <script_id>")
        sys.exit(1)

    script_id = sys.argv[1]
    # 脚本在 .claude/skills/auto_edit_video/scripts/ 下，需要向上跳 5 级
    base_dir = Path(__file__).parent.parent.parent.parent.parent

    input_json = base_dir / "raw_materials" / "captions" / f"{script_id}_whisper.json"
    output_txt = base_dir / "raw_materials" / "copys" / f"{script_id}_refined.txt"
    output_json = base_dir / "raw_materials" / "captions" / f"{script_id}_refined.json"

    improve(str(input_json), str(output_txt), str(output_json))