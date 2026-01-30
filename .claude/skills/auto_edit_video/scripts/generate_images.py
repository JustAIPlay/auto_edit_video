#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils import get_script_paths

# 导入同目录下的 jimeng_client
from jimeng_client import JimengClient

def generate_single_image(client, scene, script_id, images_dir):
    """
    为单个场景生成图片
    """
    idx = scene['scene']
    
    # 如果已经有图片路径且文件存在，跳过
    if scene.get('image_path') and Path(scene['image_path']).exists():
        return {
            'success': True,
            'scene': idx,
            'skipped': True,
            'message': f"分镜 {idx} 已有图片，跳过"
        }
    
    prompt = scene['prompt']
    
    try:
        # 使用新的命名规则：script_id_scene.png
        filename_prefix = f"{script_id}_{idx}"
        
        images = client.text_to_image(
            prompt=prompt,
            output_dir=str(images_dir),
            filename_prefix=filename_prefix
        )
        
        if images and len(images) > 0:
            main_image = images[0]
            image_path = str(Path(main_image['local_path']).absolute())
            
            return {
                'success': True,
                'scene': idx,
                'skipped': False,
                'image_path': image_path,
                'message': f"分镜 {idx} 生图成功"
            }
        else:
            return {
                'success': False,
                'scene': idx,
                'skipped': False,
                'message': f"分镜 {idx} 生图失败：未返回图片"
            }
            
    except Exception as e:
        return {
            'success': False,
            'scene': idx,
            'skipped': False,
            'message': f"分镜 {idx} 生图失败: {e}"
        }


def generate_images(script_id, limit=None, batch_size=30):
    """
    根据分镜脚本批量并发生成图片
    
    Args:
        script_id: 项目标识符
        limit: 限制生成的图片数量，None 表示全部生成
        batch_size: 每批并发生成的数量，默认30
    """
    # 使用统一的路径管理
    paths = get_script_paths(script_id)
    scenes_json = paths["scenes"]
    images_dir = paths["images_dir"]
    
    if not scenes_json.exists():
        print(f"❌ 找不到分镜文件: {scenes_json}")
        return False

    client = JimengClient()
    if not client.session_id:
        print("❌ 错误: 未在 .env 中设置 JIMENG_SESSION_ID")
        return False
    
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes_data = json.load(f)
    
    # 兼容新旧格式
    if isinstance(scenes_data, dict) and "scenes" in scenes_data:
        scenes = scenes_data["scenes"]  # 新格式
    else:
        scenes = scenes_data  # 旧格式（纯数组）
    
    images_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"🚀 正在为项目 {script_id} 生成图片...")
    print(f"📊 总场景数: {len(scenes)}")
    
    if limit:
        print(f"⚠️ 测试模式: 仅生成前 {limit} 张图片")
        scenes = scenes[:limit]
    
    # 按批次处理
    total_scenes = len(scenes)
    total_batches = (total_scenes + batch_size - 1) // batch_size
    
    print(f"📦 批次配置: 每批 {batch_size} 张，共 {total_batches} 批")
    print(f"{'='*60}")
    
    success_count = 0
    failed_count = 0
    skipped_count = 0
    
    for batch_idx in range(total_batches):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, total_scenes)
        batch_scenes = scenes[start_idx:end_idx]
        
        print(f"\n🔄 批次 {batch_idx + 1}/{total_batches}: 处理场景 {start_idx + 1}-{end_idx}")
        print(f"{'-'*60}")
        
        # 批量并发生成
        with ThreadPoolExecutor(max_workers=batch_size) as executor:
            # 提交所有任务
            futures = {
                executor.submit(generate_single_image, client, scene, script_id, images_dir): scene
                for scene in batch_scenes
            }
            
            # 处理完成的任务
            for future in as_completed(futures):
                scene = futures[future]
                try:
                    result = future.result()
                    
                    if result['skipped']:
                        print(f"⏩ {result['message']}")
                        skipped_count += 1
                    elif result['success']:
                        # 更新场景的 image_path
                        scene['image_path'] = result['image_path']
                        print(f"✅ {result['message']}")
                        success_count += 1
                    else:
                        print(f"❌ {result['message']}")
                        failed_count += 1
                        
                except Exception as e:
                    scene_idx = scene.get('scene', '?')
                    print(f"❌ 分镜 {scene_idx} 处理异常: {e}")
                    failed_count += 1
        
        # 批次间隔（避免API限流）
        if batch_idx < total_batches - 1:
            print(f"\n⏸️  批次间隔：等待 2 秒...")
            time.sleep(2)
    
    # 保存更新后的 scenes.json（保持元数据）
    print(f"\n{'='*60}")
    print(f"💾 保存更新后的场景配置...")
    
    if isinstance(scenes_data, dict) and "metadata" in scenes_data:
        # 新格式：保持 metadata
        scenes_data["scenes"] = scenes
        output_data = scenes_data
    else:
        # 旧格式：保持兼容
        output_data = scenes
    
    with open(scenes_json, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    # 统计结果
    print(f"\n{'='*60}")
    print(f"✅ 图片生成完成！")
    print(f"📊 统计结果:")
    print(f"   - 成功: {success_count} 张")
    print(f"   - 失败: {failed_count} 张")
    print(f"   - 跳过: {skipped_count} 张")
    print(f"   - 总计: {total_scenes} 张")
    print(f"{'='*60}")
    
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python generate_images.py <script_id> [--test-first]")
        sys.exit(1)
    
    script_id = sys.argv[1]
    limit = 1 if "--test-first" in sys.argv else None
    
    generate_images(script_id, limit)