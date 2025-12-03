#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试@成小理功能的AI接口调用
"""

import json
import requests

# 配置参数
AI_API_KEY = "sk-iymbztrdvywwjladohjpkuubnypuytngbsykjhueeikfariq"
AI_MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"

# 测试问题
TEST_QUESTION = "你好，能告诉我今天天气怎么样吗？"

def test_ai_api():
    """测试AI API调用"""
    print("===== 测试AI API调用 =====")
    print(f"API URL: {AI_API_URL}")
    print(f"模型名称: {AI_MODEL_NAME}")
    print(f"测试问题: {TEST_QUESTION}")
    print("\n开始调用API...\n")
    
    try:
        # 构建请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        }
        
        # 准备请求体
        data = {
            "model": AI_MODEL_NAME,
            "messages": [
                {"role": "system", "content": "你是成小理，一个友好、智能的AI助手。请用简洁、准确的语言回答用户问题，提供有价值的帮助。"},
                {"role": "user", "content": TEST_QUESTION}
            ],
            "temperature": 0.7,
            "max_tokens": 500,
            "stream": True
        }
        
        # 发送流式请求
        response = requests.post(
            AI_API_URL,
            headers=headers,
            json=data,
            stream=True,
            timeout=30  # 增加超时时间以适应流式响应
        )
        
        # 检查响应状态
        response.raise_for_status()
        print("API调用成功，开始接收流式响应...")
        print("-" * 50)
        
        # 处理流式响应
        full_response = ""
        
        for chunk in response.iter_lines():
            if chunk:
                # 解码并处理数据块
                chunk_str = chunk.decode('utf-8')
                # 去除 'data: ' 前缀
                if chunk_str.startswith('data: '):
                    chunk_str = chunk_str[6:]
                    # 跳过控制消息
                    if chunk_str.strip() == '[DONE]':
                        continue
                    try:
                        # 解析JSON
                        chunk_data = json.loads(chunk_str)
                        # 提取内容
                        if 'choices' in chunk_data and chunk_data['choices']:
                            delta = chunk_data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                content_chunk = delta['content']
                                full_response += content_chunk
                                print(content_chunk, end="", flush=True)
                    except json.JSONDecodeError:
                        print(f"\n[错误] 解析JSON错误: {chunk_str}")
        
        print("\n" + "-" * 50)
        print(f"AI回复完整内容: {full_response}")
        print("\n测试成功! @成小理功能可以正常工作。")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"\n[错误] API调用失败: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"响应状态码: {e.response.status_code}")
            print(f"响应内容: {e.response.text[:200]}...")
        return False
    except Exception as e:
        print(f"\n[错误] 发生未知错误: {str(e)}")
        return False

if __name__ == "__main__":
    test_ai_api()
