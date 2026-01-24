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


class JimengClient:
    """即梦 API 客户端"""

    def __init__(self, base_url: str = "http://101.33.249.64:8001", config_path: Optional[str] = None):
        """
        初始化客户端
        Args:
            base_url: API 基础 URL
            config_path: 配置文件路径
        """
        self.base_url = base_url.rstrip("/")
        self.session_id = self._load_session_id(config_path)

    def _load_session_id(self, config_path: Optional[str] = None) -> str:
        """从配置文件加载 session_id"""
        config_file: Optional[Path] = None

        if config_path is None:
            # 优先从项目根目录的 .env 加载
            cwd = Path.cwd()
            # 向上查找 .env 的可能位置
            config_files = [
                cwd / ".env",
                cwd / ".env.local",
                Path(__file__).parent.parent.parent.parent.parent / ".env",
            ]
            for f in config_files:
                if f.exists():
                    config_file = f
                    break
        else:
            config_file = Path(config_path)

        if config_file is not None and config_file.exists():
            content = config_file.read_text(encoding="utf-8")
            for line in content.splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if key in ("JIMENG_SESSION_ID", "SESSION_ID", "session_id"):
                        return value
        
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

        output_files = []
        for i, item in enumerate(result.get("data", [])):
            img_url = item.get("url")
            if img_url:
                local_path = self._download_file(img_url, output_dir, f"{filename_prefix}_{i}.png")
                output_files.append({
                    "url": img_url,
                    "local_path": local_path,
                    "revised_prompt": item.get("revised_prompt", prompt)
                })

        return output_files