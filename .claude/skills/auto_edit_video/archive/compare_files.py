import json

# 读取 refined.json
with open(r'd:\channel\video_projects\2nd_video\raw_materials\captions\AITSmx000087_refined.json', 'r', encoding='utf-8') as f:
    refined_data = json.load(f)

# 读取 final.srt
with open(r'd:\channel\video_projects\2nd_video\raw_materials\captions\AITSmx000087_final.srt', 'r', encoding='utf-8') as f:
    srt_content = f.read()

# 统计
segments = refined_data['segments']
srt_blocks = [b for b in srt_content.split('\n\n') if b.strip()]

print("=" * 80)
print("文件对比分析")
print("=" * 80)
print(f"\n【refined.json】")
print(f"  - segments 总数: {len(segments)}")
print(f"  - 总时长: {segments[-1]['end']:.2f} 秒")
print(f"\n【final.srt】")
print(f"  - 字幕条数: {len(srt_blocks)}")
print(f"\n【对比】")
print(f"  - 压缩比: {len(segments)} → {len(srt_blocks)} (压缩了 {len(segments) - len(srt_blocks)} 条)")
print(f"  - 压缩率: {(1 - len(srt_blocks)/len(segments)) * 100:.1f}%")

print("\n" + "=" * 80)
print("具体示例对比")
print("=" * 80)

# 示例1：第1句话
print("\n【示例1】第1句话的对比")
print("\n  refined.json 的 segments:")
for i in range(4):
    s = segments[i]
    print(f"    segment {s['id']}: [{s['start']:.3f}-{s['end']:.3f}] \"{s['text']}\"")

print("\n  final.srt 的字幕:")
print("    字幕1: [00:00:00,000-00:00:02,229] \"1979年4月的一个清晨,\"")
print("    字幕2: [00:00:04,113-00:00:08,913] \"美国妇科专家乔丹·菲利普斯把机票塞进公文包。\"")

print("\n  分析:")
print("    ✅ refined.json: 把 \"美国妇科专家乔丹·菲利普斯把机票塞进公文包。\" 拆成了3个片段")
print("    ✅ final.srt: 合并成1条完整的字幕")

print("\n" + "=" * 80)
print("用途说明")
print("=" * 80)
print("""
【refined.json】- 输入文件
  用途1: 计算图片动效时长（音画同步）
    - compose_video.py 读取 refined.json 的 segments
    - 根据每个 scene 关联的 segment 时间戳累加计算图片显示时长
    - 确保图片显示时间 = 对应字幕的音频时间
  
  特点:
    - segments 非常细碎（Whisper 原始断句）
    - 时间轴精确到毫秒
    - 适合用于时间计算

【final.srt】- 输出文件
  用途2: 烧录字幕（视觉呈现）
    - FFmpeg 使用 final.srt 烧录字幕到视频
    - 观众看到的是完整、易读的句子
    - 确保字幕阅读体验良好
  
  特点:
    - 断句完整（DeepSeek 优化后）
    - 语义连贯
    - 适合用于显示

【总结】
  ✅ refined.json → 音画同步（时间计算，图片显示多久）
  ✅ final.srt → 字幕显示（视觉呈现，观众看到什么）
  ✅ 两者共同作用，实现完整的音画同步 + 字幕显示
""")
