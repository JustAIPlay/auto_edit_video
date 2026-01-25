#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import json
import subprocess
from pathlib import Path
from utils import run_command, format_ffmpeg_path, check_env, get_ffmpeg_cmd

def get_ffprobe_cmd():
    """获取 ffprobe 命令路径（优先使用本地安装）"""
    PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent
    ffprobe_path = PROJECT_ROOT / "tools" / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffprobe.exe"
    return str(ffprobe_path) if ffprobe_path.exists() else "ffprobe"

def get_audio_duration(audio_path):
    """获取音频时长（秒）"""
    cmd = [
        get_ffprobe_cmd(), '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', str(audio_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(result.stdout.strip())

def compose_video(script_id):
    """根据脚本 ID 合成最终视频"""
    if not check_env():
        return False

    # 脚本在 .claude/skills/auto_edit_video/scripts/ 下，需要向上跳 5 级
    base_dir = Path(__file__).parent.parent.parent.parent.parent
    caption_dir = base_dir / "raw_materials" / "captions"
    copy_dir = base_dir / "raw_materials" / "copys"
    audio_dir = base_dir / "raw_materials" / "audios"
    finals_dir = base_dir / "finals"
    
    scenes_json = copy_dir / f"{script_id}_scenes.json"
    captions_json = caption_dir / f"{script_id}_refined.json"  # 优化后的 segment 级别时间轴
    audio_path = audio_dir / f"{script_id}.mp3"
    srt_path = caption_dir / f"{script_id}_final.srt"  # 最终优化字幕
    output_video = finals_dir / f"{script_id}_final.mp4"
    concat_file = caption_dir / f"{script_id}_concat.txt"

    if not scenes_json.exists() or not audio_path.exists() or not captions_json.exists():
        print(f"❌ 找不到必要文件 (scenes.json, captions.json 或 audio.mp3)")
        return False

    # 确保输出目录存在
    finals_dir.mkdir(parents=True, exist_ok=True)

    print(f"🚀 正在合成项目: {script_id} ...")
    
    # 1. 准备数据
    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes = json.load(f)
    
    with open(captions_json, 'r', encoding='utf-8') as f:
        caption_data = json.load(f)
        segments = caption_data.get('segments', [])

    # 2. 计算每一镜的时长 (音画对齐核心逻辑)
    # 假设 scenes 和 segments 在叙事顺序上是一致的
    # 我们需要找到每个 Scene 对应的 Segments 范围
    
    # 辅助函数：标准化文本（去除标点和空格）以便匹配
    def normalize(text):
        return "".join(c for c in text if c.isalnum())

    # 全局时间偏移修正 (秒)，如果声音比画面快，设为正值；反之设为负值
    GLOBAL_OFFSET = 0.0
    FPS = 30 # 提高帧率以获得更精细的时间控制

    # 2. 核心逻辑：建立字幕片段与分镜图片的映射
    # 我们根据字幕的时间戳来决定什么时候切换图片
    has_written_file = False
    
    # 建立分镜文本到图片的快速索引
    text_to_img = {}
    for s in scenes:
        img_path = Path(s['image_path'])
        if not img_path.exists():
            alt_path = img_path.parent / img_path.name.replace('_0.png', '.png')
            if alt_path.exists(): img_path = alt_path
        text_to_img[normalize(s['text'])] = img_path.absolute().as_posix()

    # 预先获取一个兜底路径
    default_img = next(iter(text_to_img.values())) if text_to_img else ""
    
    # 遍历原始字幕片段，为每个片段分配对应的分镜图
    current_scene_idx = 0
    current_video_time = 0.0 # 记录已生成的视频精确时长（基于帧数）
    
    with open(concat_file, 'w', encoding='utf-8') as f:
        # 写入文件头注释，方便调试
        f.write(f"# FPS: {FPS}\n")

        for i, seg in enumerate(segments):
            seg_text = normalize(seg['text'])
            # 目标时间点（加上偏移）
            target_start = seg['start'] + GLOBAL_OFFSET
            target_end = seg['end'] + GLOBAL_OFFSET
            
            # 找到最匹配的分镜图
            img_path = None
            temp_idx = current_scene_idx
            while temp_idx < len(scenes):
                scene = scenes[temp_idx]
                scene_text_norm = normalize(scene['text'])
                if seg_text in scene_text_norm or scene_text_norm in seg_text:
                    img_path = text_to_img.get(scene_text_norm)
                    current_scene_idx = temp_idx 
                    break
                temp_idx += 1
            
            if not img_path:
                img_path = text_to_img.get(normalize(scenes[min(current_scene_idx, len(scenes)-1)]['text']), default_img)

            if not img_path:
                print(f"⚠️ 警告: 无法找到图片，跳过片段: {seg['text']}")
                continue

            # --- 帧对齐核心算法 ---
            
            # 1. 处理空隙 (Gap)
            # 只有当目标开始时间明显晚于当前视频时间（超过1帧）时才补黑/补图
            if target_start > current_video_time + (1.0/FPS):
                gap_duration = target_start - current_video_time
                # 量化空隙时长
                gap_frames = round(gap_duration * FPS)
                gap_final = gap_frames / FPS
                
                if gap_final > 0:
                    if has_written_file:
                        f.write(f"duration {gap_final:.3f}\n")
                    else:
                        # 开头空隙，用第一张图填补
                        f.write(f"file '{img_path}'\n")
                        f.write(f"duration {gap_final:.3f}\n")
                    
                    current_video_time += gap_final

            # 2. 计算当前图片应该持续到什么时间点
            # 默认是当前句子的结束时间
            segment_target_end = target_end
            
            # 检查下一句是否重叠
            if i < len(segments) - 1:
                next_start = segments[i+1]['start'] + GLOBAL_OFFSET
                if next_start < segment_target_end:
                    segment_target_end = next_start
            
            # 3. 计算本片段需要的时长 (目标结束时间 - 当前已生成时间)
            # 这样每次计算都是基于绝对时间轴，误差不会累积！
            needed_duration = segment_target_end - current_video_time
            
            # 量化时长
            frames = round(needed_duration * FPS)
            final_duration = frames / FPS
            
            # 容错：防止 duration < 0
            if final_duration < 0:
                 final_duration = 0.0

            # 4. 写入
            if final_duration > 0:
                f.write(f"file '{img_path}'\n")
                f.write(f"duration {final_duration:.3f}\n")
                has_written_file = True
                current_video_time += final_duration

        # 补齐最后一点时间
        total_audio_duration = get_audio_duration(audio_path)
        if total_audio_duration > current_video_time:
            remaining = total_audio_duration - current_video_time
            frames = round(remaining * FPS)
            final_remaining = frames / FPS
            if final_remaining > 0:
                f.write(f"duration {final_remaining:.3f}\n")
            
        # FFmpeg concat 惯例：最后重复一次最后一张图
        if has_written_file:
            f.write(f"file '{img_path}'\n")
            
    # 3. 合成逻辑优化：使用 -fflags +genpts 强制生成时间戳
    temp_video = finals_dir / f"{script_id}_temp_silent.mp4"
    cmd_base = [
        get_ffmpeg_cmd(), '-f', 'concat', '-safe', '0', '-i', str(concat_file),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS),
        '-y', str(temp_video)
    ]
    if run_command(cmd_base, "基础视频合成失败") is None:
        return False

    # 3. 合并音频和字幕
    srt_path_fixed = format_ffmpeg_path(str(srt_path))

    cmd_final = [
        get_ffmpeg_cmd(), '-i', str(temp_video), '-i', str(audio_path.absolute()),
        '-vf', f"subtitles='{srt_path_fixed}'",
        '-c:v', 'libx264', '-c:a', 'aac', '-shortest', '-y', str(output_video.absolute())
    ]
    
    print("🎬 正在烧录字幕并合并音频...")
    if run_command(cmd_final, "最终视频合成失败") is not None:
        print(f"✅ 视频合成成功: {output_video}")
    
    # 清理临时文件
    if concat_file.exists(): concat_file.unlink()
    if temp_video.exists(): temp_video.unlink()
    
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python compose_video.py <script_id>")
        sys.exit(1)
    
    compose_video(sys.argv[1])