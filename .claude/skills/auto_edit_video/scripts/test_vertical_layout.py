#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
9:16 竖屏视频布局测试工具

用于测试单个场景的竖屏视频生成效果
"""

import sys
import io
import json
import argparse
from pathlib import Path

# 设置 UTF-8 输出（必须在导入 utils 之前）
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from utils import run_command, format_ffmpeg_path, check_env, get_ffmpeg_cmd, get_script_paths
from vertical_layout import (
    generate_vertical_layout_filter,
    generate_vertical_zoompan_filter,
    generate_subtitle_style,
    print_layout_info
)


def test_vertical_layout(script_id, scene_number, duration=5.0, with_subtitles=False):
    """
    测试单个场景的 9:16 竖屏视频生成
    
    Args:
        script_id: 脚本 ID
        scene_number: 场景编号
        duration: 视频时长（秒）
        with_subtitles: 是否添加字幕
    """
    print_layout_info()
    print()
    
    # 获取路径
    paths = get_script_paths(script_id)
    scenes_json = paths["scenes"]
    srt_path = paths["caption_final_srt"]
    output_dir = Path("d:/channel/video_projects/2nd_video/test_outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not scenes_json.exists():
        print(f"❌ 找不到 scenes.json: {scenes_json}")
        return False
    
    # 读取场景数据
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes_data = json.load(f)
    
    # 兼容新旧格式
    if isinstance(scenes_data, dict) and "scenes" in scenes_data:
        scenes = scenes_data["scenes"]  # 新格式
    else:
        scenes = scenes_data  # 旧格式（纯数组）
    
    # 查找指定场景
    target_scene = None
    for scene in scenes:
        if scene['scene'] == scene_number:
            target_scene = scene
            break
    
    if not target_scene:
        print(f"❌ 找不到场景 {scene_number}")
        return False
    
    # 获取图片路径
    img_path = Path(target_scene['image_path'])
    if not img_path.exists():
        print(f"❌ 图片不存在: {img_path}")
        return False
    
    # 检查是否有图片路径
    if 'image_path' not in target_scene:
        print(f"❌ 场景 {scene_number} 还没有生成图片")
        print()
        print("💡 请先运行：")
        print(f"   python generate_images.py {script_id}")
        print()
        return False
    
    print(f"🎬 测试场景: {scene_number}")
    print(f"📷 图片: {img_path.name}")
    print(f"📝 文案: {target_scene['text'][:50]}...")
    print()
    
    # 获取动效配置
    effect = target_scene.get('effect', {'type': 'zoom_in', 'zoom_start': 1.0, 'zoom_end': 1.2})
    print(f"🎨 动效类型: {effect['type']}")
    print()
    
    # 生成输出文件名
    output_filename = f"{script_id}_scene_{scene_number:03d}_vertical_test.mp4"
    output_path = output_dir / output_filename
    
    # 生成 zoompan 滤镜
    FPS = 30
    zoompan_filter = generate_vertical_zoompan_filter(effect, duration, FPS)
    print(f"🔧 Zoompan 滤镜:")
    print(f"   {zoompan_filter}")
    print()
    
    # 生成布局滤镜
    layout_filters = generate_vertical_layout_filter()
    print(f"🔧 布局滤镜 ({len(layout_filters)} 个):")
    for i, f in enumerate(layout_filters, 1):
        print(f"   {i}. {f[:80]}...")
    print()
    
    # 构建完整滤镜链
    full_filter = zoompan_filter + "," + ",".join(layout_filters)
    
    # 如果需要添加字幕
    if with_subtitles and srt_path.exists():
        srt_path_fixed = format_ffmpeg_path(str(srt_path))
        subtitle_style = generate_subtitle_style()
        full_filter += f",subtitles='{srt_path_fixed}':force_style='{subtitle_style}'"
        print("📝 添加字幕:")
        print(f"   样式: {subtitle_style}")
        print()
    
    # 检查环境
    if not check_env():
        return False
    
    # 生成测试视频
    print(f"🎥 生成测试视频...")
    print(f"   输出: {output_path}")
    print()
    
    cmd = [
        get_ffmpeg_cmd(),
        '-loop', '1',
        '-i', str(img_path.absolute()),
        '-vf', full_filter,
        '-t', str(duration),
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-r', str(FPS),
        '-y', str(output_path)
    ]
    
    if run_command(cmd, "视频生成失败") is None:
        return False
    
    print()
    print("=" * 60)
    print(f"✅ 测试视频生成成功!")
    print(f"📁 文件位置: {output_path}")
    print(f"📐 分辨率: 1080x1920 (9:16)")
    print(f"⏱️  时长: {duration}秒")
    print("=" * 60)
    
    return True


def test_static_frame(script_id, scene_number):
    """
    生成单帧静态图片（用于快速预览布局）
    
    Args:
        script_id: 脚本 ID
        scene_number: 场景编号
    """
    # 获取路径
    paths = get_script_paths(script_id)
    scenes_json = paths["scenes"]
    output_dir = Path("d:/channel/video_projects/2nd_video/test_outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not scenes_json.exists():
        print(f"❌ 找不到 scenes.json: {scenes_json}")
        return False
    
    # 读取场景数据
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes_data = json.load(f)
    
    # 兼容新旧格式
    if isinstance(scenes_data, dict) and "scenes" in scenes_data:
        scenes = scenes_data["scenes"]  # 新格式
    else:
        scenes = scenes_data  # 旧格式（纯数组）
    
    # 查找指定场景
    target_scene = None
    for scene in scenes:
        if scene['scene'] == scene_number:
            target_scene = scene
            break
    
    if not target_scene:
        print(f"❌ 找不到场景 {scene_number}")
        return False
    
    # 检查是否有图片路径
    if 'image_path' not in target_scene:
        print(f"❌ 场景 {scene_number} 还没有生成图片")
        print()
        print("💡 请先运行：")
        print(f"   python generate_images.py {script_id}")
        print()
        return False
    
    # 获取图片路径
    img_path = Path(target_scene['image_path'])
    if not img_path.exists():
        print(f"❌ 图片文件不存在: {img_path}")
        print()
        print("💡 请运行以下命令重新生成：")
        print(f"   python test_one_image.py {script_id} {scene_number}")
        print()
        return False
    
    print(f"🖼️  生成静态预览图...")
    
    # 生成输出文件名
    output_filename = f"{script_id}_scene_{scene_number:03d}_vertical_preview.png"
    output_path = output_dir / output_filename
    
    # 检查环境
    if not check_env():
        return False
    
    # 生成布局滤镜（不需要 zoompan）
    layout_filters = generate_vertical_layout_filter()
    full_filter = "scale=1080:810," + ",".join(layout_filters)
    
    # 生成静态图片
    cmd = [
        get_ffmpeg_cmd(),
        '-i', str(img_path.absolute()),
        '-vf', full_filter,
        '-frames:v', '1',
        '-y', str(output_path)
    ]
    
    if run_command(cmd, "图片生成失败") is None:
        return False
    
    print(f"✅ 预览图生成成功: {output_path}")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="测试 9:16 竖屏视频布局")
    parser.add_argument("script_id", help="脚本 ID")
    parser.add_argument("scene_number", type=int, help="场景编号")
    parser.add_argument("--duration", "-d", type=float, default=5.0,
                       help="视频时长（秒），默认 5 秒")
    parser.add_argument("--subtitles", "-s", action="store_true",
                       help="添加字幕")
    parser.add_argument("--preview", "-p", action="store_true",
                       help="仅生成静态预览图（不生成视频）")
    
    args = parser.parse_args()
    
    if args.preview:
        test_static_frame(args.script_id, args.scene_number)
    else:
        test_vertical_layout(args.script_id, args.scene_number, 
                           args.duration, args.subtitles)
