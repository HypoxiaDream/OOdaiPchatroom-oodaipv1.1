#!/usr/bin/env python3
"""
测试@新闻功能的脚本
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入新闻处理函数
try:
    from app import handle_news_command
    print("✅ 成功导入handle_news_command函数")
    
    # 测试新闻功能
    print("\n🔍 测试@新闻功能...")
    result = handle_news_command("TestUser")
    
    if result:
        print("✅ 新闻功能测试成功!")
        print("\n📰 生成的新闻内容:")
        # 只显示前500个字符
        if len(result) > 500:
            print(result[:500] + "...")
            print(f"\n(完整内容长度: {len(result)} 字符)")
        else:
            print(result)
    else:
        print("❌ 新闻功能返回空结果")
        
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"❌ 测试过程中发生错误: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成!")