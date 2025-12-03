from flask import Flask, render_template, request, jsonify, redirect, url_for, session, Response
import json
from datetime import datetime
import re
import requests
import threading
import queue

app = Flask(__name__)
app.config['SECRET_KEY'] = 'oodaip-chatroom-secret-key-2024'

# 存储在线用户信息
online_users = {}
# 存储聊天历史记录
chat_history = []
MAX_HISTORY = 100

def load_config():
    """加载配置文件"""
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except Exception as e:
        print(f"加载配置文件失败: {str(e)}")
        # 返回默认配置
        return {
            "servers": [
                {"id": "1", "name": "默认服务器", "online_count": 0}
            ]
        }

@app.route('/')
def index():
    """首页"""
    if 'nickname' in session:
        return redirect(url_for('chat'))
    return render_template('index.html')

@app.route('/login')
def login():
    """登录页面"""
    return render_template('login.html')

@app.route('/get_servers')
def get_servers():
    """获取服务器列表"""
    config = load_config()
    return jsonify(config['servers'])

@app.route('/verify_login', methods=['POST'])
def verify_login():
    """验证登录信息"""
    data = request.get_json()
    nickname = data.get('nickname')
    server_id = data.get('server_id')
    
    if not nickname or not server_id:
        return jsonify({'status': 'error', 'message': '昵称和服务器不能为空'})
    
    # 保存到会话
    session['nickname'] = nickname
    session['server_id'] = server_id
    
    return jsonify({'status': 'success', 'message': '登录成功'})

@app.route('/config.json')
def get_config():
    """获取配置文件"""
    config = load_config()
    return jsonify(config)

@app.route('/chat')
def chat():
    """聊天页面"""
    if 'nickname' not in session:
        return redirect(url_for('login'))
    
    nickname = session['nickname']
    server_id = session['server_id']
    
    return render_template('chat.html', nickname=nickname, server_id=server_id)

# SSE连接管理
sse_queues = {}

def sse_connection(sid):
    """管理SSE连接"""
    queue = queue.Queue()
    sse_queues[sid] = queue
    
    try:
        while True:
            message = queue.get()
            yield f'data: {json.dumps(message)}'


    except GeneratorExit:
        # 连接关闭时清理
        if sid in sse_queues:
            del sse_queues[sid]

@app.route('/stream/<sid>')
def stream(sid):
    """SSE流"""
    return Response(sse_connection(sid), mimetype='text/event-stream')

# AI API配置
AI_API_KEY = "sk-iymbztrdvywwjladohjpkuubnypuytngbsykjhueeikfariq"  # SiliconFlow API密钥
AI_MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"  # 使用Instruct模型
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"  # 完整的SiliconFlow API URL
USE_MOCK_RESPONSE = False  # 是否使用模拟响应（用于测试）
LOCAL_MODEL_TIMEOUT = 5  # 秒

def get_mock_ai_response(user_message):
    """获取模拟AI响应"""
    responses = [
        "你好！很高兴为您服务！",
        "这是一个模拟的AI响应。",
        "我正在学习如何更好地与您交流。",
        "感谢您的消息！",
        "我是一个简单的聊天机器人。"
    ]
    return responses[hash(user_message) % len(responses)]

# 音乐命令处理
def handle_music_command(nickname, message):
    """处理音乐命令"""
    music_api_url = "https://api.qqsuu.cn/api/dm-randmusic"
    params = {
        "sort": "热歌榜",
        "format": "json"
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(music_api_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        music_data = response.json()
        
        if music_data.get('code') == 1:
            # 提取音乐信息
            name = music_data.get('name', '未知歌曲')
            url = music_data.get('url', '')
            picurl = music_data.get('picurl', '')
            artistsname = music_data.get('artistsname', '未知歌手')
            
            # 设置默认封面图
            if not picurl:
                picurl = 'https://t9.baidu.com/it/u=3617148697,1534630492&fm=193&f=GIF'
            
            # 构建音乐卡片
            if artistsname is None:
                artistsname = '未知歌手'
                
            if picurl is None:
                picurl = 'https://t9.baidu.com/it/u=3617148697,1534630492&fm=193&f=GIF'
                
            audio_html = f'<audio controls preload="metadata" style="width: 100%; margin-top: 8px; background: #f0f0f0; border-radius: 4px; padding: 4px;"><source src="{url}" type="audio/mpeg"></audio>'
            
            music_card = f'<div style="background: white; border-radius: 8px; padding: 12px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">'
            music_card += f'<div style="display: flex; gap: 12px;">'
            music_card += f'<img src="{picurl}" alt="封面" style="width: 64px; height: 64px; border-radius: 4px; object-fit: cover;">'
            music_card += f'<div style="flex: 1;">'
            music_card += f'<div style="font-weight: bold; margin-bottom: 4px;">{name}</div>'
            music_card += f'<div style="color: #666; font-size: 14px; margin-bottom: 8px;">{artistsname}</div>'
            music_card += f'{audio_html}'
            music_card += f'</div>'
            music_card += f'</div>'
            music_card += f'</div>'
            
            return music_card
        else:
            return f'{nickname} 调用了点歌功能，但获取音乐信息失败了...'
            
    except Exception as e:
        return f'{nickname} 调用了点歌功能，但遇到了错误: {str(e)}'

# 天气命令处理
def handle_weather_command(nickname, message):
    """处理天气命令"""
    return f'{nickname} 正在查询天气...'

# 命令响应生成
def generate_command_response(nickname, message):
    """生成命令响应"""
    if '@点歌' in message:
        return handle_music_command(nickname, message)
    elif '@天气' in message:
        return handle_weather_command(nickname, message)
    elif '@新闻' in message:
        return f'{nickname} 正在调用 @新闻 的功能...（接口开发中）'
    elif '@小视频' in message:
        return f'{nickname} 正在调用 @小视频 的功能...（接口开发中）'
    else:
        # 默认响应
        return f'{nickname} 发送了一条特殊消息，但功能正在开发中'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)