# 📘 蓝莺云 (Lanyun) DeepSeek API 接入文档

蓝莺云提供的 DeepSeek 服务采用 **OpenAI 兼容协议**，支持流式输出、JSON 模式以及高并发调用。

---

## **1. 快速接入信息**

| 配置项 | 对应值 |
| :--- | :--- |
| **API 基础地址 (Base URL)** | `https://maas-api.lanyun.net/v1` |
| **认证方式** | HTTP Header: `Authorization: Bearer <YOUR_API_KEY>` |
| **支持模型 (Model Name)** | `/maas/deepseek-ai/DeepSeek-V3.2` |
| **协议标准** | OpenAI Chat Completions API |
---

## **2. Python 接入示例**

### **依赖安装**
```bash
pip install openai
```

### **核心代码实现**
```python
from openai import OpenAI
import os

# 初始化客户端
client = OpenAI(
    api_key="您的蓝莺云API_KEY", 
    base_url="https://maas-api.lanyun.net/v1"
)

# 发起调用示例
def get_ai_response(prompt):
    try:
        response = client.chat.completions.create(
            model="/maas/deepseek-ai/DeepSeek-V3.2",  # 推荐使用 v3 进行通用任务，r1 进行逻辑推理
            messages=[
                {"role": "system", "content": "你是一个专业的数据分析助手"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"调用失败: {e}")
        return None
```

---

## **3. 环境变量配置 (.env)**

在您的项目根目录创建或更新 `.env` 文件：

```env
# 蓝莺云 DeepSeek 配置
OPENAI_BASE_URL=https://maas-api.lanyun.net/v1
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx  # 填入您的蓝莺云 API Key
OPENAI_MODEL_NAME=/maas/deepseek-ai/DeepSeek-V3.2                # 或 deepseek-r1
```

---

## **4. 关键开发建议**

1.  **URL 完整性**：请确保 Base URL 包含 `/v1` 后缀，否则会报 404 错误。
2.  **流式输出**：若需实现类似 ChatGPT 的打字机效果，请设置 `stream=True` 并使用迭代器读取响应。
3.  **超时处理**：由于大模型处理可能较慢，建议在使用 `httpx` 或 `requests` 时设置较长的 `timeout`（建议 60s 以上）。
4.  **JSON 模式**：对于需要自动化处理的场景，在 Prompt 中明确要求“返回纯 JSON 格式”，并可设置 `response_format={"type": "json_object"}`。

---

## **5. 验证 API 连通性 (cURL)**

您可以在命令行运行以下脚本进行快速测试：

```bash
curl https://maas-api.lanyun.net/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <您的API_KEY>" \
  -d '{
    "model": "/maas/deepseek-ai/DeepSeek-V3.2",
    "messages": [{"role": "user", "content": "Hello, how are you?"}]
  }'
```