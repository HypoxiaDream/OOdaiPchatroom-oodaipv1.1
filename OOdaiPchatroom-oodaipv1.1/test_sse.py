import requests
import time

def test_sse_connection():
    """测试SSE连接是否正常工作"""
    # 模拟一个socket ID
    test_sid = "test_sse_connection"
    
    # 创建SSE连接URL
    url = f"http://127.0.0.1:5000/stream/{test_sid}"
    
    print(f"正在测试SSE连接: {url}")
    
    try:
        # 发送GET请求，使用stream=True参数保持连接
        response = requests.get(url, stream=True, timeout=10)
        
        if response.status_code != 200:
            print(f"SSE连接失败，状态码: {response.status_code}")
            return False
        
        print("SSE连接成功，正在接收消息...")
        
        # 接收消息的计数器
        message_count = 0
        # 最大接收时间（秒）
        max_time = 10
        # 开始时间
        start_time = time.time()
        
        # 接收并处理消息
        for line in response.iter_lines():
            if line:
                # 解码字节为字符串
                line_str = line.decode('utf-8')
                print(f"收到消息: {line_str}")
                
                # 增加消息计数器
                message_count += 1
            
            # 检查是否超时
            if time.time() - start_time > max_time:
                print("测试超时，停止接收消息")
                break
        
        print(f"\n测试完成，共收到 {message_count} 条消息")
        
        # 如果收到至少一条消息（通常是心跳消息），则测试成功
        if message_count > 0:
            print("SSE连接测试成功！")
            return True
        else:
            print("SSE连接测试失败，没有收到任何消息")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"SSE连接异常: {str(e)}")
        return False

if __name__ == "__main__":
    test_sse_connection()