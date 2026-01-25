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

# 导入同目录下的 jimeng_client
from jimeng_client import JimengClient

def generate_images(script_id, limit=None):
    """
    根据分镜脚本生成图片
    limit: 限制生成的图片数量，None 表示全部生成
    """
    # 脚本在 .claude/skills/auto_edit_video/scripts/ 下，需要向上跳 5 级
    base_dir = Path(__file__).parent.parent.parent.parent.parent
    copy_dir = base_dir / "raw_materials" / "copys"
    scenes_json = copy_dir / f"{script_id}_scenes.json"
    images_dir = base_dir / "raw_materials" / "images" / script_id
    
    if not scenes_json.exists():
        print(f"❌ 找不到分镜文件: {scenes_json}")
        return False

    client = JimengClient()
    if not client.session_id:
        print("❌ 错误: 未在 .env 中设置 JIMENG_SESSION_ID")
        return False
    
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes = json.load(f)
    
    images_dir.mkdir(parents=True, exist_ok=True)
    
    results = []
    print(f"🚀 正在为项目 {script_id} 生成图片...")
    if limit:
        print(f"⚠️ 测试模式: 仅生成前 {limit} 张图片")
        scenes = scenes[:limit]

    for scene in scenes:
        idx = scene['scene']
        # 如果已经有图片路径且文件存在，跳过（可选，为了断点续传）
        if scene.get('image_path') and Path(scene['image_path']).exists():
            print(f"⏩ 分镜 {idx} 已有图片，跳过")
            continue

        prompt = scene['prompt']
        print(f"🎨 正在生成分镜 {idx} 的图片: {prompt[:50]}...")
        
        try:
            images = client.text_to_image(
                prompt=prompt,
                output_dir=str(images_dir),
                filename_prefix=f"scene_{idx:03d}"
            )
            if images and len(images) > 0:
                main_image = images[0]
                scene['image_path'] = str(Path(main_image['local_path']).absolute())
                print(f"✅ 分镜 {idx} 生图成功")
        except Exception as e:
            print(f"❌ 生成分镜 {idx} 失败: {e}")
            
    # 直接保存完整的 scenes 列表，而不是过滤后的 results
    with open(scenes_json, 'w', encoding='utf-8') as f:
        json.dump(scenes, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 图片生成尝试完成。")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python generate_images.py <script_id> [--test-first]")
        sys.exit(1)
    
    script_id = sys.argv[1]
    limit = 1 if "--test-first" in sys.argv else None
    
    generate_images(script_id, limit)