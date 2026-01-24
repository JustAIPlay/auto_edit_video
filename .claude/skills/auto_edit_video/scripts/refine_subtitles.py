import json
import os
from openai import OpenAI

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
- 只返回断句后的结果，每行一句，不要带任何序号、标点符号或解释。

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

def main():
    if not os.path.exists(INPUT_JSON):
        print(f"错误：找不到输入文件 {INPUT_JSON}")
        return

    # 1. 读取原始 JSON 文本
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
        raw_text = data.get("text", "")

    if not raw_text:
        print("错误：JSON 文件中没有文字内容")
        return

    # 2. 调用大模型
    refined_result = get_refined_text(raw_text)

    if refined_result:
        # 3. 保存结果
        with open(OUTPUT_TXT, 'w', encoding='utf-8') as f:
            f.write(refined_result)
        print(f"成功！优化后的文案已保存至: {OUTPUT_TXT}")
        print("-" * 30)
        print("预览前几行内容：")
        print("\n".join(refined_result.splitlines()[:5]))
    else:
        print("处理失败。")

if __name__ == "__main__":
    main()