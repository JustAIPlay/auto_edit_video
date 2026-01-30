import json
import os
import sys
import io
from pathlib import Path
from openai import OpenAI
from utils import get_env, get_script_paths, get_project_root

# 修复 Windows 控制台编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def get_refined_text(raw_text):
    """调用 DeepSeek API 优化文案"""
    # 使用统一的环境变量管理
    api_key = get_env("DEEPSEEK_API_KEY")
    base_url = get_env("DEEPSEEK_BASE_URL", "https://maas-api.lanyun.net/v1")
    model_name = get_env("DEEPSEEK_MODEL", "/maas/deepseek-ai/DeepSeek-V3.2")
    
    if not api_key:
        print("❌ 请在 .env 中设置 DEEPSEEK_API_KEY")
        return None
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 读取提示词模板
    prompt_path = get_project_root() / "PROMPTS" / "refine_subtitles.md"
    if not prompt_path.exists():
        print(f"❌ 找不到提示词文件: {prompt_path}")
        return None
    
    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()
    
    # 填充文案内容
    prompt = prompt_template.replace("{raw_text}", raw_text)
    
    # 读取系统提示词
    system_prompt_path = get_project_root() / "PROMPTS" / "refine_subtitles_system.md"
    if system_prompt_path.exists():
        with open(system_prompt_path, 'r', encoding='utf-8') as f:
            system_content = f.read().strip()
    else:
        system_content = "你是一个专业的数据处理助手，严格遵守输出格式。"

    try:
        print(f"🤖 正在调用 DeepSeek ({model_name}) 进行语义优化...")
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_content},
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
    # 使用统一的路径管理
    paths = get_script_paths(script_id)
    
    input_json = paths["caption_whisper_json"]
    output_txt = paths["copy_refined"]
    output_json = paths["caption_refined_json"]

    improve(str(input_json), str(output_txt), str(output_json))
