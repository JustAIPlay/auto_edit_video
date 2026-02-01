#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证场景拆分结果（第二次测试）"""
import json

# 读取结果文件
with open('raw_materials/copys/AITSlyx008912_scenes.json', 'r', encoding='utf-8') as f:
    scenes = json.load(f)

print("="*60)
print("📊 场景拆分结果验证（第二次测试）")
print("="*60)

# 1. 基本统计
print(f"\n✅ 分镜总数: {len(scenes)}")
print(f"   期望数量: 约 100 个（音频时长/5，504秒/5 ≈ 100）")
print(f"   实际数量: {len(scenes)} 个")
print(f"   差异: {abs(len(scenes) - 100)} 个 ({abs(len(scenes) - 100)/100*100:.1f}%)")

# 2. 字段完整性
missing_prompt = [s for s in scenes if 'prompt' not in s or not s.get('prompt')]
missing_text = [s for s in scenes if 'text' not in s or not s.get('text')]
missing_scene = [s for s in scenes if 'scene' not in s]

print(f"\n✅ 字段完整性检查:")
print(f"   总场景数: {len(scenes)}")
print(f"   缺失 scene: {len(missing_scene)} 个")
print(f"   缺失 text: {len(missing_text)} 个")
print(f"   缺失 prompt: {len(missing_prompt)} 个")
print(f"   所有场景都有完整字段: {len(missing_scene) == 0 and len(missing_text) == 0 and len(missing_prompt) == 0}")

# 3. 字数统计
lengths = [len(s['text']) for s in scenes]
print(f"\n📊 字数统计:")
print(f"   平均字数: {sum(lengths)/len(lengths):.1f}")
print(f"   最短: {min(lengths)} 字")
print(f"   最长: {max(lengths)} 字")
print(f"   少于20字: {sum(1 for l in lengths if l < 20)} 个 ({sum(1 for l in lengths if l < 20)/len(lengths)*100:.1f}%)")
print(f"   20-50字: {sum(1 for l in lengths if 20 <= l <= 50)} 个 ({sum(1 for l in lengths if 20 <= l <= 50)/len(lengths)*100:.1f}%)")
print(f"   超过50字: {sum(1 for l in lengths if l > 50)} 个 ({sum(1 for l in lengths if l > 50)/len(lengths)*100:.1f}%)")

# 4. Scene 序号检查
scene_nums = [s['scene'] for s in scenes]
expected_nums = list(range(1, len(scenes) + 1))
if scene_nums == expected_nums:
    print(f"\n✅ Scene 序号检查: 正确（从1开始连续递增）")
else:
    print(f"\n⚠️ Scene 序号检查: 有问题")
    print(f"   期望: {expected_nums[:10]}...")
    print(f"   实际: {scene_nums[:10]}...")

# 5. 前3个分镜示例
print(f"\n📝 前3个分镜示例:")
for i, scene in enumerate(scenes[:3], 1):
    print(f"\n   分镜 {scene['scene']}:")
    print(f"     文本: {scene['text']}")
    print(f"     字数: {len(scene['text'])}")
    print(f"     提示词: {scene['prompt'][:80]}...")

# 6. 对比第一次测试
print(f"\n📈 对比第一次测试:")
print(f"   第一次: 59 个分镜")
print(f"   第二次: {len(scenes)} 个分镜")
print(f"   增加: {len(scenes) - 59} 个分镜 ({((len(scenes) - 59)/59*100):.1f}%)")
print(f"   更接近期望值: {'✅ 是' if abs(len(scenes) - 100) < abs(59 - 100) else '❌ 否'}")

print("\n" + "="*60)
