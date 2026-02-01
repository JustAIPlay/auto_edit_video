#!/usr/bin/env python3
"""
即梦 API 客户端
支持文生图、图生图、视频生成
"""

import os
import json
import re
import requests
from pathlib import Path
from typing import Optional, List, Dict, Any

# 使用统一的环境变量管理
try:
    from utils import get_env
    _USE_UTILS = True
except ImportError:
    _USE_UTILS = False


class JimengClient:
    """即梦 API 客户端"""

    def __init__(self, base_url: str = "http://101.33.249.64:8001", config_path: Optional[str] = None):
        """
        初始化客户端
        Args:
            base_url: API 基础 URL
            config_path: 配置文件路径（已废弃，保留用于兼容性）
        """
        self.base_url = base_url.rstrip("/")
        self.session_id = self._load_session_id()

    def _load_session_id(self) -> str:
        """从环境变量加载 session_id（使用统一的配置管理）"""
        if _USE_UTILS:
            # 使用统一的环境变量管理
            return get_env("JIMENG_SESSION_ID", "")
        else:
            # 降级方案：直接读取环境变量
            return os.environ.get("JIMENG_SESSION_ID", "")

    def _download_file(self, url: str, output_dir: str, filename: Optional[str] = None) -> str:
        """下载文件到本地，包含重试机制"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if filename is None:
            filename = url.split("/")[-1].split("?")[0]
            if not filename or len(filename) > 100:
                import time
                filename = f"jimeng_{int(time.time())}{Path(url).suffix}"

        filepath = output_path / filename
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, stream=True, timeout=60)
                response.raise_for_status()

                with open(filepath, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                return str(filepath)
            except (requests.exceptions.RequestException, Exception) as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ 下载失败 (第 {attempt+1} 次): {e}，正在重试...")
                    import time
                    time.sleep(2)  # 等待 2 秒后重试
                else:
                    print(f"❌ 下载最终失败: {url}")
                    raise e
        
        return str(filepath)

    def text_to_image(
        self,
        prompt: str,
        model: Optional[str] = None,
        ratio: Optional[str] = None,
        resolution: Optional[str] = None,
        sample_strength: float = 0.5,
        output_dir: Optional[str] = None,
        filename_prefix: str = "text2img"
    ) -> List[Dict[str, Any]]:
        """文生图"""
        # 优先级：参数传入 > 环境变量 > 默认值 (4:3, 2k)
        if _USE_UTILS:
            model = model or get_env("JIMENG_MODEL", "jimeng-4.0")
            ratio = ratio or get_env("JIMENG_RATIO", "4:3")
            resolution = resolution or get_env("JIMENG_RESOLUTION", "2k")
        else:
            model = model or os.environ.get("JIMENG_MODEL", "jimeng-4.0")
            ratio = ratio or os.environ.get("JIMENG_RATIO", "4:3")
            resolution = resolution or os.environ.get("JIMENG_RESOLUTION", "2k")
        # 如果未传入 output_dir，则默认使用当前目录下的 output/images
        output_dir = output_dir or "./output/images"

        url = f"{self.base_url}/v1/images/generations"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.session_id}"
        }

        data = {
            "model": model,
            "prompt": prompt,
            "ratio": ratio,
            "resolution": resolution,
            "sample_strength": sample_strength,
        }

        max_retries = 2
        result = {}
        for attempt in range(max_retries):
            try:
                # 增加到 300 秒超时，给 2K 生成留足时间
                response = requests.post(url, headers=headers, json=data, timeout=300)
                response.raise_for_status()
                result = response.json()
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ 生成请求失败 (第 {attempt+1} 次): {e}，正在重试...")
                    import time
                    time.sleep(5)
                else:
                    raise e

        # 只取第一张图片
        output_files = []
        data = result.get("data", [])
        
        if data and len(data) > 0:
            # 只处理第一张图片
            item = data[0]
            img_url = item.get("url")
            if img_url:
                # 使用新的命名规则：filename_prefix.png（不加 _0 后缀）
                local_path = self._download_file(img_url, output_dir, f"{filename_prefix}.png")
                output_files.append({
                    "url": img_url,
                    "local_path": local_path,
                    "revised_prompt": item.get("revised_prompt", prompt)
                })

        return output_files