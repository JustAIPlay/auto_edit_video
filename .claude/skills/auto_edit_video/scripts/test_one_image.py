import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(Path(__file__).parent.parent.parent.parent.parent / ".env")

# 导入同目录下的 jimeng_client
from jimeng_client import JimengClient

def test_scenes(script_id, scene_numbers):
    """
    为指定的分镜序号重新生成图片
    scene_numbers: 分镜序号列表 (1-based)
    """
    base_dir = Path(__file__).parent.parent.parent.parent.parent
    scenes_json = base_dir / "raw_materials" / "copys" / f"{script_id}_scenes.json"
    images_dir = base_dir / "raw_materials" / "images" / script_id
    
    if not scenes_json.exists():
        print(f"❌ 找不到分镜文件: {scenes_json}")
        return

    with open(scenes_json, 'r', encoding='utf-8') as f:
        scenes = json.load(f)
    
    if not scenes:
        print("❌ 分镜文件为空")
        return

    images_dir.mkdir(parents=True, exist_ok=True)
    client = JimengClient()
    
    for sn in scene_numbers:
        # 转换 1-based 到 0-based index
        idx = sn - 1
        if idx < 0 or idx >= len(scenes):
            print(f"⚠️ 分镜序号 {sn} 超出范围，跳过")
            continue
            
        target_scene = scenes[idx]
        prompt = target_scene['prompt']
        
        print(f"🚀 正在为项目 {script_id} 重新生成第 {sn} 镜...")
        print(f"📝 提示词: {prompt[:100]}...")
        
        try:
            images = client.text_to_image(
                prompt=prompt,
                output_dir=str(images_dir),
                filename_prefix=f"scene_{sn:03d}"
            )
            if images:
                print(f"✅ 第 {sn} 镜生图成功！图片保存在: {images[0]['local_path']}")
            else:
                print(f"❌ 第 {sn} 镜生图失败，未返回图片")
        except Exception as e:
            print(f"❌ 第 {sn} 镜发生错误: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python test_one_image.py <script_id> <scene_number1> <scene_number2> ...")
        print("示例: python test_one_image.py AITSmx000087 3 4 33")
        sys.exit(1)
        
    script_id = sys.argv[1]
    # 获取命令行传入的所有分镜序号并转为 int
    try:
        scene_nums = [int(n) for n in sys.argv[2:]]
        test_scenes(script_id, scene_nums)
    except ValueError:
        print("❌ 错误: 分镜序号必须是数字")
        sys.exit(1)