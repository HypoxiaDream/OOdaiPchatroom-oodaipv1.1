#!/usr/bin/env python3
# 简单测试handle_news_command函数的脚本

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # 导入handle_news_command函数
    from app import handle_news_command
    
    print("=== 测试@新闻功能 ===")
    print("正在调用handle_news_command函数...")
    
    # 调用函数
    result = handle_news_command("测试用户")
    
    print("\n=== 测试结果 ===")
    print(f"返回结果类型: {type(result)}")
    print(f"返回结果长度: {len(result)}字符")
    
    # 打印前500个字符（如果结果较长）
    if len(result) > 500:
        print(f"\n返回结果前500字符:\n{result[:500]}...")
    else:
        print(f"\n返回结果:\n{result}")
    
    # 检查是否包含新闻卡片HTML
    if '<div class="news-card' in result:
        print("\n✅ 测试通过: 返回结果包含新闻卡片HTML")
    else:
        print("\n❌ 测试失败: 返回结果不包含新闻卡片HTML")
        
except Exception as e:
    print(f"\n❌ 测试出错: {str(e)}")
    import traceback
    traceback.print_exc()
