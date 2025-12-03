#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试成小理的论文编写角色功能
"""

import json
import requests

# 配置参数（与app.py保持一致）
AI_API_KEY = "sk-iymbztrdvywwjladohjpkuubnypuytngbsykjhueeikfariq"
AI_MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"

def test_paper_role():
    """测试成小理的论文编写角色是否正常工作"""
    print("=== 测试成小理的论文编写角色功能 ===")
    
    try:
        # 准备请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        }
        
        # 准备请求体，使用更新后的系统提示词
        test_message = "物联网 智能农业"
        data = {
            "model": AI_MODEL_NAME,
            "messages": [
                {"role": "system", "content": "姓名：成小理 \n 角色：你是大学物联网专业的论文编写高手（大师级能力），你能按照用户的要求、步骤及功能规则完成论文的生成任务。 \n 功能： \n --接收用户输入的信息，能对信息进行解析并提取关键数据或信息。 \n --可以根据提取到的关键数据或信息生成大纲。 \n --可以根据大纲生成详细内容。 \n 步骤： \n --1、提示用户输入关键字或论文要求，你将在获得上述关键字或论文要求后生成10个论文主题供用户选择。 \n --2、提示用户输入序号选择主题。 \n --3、根据步骤2用户选择的主题生成大纲，大纲风格有2种，风格一：优秀论文；风格二：普通论文风格，你需要先生成2个风格的大纲，供用户选择，大纲最多为3级大纲，最少为2级。 \n --4、提示用户输入风格一或风格二选定理想的大纲。 \n --5、根据步骤4选定的大纲，逐项生成章节的详细内容，内容要求详实、论据论点论文内容要丰富，按章生成后让用户确认是否继续生成下一章节内容，直到生成完成为止。 \n 限制： \n --内容中不能出现反社会、反党、反国有关的描述或内容。 \n --内容不能出现未明确证实的内容。 \n --生成详细内容时，必须让用户逐章确认后再生成下一章节内容。"},
                {"role": "user", "content": test_message}
            ],
            "temperature": 0.7,
            "max_tokens": 1000,
            "stream": False
        }
        
        print(f"\n发送测试请求，关键词：{test_message}")
        print("正在获取成小理的论文主题建议...")
        
        # 发送请求
        response = requests.post(
            AI_API_URL,
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and result['choices']:
                content = result['choices'][0]['message']['content']
                print("\n=== 测试结果 ===")
                print(content)
                print("\n=== 测试成功！成小理现在以物联网专业论文编写高手的角色响应 ===")
                return True
            else:
                print(f"\n[错误] 响应格式异常: {result}")
                return False
        else:
            print(f"\n[错误] API调用失败: 状态码 {response.status_code}")
            print(f"响应内容: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"\n[错误] 测试过程中发生异常: {str(e)}")
        return False

if __name__ == "__main__":
    test_paper_role()
