#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试动效功能
检查 scenes.json 中的 effect 字段是否正确
"""
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import json
from pathlib import Path
from utils import get_script_paths

def test_effects(script_id):
    """测试指定项目的动效配置"""
    paths = get_script_paths(script_id)
    scenes_json = paths["scenes"]
    
    if not scenes_json.exists():
        print(f"❌ 找不到分镜文件: {scenes_json}")
        return False
    
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes_data = json.load(f)
    
    # 兼容新旧格式
    if isinstance(scenes_data, dict) and "scenes" in scenes_data:
        scenes = scenes_data["scenes"]  # 新格式
    else:
        scenes = scenes_data  # 旧格式（纯数组）
    
    print(f"\n{'='*60}")
    print(f"📊 动效配置检查: {script_id}")
    print(f"{'='*60}\n")
    print(f"总场景数: {len(scenes)}")
    
    # 统计动效类型分布
    effect_stats = {}
    scenes_without_effect = []
    
    for scene in scenes:
        scene_num = scene.get('scene', '?')
        effect = scene.get('effect')
        
        if not effect:
            scenes_without_effect.append(scene_num)
            continue
        
        effect_type = effect.get('type', 'unknown')
        effect_stats[effect_type] = effect_stats.get(effect_type, 0) + 1
    
    # 显示统计结果
    print(f"\n动效类型分布:")
    print(f"{'-'*60}")
    for effect_type, count in sorted(effect_stats.items()):
        percentage = (count / len(scenes)) * 100
        print(f"  {effect_type:15s} | {count:3d} 个 ({percentage:5.1f}%)")
    
    if scenes_without_effect:
        print(f"\n⚠️ 警告: {len(scenes_without_effect)} 个场景缺少动效配置:")
        print(f"  场景编号: {scenes_without_effect}")
    else:
        print(f"\n✅ 所有场景都有动效配置")
    
    # 显示前5个场景的详细配置
    print(f"\n{'-'*60}")
    print(f"前 5 个场景的动效配置:")
    print(f"{'-'*60}")
    for i, scene in enumerate(scenes[:5]):
        scene_num = scene.get('scene', '?')
        effect = scene.get('effect', {})
        effect_type = effect.get('type', 'N/A')
        zoom_start = effect.get('zoom_start', 'N/A')
        zoom_end = effect.get('zoom_end', 'N/A')
        
        print(f"\n场景 {scene_num}:")
        print(f"  动效类型: {effect_type}")
        print(f"  缩放范围: {zoom_start} → {zoom_end}")
        print(f"  文案: {scene.get('text', '')[:40]}...")
    
    print(f"\n{'='*60}\n")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python test_effects.py <script_id>")
        print("例如: python test_effects.py AITSmx000087")
        sys.exit(1)
    
    test_effects(sys.argv[1])
