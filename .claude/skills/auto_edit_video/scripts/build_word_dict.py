#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建修正后的词语时间线字典
使用按位置对齐算法：保持 Whisper 的分词和时间轴，只修正文本内容
"""
import json
import os
import sys
import io
from pathlib import Path
from utils import get_script_paths

# 修复 Windows 控制台编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def clean_text(text):
    """移除标点符号和空格，用于文本对齐"""
    import string
    punctuation = '，。！？；：、,."\'!?;:""\'\'（）()【】[]《》<>·—…～｜/\\-_=+*&^%$#@`~ \n'
    punctuation += string.punctuation
    return ''.join(c for c in text if c not in punctuation)

def align_by_position(whisper_words, refined_text):
    """
    按顺序位置对齐算法（不进行文本匹配）
    
    策略：
    1. 保持 Whisper 的词语分割和时间轴
    2. 按顺序从 refined_text 中提取对应长度的文本
    3. 不做文本匹配，直接按位置替换
    
    优势：
    - 避免因性别代词（"她"→"他"）等完全不同字符导致的匹配失败
    - 假设 refined.txt 的字符顺序与 whisper.json 的词语顺序完全对应
    
    Args:
        whisper_words: Whisper 分词列表（带标点）
        refined_text: 优化后的文本（去除换行）
    
    Returns:
        对齐后的词语列表
    """
    refined_clean = clean_text(refined_text)
    
    print(f"📊 对齐统计:")
    print(f"  - Whisper 词数: {len(whisper_words)}")
    print(f"  - Refined 字符数: {len(refined_clean)}")
    
    aligned_words = []
    refined_pos = 0
    corrections = []
    
    for whisper_word in whisper_words:
        whisper_clean = clean_text(whisper_word)
        
        # 如果是纯标点，直接保留
        if not whisper_clean:
            aligned_words.append(whisper_word)
            continue
        
        # 按顺序从 refined_text 提取对应长度的文本
        word_len = len(whisper_clean)
        
        if refined_pos + word_len <= len(refined_clean):
            refined_segment = refined_clean[refined_pos:refined_pos + word_len]
            aligned_words.append(refined_segment)
            
            # 记录修正
            if whisper_clean != refined_segment:
                corrections.append(f"{whisper_clean}→{refined_segment}")
            
            refined_pos += word_len
        else:
            # refined 文本已用完，保留 whisper 原文
            aligned_words.append(whisper_word)
    
    if corrections:
        print(f"\n✏️ 文本替换（前20个）:")
        for i, corr in enumerate(corrections[:20]):
            print(f"  {i+1}. {corr}")
        if len(corrections) > 20:
            print(f"  ... 还有 {len(corrections)-20} 个替换")
    
    print(f"📝 总替换数: {len(corrections)}")
    
    return aligned_words

def build_word_dict(script_id):
    """
    构建修正后的词语时间线字典
    
    输入:
        - refined.txt: DeepSeek 优化后的文本
        - whisper.json: Whisper 词语级别时间轴
    
    输出:
        - refined_word_dict.json: 修正后的词语时间线字典
    """
    paths = get_script_paths(script_id)
    
    refined_txt_path = paths["copy_refined"]
    whisper_json_path = paths["caption_whisper_json"]
    output_path = paths["caption_refined_json"]
    
    # 检查输入文件
    if not refined_txt_path.exists():
        print(f"❌ 找不到 refined.txt: {refined_txt_path}")
        return False
    
    if not whisper_json_path.exists():
        print(f"❌ 找不到 whisper.json: {whisper_json_path}")
        return False
    
    print(f"🔨 正在构建词语时间线字典（按位置对齐算法）...")
    print(f"📄 读取优化文本: {refined_txt_path}")
    
    # 1. 读取 refined.txt
    with open(refined_txt_path, 'r', encoding='utf-8') as f:
        refined_text = f.read()
    
    # 2. 读取 whisper.json
    with open(whisper_json_path, 'r', encoding='utf-8') as f:
        whisper_data = json.load(f)
        whisper_segments = whisper_data['segments']
    
    print(f"📊 原始词语数: {len(whisper_segments)}")
    
    # 3. 提取 Whisper 的词语列表
    whisper_words = [seg['text'] for seg in whisper_segments]
    
    # 4. 按顺序位置对齐（不进行文本匹配）
    refined_text_clean = refined_text.replace('\n', '')
    aligned_words = align_by_position(whisper_words, refined_text_clean)
    
    # 5. 构建新的 segments（保持时间轴，更新文本）
    refined_segments = []
    for i, seg in enumerate(whisper_segments):
        if i < len(aligned_words):
            refined_segments.append({
                "id": seg['id'],
                "start": seg['start'],
                "end": seg['end'],
                "text": aligned_words[i]
            })
        else:
            # 如果对齐失败，保留原文
            refined_segments.append(seg)
    
    # 6. 生成修正后的词语时间线字典
    refined_word_dict = {
        "script_id": script_id,
        "full_text": refined_text,
        "segments": refined_segments,
        "segment_mode": "word_level_refined",
        "total_words": len(refined_segments),
        "note": "修正后的词语时间线字典（按位置对齐：保持分词+时间轴，按顺序替换文本）"
    }
    
    # 7. 保存
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(refined_word_dict, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 词语时间线字典构建完成！")
    print(f"📁 输出文件: {output_path}")
    print(f"📊 修正词语数: {len(refined_segments)}")
    print(f"\n预览前10个词:")
    for seg in refined_segments[:10]:
        print(f"  [{seg['start']:.3f}-{seg['end']:.3f}] \"{seg['text']}\"")
    
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python build_word_dict.py <script_id>")
        print("说明: 将 refined.txt 映射到 whisper.json 的词语时间轴")
        sys.exit(1)
    
    build_word_dict(sys.argv[1])
