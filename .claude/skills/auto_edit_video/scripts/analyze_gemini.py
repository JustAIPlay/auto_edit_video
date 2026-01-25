#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import json
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(Path(__file__).parent.parent.parent.parent.parent / ".env")

try:
    import requests
except ImportError:
    print("请先安装 requests: pip install requests")
    sys.exit(1)

def analyze_scenes(script_id):
    """使用 Gemini REST API 分析文案并生成分镜（支持系统代理）"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ 请在 .env 中设置 GEMINI_API_KEY")
        return False

    # 脚本在 .claude/skills/auto_edit_video/scripts/ 下，需要向上跳 5 级
    base_dir = Path(__file__).parent.parent.parent.parent.parent
    copy_dir = base_dir / "raw_materials" / "copys"
    transcript_path = copy_dir / f"{script_id}_refined.txt"

    if not transcript_path.exists():
        print(f"❌ 找不到文案文件: {transcript_path}")
        return False

    # 优先级：.env 中的 GEMINI_MODEL > 默认值
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.0-pro-exp-02-05")
    print(f"🤖 使用模型: {model_name}")

    with open(transcript_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # 从根目录读取 prompt.md
    prompt_path = base_dir / "prompt.md"
    if not prompt_path.exists():
        print(f"❌ 找不到提示词文件: {prompt_path}")
        return False

    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # 填充文案内容
    prompt = prompt_template.replace("{text}", text)

    print(f"🚀 正在为项目 {script_id} 请求 Gemini 分析分镜 (使用 REST API)...")

    # 使用 REST API 调用（requests 会自动使用系统代理设置）
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 20000
        }
    }

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()

        # 解析响应
        if "candidates" not in result or not result["candidates"]:
            print("❌ Gemini 返回空响应")
            print("原始响应:", json.dumps(result, ensure_ascii=False, indent=2))
            return False

        content = result["candidates"][0]["content"]["parts"][0]["text"]

        # 清理 markdown 代码块标记
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        scenes = json.loads(content.strip())

        output_path = copy_dir / f"{script_id}_scenes.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(scenes, f, ensure_ascii=False, indent=2)

        print(f"✅ 分镜分析完成: {output_path}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"❌ 请求 Gemini API 失败: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ 解析 JSON 失败: {e}")
        print("原始输出:", content)
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python analyze_gemini.py <script_id>")
        sys.exit(1)

    analyze_scenes(sys.argv[1])
