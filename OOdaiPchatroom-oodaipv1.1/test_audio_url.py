import requests
import re

def test_audio_url():
    """测试音频URL的可访问性"""
    # 从示例中获取的音频URL
    audio_url = "http://music.163.com/song/media/outer/url?id=353066"
    
    print(f"正在测试音频URL: {audio_url}")
    
    try:
        # 尝试使用HEAD请求获取URL的元信息
        print("\n方法1: 使用HEAD请求获取URL信息...")
        head_response = requests.head(audio_url, allow_redirects=True, timeout=10)
        print(f"HEAD请求状态码: {head_response.status_code}")
        print(f"响应头: {head_response.headers}")
        
        # 尝试使用GET请求获取一小部分内容
        print("\n方法2: 使用GET请求获取部分内容...")
        get_response = requests.get(audio_url, stream=True, timeout=10)
        print(f"GET请求状态码: {get_response.status_code}")
        
        # 如果状态码是200，获取前100个字节来检查内容类型
        if get_response.status_code == 200:
            content_type = get_response.headers.get('content-type', '')
            print(f"内容类型: {content_type}")
            
            # 获取前100个字节
            first_bytes = get_response.raw.read(100)
            print(f"前100个字节: {first_bytes[:50]}...")
            
            # 检查是否是音频文件
            if 'audio' in content_type or 'mpeg' in content_type:
                print("✓ 确认是音频文件")
            else:
                print("✗ 不是音频文件")
        
        # 检查是否有重定向
        print(f"\n是否有重定向: {len(head_response.history) > 0}")
        if head_response.history:
            print("重定向历史:")
            for resp in head_response.history:
                print(f"  {resp.status_code} -> {resp.url}")
            print(f"  最终URL: {head_response.url}")
            
            # 测试最终URL
            final_url = head_response.url
            print(f"\n测试最终URL: {final_url}")
            final_response = requests.head(final_url, timeout=10)
            print(f"最终URL状态码: {final_response.status_code}")
            print(f"最终URL内容类型: {final_response.headers.get('content-type', '')}")
    
    except Exception as e:
        print(f"测试失败: {str(e)}")

if __name__ == "__main__":
    test_audio_url()