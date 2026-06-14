import requests
import json

# API 配置
API_KEY = "sk-ws-H.REIEHPX.ryxs.MEUCIHEnK3--d1EKvkTOXrrvd_Sk1QJKa3NVbPtSmk-t54o-AiEA1ph6-16P_1JUWL3gTuN9uSxhERz_2E_C0yb6HxUEKwE"
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL = "qwen3.5-flash"

def call_ai(messages, temperature=0.7, max_tokens=2000):
    """调用 AI 模型"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    try:
        response = requests.post(API_URL, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        print(f"AI API 调用失败：{e}")
        return None
