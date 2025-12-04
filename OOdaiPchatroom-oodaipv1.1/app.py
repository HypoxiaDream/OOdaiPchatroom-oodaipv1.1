from flask import Flask, render_template, request, jsonify, redirect, url_for, session, Response
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
from datetime import datetime
import re
import requests
import threading
import queue
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'oodaip-chatroom-secret-key-2024'
# 让SocketIO自动检测可用的异步模式
socketio = SocketIO(app, cors_allowed_origins="*", logger=True, engineio_logger=True, async_mode='threading')

# 存储在线用户信息
online_users = {}
# 存储聊天历史记录
chat_history = []
MAX_HISTORY = 100

# 数据库初始化
DATABASE = 'chatroom.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                nickname TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

def hash_password(password):
    """对密码进行MD5哈希处理"""
    return hashlib.md5(password.encode('utf-8')).hexdigest()

# 加载配置文件
def load_config():
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        # 如果配置文件不存在，返回默认配置
        return {
            "servers": [
                {"name": "本地服务器", "url": "ws://localhost:8000"},
                {"name": "公网服务器", "url": "ws://wo91dqwaqh37.ngrok.xiaomiqiu123.top"}
            ]
        }

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login')
def login():
    return render_template('login.html', config=load_config())

@app.route('/get_servers')
def get_servers():
    # 返回服务器列表
    return jsonify(load_config()['servers'])



@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    nickname = data.get('nickname')
    
    # 验证输入
    if not username or not password or not nickname:
        return jsonify({'success': False, 'message': '用户名、密码和昵称不能为空'})
    
    if len(username) < 3 or len(username) > 20:
        return jsonify({'success': False, 'message': '用户名长度必须在3-20个字符之间'})
    
    if len(password) < 6 or len(password) > 20:
        return jsonify({'success': False, 'message': '密码长度必须在6-20个字符之间'})
    
    if len(nickname) < 2 or len(nickname) > 20:
        return jsonify({'success': False, 'message': '昵称长度必须在2-20个字符之间'})
    
    # 验证格式
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return jsonify({'success': False, 'message': '用户名只能包含英文、数字和下划线'})
    
    if not re.match(r'^[\u4e00-\u9fa5a-zA-Z0-9_]+$', nickname):
        return jsonify({'success': False, 'message': '昵称只能包含中文、英文、数字和下划线'})
    
    # 连接数据库
    db = get_db()
    try:
        # 检查用户名是否已存在
        existing_user = db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        if existing_user:
            return jsonify({'success': False, 'message': '用户名已存在'})
        
        # 检查昵称是否已存在
        existing_nickname = db.execute('SELECT id FROM users WHERE nickname = ?', (nickname,)).fetchone()
        if existing_nickname:
            return jsonify({'success': False, 'message': '昵称已存在'})
        
        # 插入新用户
        hashed_password = hash_password(password)
        db.execute(
            'INSERT INTO users (username, password, nickname) VALUES (?, ?, ?)',
            (username, hashed_password, nickname)
        )
        db.commit()
        
        return jsonify({'success': True, 'message': '注册成功，请登录'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '用户名或昵称已存在'})
    finally:
        db.close()

@app.route('/verify_login', methods=['POST'])
def verify_login():
    data = request.get_json()
    username_or_nickname = data.get('nickname')  # 允许使用用户名或昵称登录
    password = data.get('password')
    server = data.get('server')
    
    if not username_or_nickname or not password or not server:
        return jsonify({'success': False, 'message': '用户名/昵称、密码和服务器不能为空'})
    
    # 连接数据库
    db = get_db()
    try:
        # 查询用户（同时检查用户名和昵称）
        user = db.execute(
            'SELECT * FROM users WHERE username = ? OR nickname = ?',
            (username_or_nickname, username_or_nickname)
        ).fetchone()
        
        if not user:
            return jsonify({'success': False, 'message': '用户不存在'})
        
        # 验证密码
        hashed_password = hash_password(password)
        if user['password'] != hashed_password:
            return jsonify({'success': False, 'message': '密码错误'})
        
        # 检查昵称是否已被使用
        if user['nickname'] in online_users.values():
            return jsonify({'success': False, 'message': '该昵称已被使用'})
        
        # 登录成功，返回昵称和服务器
        return jsonify({'success': True, 'nickname': user['nickname'], 'server': server})
    finally:
        db.close()

@app.route('/config.json')
def get_config():
    """提供服务器配置文件"""
    import json
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    return jsonify(config)

@app.route('/chat')
def chat():
    nickname = request.args.get('nickname')
    if not nickname:
        return redirect(url_for('login'))
    return render_template('chat.html', nickname=nickname)

@socketio.on('connect')
def handle_connect():
    print(f'客户端已连接: {request.sid}')

@socketio.on('join_room')
def handle_join(data):
    nickname = data['nickname']
    # 强制使用'general'房间，确保所有用户加入同一个聊天室
    room = 'general'
    join_room(room)
    online_users[request.sid] = nickname
    
    # 发送欢迎消息
    welcome_msg = {
        'type': 'system',
        'content': f'{nickname} 加入了聊天室',
        'time': datetime.now().strftime('%H:%M')
    }
    emit('message', welcome_msg, room=room)
    
    # 发送在线用户列表
    users_list = list(online_users.values())
    emit('update_users', {'users': users_list}, room=room)
    
    # 发送历史消息给新用户
    emit('history', {'messages': chat_history})

@socketio.on('send_message')
def handle_message(data):
    nickname = data['nickname']
    message = data['message']
    room = data['room']
    sid = request.sid  # 获取当前会话ID
    
    # 检查是否包含@指令
    reply_content = ''
    if '@成小理' in message:
        # 对于@成小理指令，启动异步处理
        reply_content = generate_command_response(nickname, message)
        # 启动线程异步处理AI响应
        threading.Thread(target=process_ai_response_async, args=(nickname, message, room, sid)).start()
    elif '@音乐一下' in message:
        # 提取用户指定的歌曲名（如果有）
        song_name = None
        match = re.search(r'@音乐一下\[(.*?)\]', message)
        if match:
            song_name = match.group(1)
        reply_content = handle_music_command(nickname, song_name)
    elif '@电影' in message or '@电源' in message:
        # 处理@电影命令（支持@电影和@电源两种写法）
        reply_content = handle_movie_command(message)
    elif '@天气' in message:
        # 处理@天气命令
        reply_content = handle_weather_command(message)
    elif '@新闻' in message:
        reply_content = handle_news_command(nickname)
    elif '@小视频' in message:
        reply_content = f'{nickname} 正在调用 @小视频 的功能...（接口开发中）'
    
    # 创建消息对象
    msg = {
        'type': 'user',
        'nickname': nickname,
        'content': message,
        'time': datetime.now().strftime('%H:%M')
    }
    
    # 添加到历史记录
    chat_history.append(msg)
    if len(chat_history) > MAX_HISTORY:
        chat_history.pop(0)
    
    # 广播消息
    emit('message', msg, room=room)
    
    # 如果有@指令回复，发送回复消息
    if reply_content:
        reply_msg = {
            'type': 'system',
            'content': reply_content,
            'time': datetime.now().strftime('%H:%M')
        }
        chat_history.append(reply_msg)
        if len(chat_history) > MAX_HISTORY:
            chat_history.pop(0)
        emit('message', reply_msg, room=room)

@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in online_users:
        nickname = online_users.pop(request.sid)
        # 发送离开消息 - 发送到'general'房间，与客户端保持一致
        leave_msg = {
            'type': 'system',
            'content': f'{nickname} 离开了聊天室',
            'time': datetime.now().strftime('%H:%M')
        }
        emit('message', leave_msg, room='general')
        
        # 更新在线用户列表 - 发送到'general'房间
        users_list = list(online_users.values())
        emit('update_users', {'users': users_list}, room='general')

@socketio.on('get_history')
def handle_get_history():
    # 返回历史记录提示
    emit('history_response', {'message': '历史记录功能正在建设中，敬请期待！'})

@socketio.on('special_command')
def handle_special_command(data):
    nickname = data.get('nickname')
    message = data.get('message')
    room = data.get('room', 'general')
    sid = request.sid
    
    # 处理特殊命令
    if '@电影' in message or '@电源' in message:
        response = handle_movie_command(message)
    elif '@天气' in message:
        response = handle_weather_command(message)
    elif '@音乐一下' in message:
        # 提取用户指定的歌曲名（如果有）
        song_name = None
        match = re.search(r'@音乐一下\[(.*?)\]', message)
        if match:
            song_name = match.group(1)
        response = handle_music_command(nickname, song_name)
    elif '@新闻' in message:
        response = handle_news_command(nickname)
    else:
        response = generate_command_response(nickname, message)
    
    # 构造系统消息响应
    response_data = {
        'type': 'system',
        'content': response,
        'time': get_current_time()
    }
    
    # 发送响应消息
    emit('message', response_data, room=room)
    
    # 如果是@成小理命令，异步处理AI响应
    if '@成小理' in message:
        # 创建线程异步处理AI响应
        threading.Thread(
            target=process_ai_response_async,
            args=(nickname, message, room, sid),
            daemon=True
        ).start()

def sse_connection(sid):
    """处理SSE连接，发送实时消息"""
    # 为当前会话创建一个消息队列
    sse_queues[sid] = queue.Queue()
    
    try:
        # 发送一个初始心跳消息
        yield 'data: {"type": "heartbeat", "content": "连接已建立"}\n\n'
        
        # 持续监听消息队列
        while True:
            try:
                # 尝试获取消息，超时时间为30秒
                message = sse_queues[sid].get(timeout=30)
                
                # 将消息转换为JSON字符串
                if isinstance(message, dict):
                    message_str = json.dumps(message)
                else:
                    message_str = str(message)
                
                # 发送消息（SSE格式）
                yield f'data: {message_str}\n\n'
                
            except queue.Empty:
                # 发送心跳消息保持连接活跃
                yield 'data: {"type": "heartbeat"}\n\n'
    except GeneratorExit:
        # 客户端断开连接
        print(f"[DEBUG] SSE连接已关闭: {sid}")
    finally:
        # 清理资源
        if sid in sse_queues:
            del sse_queues[sid]

@app.route('/stream/<sid>')
def stream(sid):
    """提供SSE流连接"""
    return Response(
        sse_connection(sid),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive'
        }
    )

# 获取当前时间
def get_current_time():
    return datetime.now().strftime('%H:%M')

# 存储SSE消息队列
sse_queues = {}

# AI模型配置
# 连接到本地AI模型
AI_API_KEY = "sk-iymbztrdvywwjladohjpkuubnypuytngbsykjhueeikfariq"  # SiliconFlow API密钥
AI_MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"  # 使用Instruct模型
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"  # 完整的SiliconFlow API URL

# 切换到实际API调用模式
USE_MOCK_RESPONSE = False  # 是否使用模拟响应（用于测试）

# 本地模型配置回退选项
LOCAL_MODEL_TIMEOUT = 5  # 秒

# 获取模拟AI响应
def get_mock_ai_response(user_message):
    """提供模拟的AI响应，避免API调用失败"""
    mock_responses = {
        # 问候相关
        '你好': '你好！我是成小理，很高兴能帮助你。请问有什么可以帮你的吗？',
        '嗨': '嗨！很高兴见到你！我是成小理，有什么问题都可以问我哦。',
        '早上好': '早上好！祝你今天有个美好的开始！',
        '晚上好': '晚上好！希望你今天过得愉快！',
        '再见': '再见！有需要随时来找我，我一直在这里为你服务。',
        
        # 身份相关
        '你是谁': '我是成小理，一个智能助手。我可以回答问题、提供建议，或者只是陪你聊天。',
        '你叫什么名字': '我的名字是成小理，很高兴认识你！',
        '你是男是女': '我是一个AI助手，没有性别概念，但你可以用你喜欢的方式称呼我。',
        
        # 能力相关
        '你会做什么': '我可以回答问题、提供建议、陪你聊天，还可以帮助你查找信息。有什么需要我帮忙的吗？',
        '你能帮我什么': '我可以在学习、生活、工作等方面为你提供帮助。具体需要什么，你可以告诉我。',
        '帮助': '我是成小理，一个智能助手。你可以问我各种问题，我会尽力为你提供帮助。',
        
        # 生活相关
        '今天天气怎么样': '很抱歉，我无法直接获取实时天气信息。不过你可以使用天气应用或网站查询最新天气。',
        '推荐一部电影': '最近有很多不错的电影，你喜欢什么类型的呢？科幻、喜剧、爱情还是其他？',
        '推荐一首歌': '音乐能治愈心灵！你喜欢什么风格的音乐呢？流行、摇滚、古典还是其他？',
        
        # 娱乐相关
        '讲个笑话': '为什么程序员总是分不清万圣节和圣诞节？因为 Oct 31 = Dec 25！',
        '讲个故事': '从前有一位程序员，他写的代码没有bug，注释清晰，文档完善...这个故事告诉我们，有些事情只能存在于童话中。',
        '猜谜语': '什么东西早晨四条腿，中午两条腿，晚上三条腿？答案是：人！',
        
        # 朋友相关
        '你的朋友是谁': '在这个聊天室里，所有使用我的用户都是我的朋友！我很喜欢和大家交流互动。',
        '你有朋友吗': '当然有！在这里和我聊天的每个人都是我的朋友，我很珍惜每一次交流的机会。',
        
        # 学习相关
        '如何学习编程': '学习编程的方法有很多，可以从一门简单的语言开始，多实践多做项目，遇到问题多查资料或向他人请教。',
        '推荐学习资源': '有很多优质的学习平台，比如Coursera、edX、慕课网等，选择适合自己的课程很重要。',
        
        # 科技相关
        '什么是人工智能': '人工智能是模拟人类智能的技术，让计算机能够执行通常需要人类智能才能完成的任务，如视觉识别、语音识别、自然语言处理等。',
        '人工智能有什么用': '人工智能在很多领域都有应用，比如语音助手、自动驾驶、医疗诊断、推荐系统等，正在改变我们的生活方式。'
    }
    
    # 转为小写进行匹配
    user_message_lower = user_message.lower()
    
    # 查找关键词匹配
    for key, response in mock_responses.items():
        if key in user_message_lower:
            return response
    
    # 检查是否包含特定问题类型的关键词
    if any(word in user_message_lower for word in ['如何', '怎么', '怎样', '如何做', '怎么做']):
        return f"关于'{user_message}'的问题，我建议你可以尝试以下方法：1. 查阅相关资料；2. 向有经验的人请教；3. 自己动手实践。希望这些建议对你有帮助！"
    elif any(word in user_message_lower for word in ['为什么', '原因', '理由']):
        return f"关于'{user_message}'的问题，这可能涉及多个因素。具体原因可能需要根据实际情况来分析。在实际部署环境中，我会连接到更强大的AI模型来提供更深入的解答。"
    elif any(word in user_message_lower for word in ['推荐', '推荐个', '推荐一下']):
        return f"关于'{user_message}'，我很乐意给你一些建议！不过具体的推荐可能需要根据你的个人喜好来定。你有什么特别的偏好吗？"
    
    # 通用回复 - 更加友好和个性化
    return f"感谢你的提问！你问的是关于'{user_message}'的问题，这是个很有意思的话题。虽然我现在只能提供一些基础信息，但我会一直在学习进步，希望将来能为你提供更专业、更全面的回答！"

# 调用AI模型获取回复
def get_ai_response(user_message, sid=None, room=None):
    """使用OpenAI格式调用SiliconFlow AI模型，获取回复"""
    # 声明全局变量
    global USE_MOCK_RESPONSE
    
    # 如果启用模拟响应，直接返回模拟内容
    if USE_MOCK_RESPONSE:
        print(f"[DEBUG] 使用模拟响应模式，用户问题: {user_message}")
        return get_mock_ai_response(user_message)
    
    try:
        # 构建请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        }
        
        # 准备请求体，使用OpenAI格式
        data = {
            "model": AI_MODEL_NAME,
            "messages": [
                {"role": "system", "content": "姓名：成小理 \n 角色：你是大学物联网专业的论文编写高手（大师级能力），你能按照用户的要求、步骤及功能规则完成论文的生成任务。 \n 功能： \n --接收用户输入的信息，能对信息进行解析并提取关键数据或信息。 \n --可以根据提取到的关键数据或信息生成大纲。 \n --可以根据大纲生成详细内容。 \n 步骤： \n --1、提示用户输入关键字或论文要求，你将在获得上述关键字或论文要求后生成10个论文主题供用户选择。 \n --2、提示用户输入序号选择主题。 \n --3、根据步骤2用户选择的主题生成大纲，大纲风格有2种，风格一：优秀论文；风格二：普通论文风格，你需要先生成2个风格的大纲，供用户选择，大纲最多为3级大纲，最少为2级。 \n --4、提示用户输入风格一或风格二选定理想的大纲。 \n --5、根据步骤4选定的大纲，逐项生成章节的详细内容，内容要求详实、论据论点论文内容要丰富，按章生成后让用户确认是否继续生成下一章节内容，直到生成完成为止。 \n 限制： \n --内容中不能出现反社会、反党、反国有关的描述或内容。 \n --内容不能出现未明确证实的内容。 \n --生成详细内容时，必须让用户逐章确认后再生成下一章节内容。"},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7,
            "max_tokens": 1000,
            "stream": False  # 关闭流式响应，避免多次发送
        }
        
        # 发送请求
        print(f"[DEBUG] 调用AI模型: {AI_MODEL_NAME}")
        print(f"[DEBUG] API URL: {AI_API_URL}")
        print(f"[DEBUG] 用户问题: {user_message}")
        
        # 发送非流式请求
        response = requests.post(
            AI_API_URL,
            headers=headers,
            json=data,
            timeout=LOCAL_MODEL_TIMEOUT
        )
        
        # 检查响应状态
        response.raise_for_status()
        
        # 处理响应
        result = response.json()
        if 'choices' in result and result['choices']:
            full_response = result['choices'][0]['message']['content']
            print(f"[DEBUG] AI回复完整内容: {full_response}")
            return full_response.strip()
        else:
            print("[ERROR] 未收到AI回复内容")
            return "抱歉，我现在无法回答您的问题。请稍后再试。"
        
        # 尝试获取响应内容（即使状态码不是200）
        if response.status_code != 200:
            try:
                error_content = response.text
                print(f"[DEBUG] 错误响应内容: {error_content}")
                # 发生401错误时，切换到模拟模式
                if response.status_code == 401:
                    print("[DEBUG] 检测到授权错误，自动切换到模拟响应模式")
                    USE_MOCK_RESPONSE = True
                    return get_mock_ai_response(user_message)
                return f"AI模型请求失败，状态码: {response.status_code}, 错误信息: {error_content[:200]}"
            except Exception as e:
                print(f"[DEBUG] 获取错误内容失败: {str(e)}")
                return f"AI模型请求失败，状态码: {response.status_code}"
    except requests.exceptions.RequestException as e:
        # 处理请求异常（连接失败、超时等）
        error_msg = str(e)
        print(f"[DEBUG] AI模型请求异常: {error_msg}")
        
        # 超时或连接问题，切换到模拟模式
        USE_MOCK_RESPONSE = True
        print("[DEBUG] 检测到网络异常，自动切换到模拟响应模式")
        return get_mock_ai_response(user_message)
    except Exception as e:
        # 处理其他异常
        print(f"[DEBUG] 调用AI模型时发生未知错误: {str(e)}")
        return "抱歉，处理您的请求时发生错误。请稍后再试。"

# 异步处理AI响应并通过SSE和WebSocket发送
def process_ai_response_async(nickname, message, room, sid):
    """异步处理AI响应并通过SSE和WebSocket发送"""
    # 提取用户问题（移除@成小理标记）
    user_question = message.replace('@成小理', '').strip()
    
    if not user_question:
        user_question = "你好，请告诉我你能做什么？"
    
    try:
        print(f"[DEBUG] 开始处理AI请求: {user_question}")
        
        # 获取AI回复，不再传入sid和room
        ai_reply = get_ai_response(user_question)
        
        # 构造响应消息（单次完整回复）
        response_message = {
            'type': 'system',
            'content': f"成小理: {ai_reply}",
            'time': get_current_time(),
            'nickname': '成小理',
            'is_ai': True
        }
        
        # 通过WebSocket发送完整响应
        socketio.emit('message', response_message, room=room)
        print(f"[DEBUG] 已通过WebSocket发送AI回复")
        
        # 同时通过SSE发送响应（如果连接存在）
        if sid in sse_queues:
            try:
                sse_queues[sid].put(response_message)
                print(f"[DEBUG] 已通过SSE发送AI回复到会话 {sid}")
            except Exception as e:
                print(f"[DEBUG] SSE队列发送失败: {str(e)}")
    except Exception as e:
        print(f"[ERROR] 处理AI响应时发生异常: {str(e)}")
        print(f"[DEBUG] 开始处理AI请求: {user_question}")
        
        # 获取AI回复，不再传入sid和room
        ai_reply = get_ai_response(user_question)
        
        # 构造响应消息（单次完整回复）
        response_message = {
            'type': 'system',
            'content': f"成小理: {ai_reply}",
            'time': get_current_time(),
            'nickname': '成小理',
            'is_ai': True
        }
        
        # 通过WebSocket发送完整响应
        socketio.emit('message', response_message, room=room)
        print(f"[DEBUG] 已通过WebSocket发送AI回复")
        
        # 同时通过SSE发送响应（如果连接存在）
        if sid in sse_queues:
            try:
                sse_queues[sid].put(response_message)
                print(f"[DEBUG] 已通过SSE发送AI回复到会话 {sid}")
            except Exception as e:
                print(f"[DEBUG] SSE队列发送失败: {str(e)}")

# 处理电影解析请求
def handle_movie_command(message):
    """处理电影解析请求，生成iframe嵌入代码"""
    # 定义解析服务器URL
    parse_server = "https://jx.m3u8.tv/jiexi/?url="
    
    # 提取URL地址（匹配@电影[url]或@电源[url]格式）
    url_pattern = re.compile(r'@(?:电影|电源)\[(.*?)\]')
    match = url_pattern.search(message)
    
    if match:
        url = match.group(1)
        if url:
            # 生成带有关闭按钮的iframe容器
            iframe_url = parse_server + url
            iframe_html = f'''<div class="movie-container" style="position: relative; display: inline-block;">
                <iframe src="{iframe_url}" width="400" height="400" frameborder="0" allowfullscreen></iframe>
                <button class="close-movie-btn" style="position: absolute; top: -15px; right: -15px; background: red; color: white; border: none; border-radius: 50%; width: 30px; height: 30px; cursor: pointer; font-weight: bold;">×</button>
            </div>'''
            return iframe_html
        else:
            return "请在@电影或@电源后输入有效的视频URL地址，格式为@电影[url]或@电源[url]"
    else:
        return "请按照正确格式输入命令：@电影[url]或@电源[url]"

# 处理天气查询请求
def handle_weather_command(message):
    """处理天气查询请求，获取指定城市的天气信息"""
    # 提取城市名称（匹配@天气城市名称或@天气 城市名称格式，只提取中文城市名）
    city_pattern = re.compile(r'@天气\s*([\u4e00-\u9fa5]+)')
    match = city_pattern.search(message)
    
    if not match:
        return "请按照正确格式输入命令：@天气城市名称或@天气 城市名称，例如@天气南京或@天气 南京"
    
    city_name = match.group(1)
    if not city_name:
        return "请在@天气后输入有效的城市名称，格式为@天气城市名称或@天气 城市名称"
    
    try:
        # 使用用户提供的中国天气网API，直接将用户输入的城市名称传递给API
        app_id = "10010469"  # 用户提供的最新ID
        developer_key = "ad17af3ed891d867568636d5597d9ca0"
        city = city_name
        api_url = f"https://cn.apihz.cn/api/tianqi/tqyb.php?id={app_id}&key={developer_key}&place={city}"
        
        # 发送请求
        response = requests.get(api_url, timeout=10)
        
        # 解析响应
        if response.status_code == 200:
            # 解析JSON响应
            try:
                data = response.json()
                if data.get('code') == 200:
                    # API返回成功，格式化输出天气信息
                    nowinfo = data.get('nowinfo', {})
                    weather_info = f"{city_name} — 地区：{data.get('name', city_name)}  "
                    weather_info += f"天气：{data.get('weather1', '未知')}转{data.get('weather2', '未知')}  "
                    weather_info += f"当前温度：{nowinfo.get('temperature', '未知')}℃  "
                    weather_info += f"湿度：{nowinfo.get('humidity', '未知')}%  "
                    weather_info += f"风向：{nowinfo.get('windDirection', '未知')}  "
                    weather_info += f"风力：{nowinfo.get('windScale', '未知')}（{nowinfo.get('windSpeed', '未知')}m/s）"
                    
                    # 如果有天气预警信息，也一并显示
                    alarm = data.get('alarm', {})
                    if alarm:
                        weather_info += f"\n⚠️ 天气预警：{alarm.get('title', '未知')}"
                        weather_info += f"（发布时间：{alarm.get('effective', '未知')}）"
                    
                    return weather_info
                else:
                    # API返回错误
                    return f"天气查询失败：{data.get('msg', '未知错误')}"
            except json.JSONDecodeError:
                # 响应不是JSON格式，直接返回
                return f"{city_name} — 当前天气：{response.text}"
        else:
            # API请求失败，返回错误信息
            return "天气查询服务暂时不可用，请稍后重试"
                
    except Exception as e:
        print(f"[ERROR] 天气查询异常: {str(e)}")
        return "天气查询失败，请稍后重试或检查城市名称是否正确"

# 处理新闻命令
def handle_news_command(nickname):
    try:
        # 新闻API地址
        url = "https://api.yujn.cn/api/new.php"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # 请求参数
        params = {
            'count': 10
        }
        
        print(f"[INFO] 正在调用新闻API: {url}")
        response = requests.request("GET", url, params=params, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"[ERROR] 新闻API请求失败，状态码: {response.status_code}")
            return f"{nickname} 新闻查询失败，请稍后重试"
            
        data = response.json()
        
        if data.get("code") != 200:
            print(f"[ERROR] 新闻API返回错误: {data.get('message', '未知错误')}")
            return f"{nickname} 新闻查询失败，请稍后重试"
            
        news_list = data.get("data", [])
        
        if not news_list:
            return f"{nickname} 暂时没有最新新闻"
        
        # 构建新闻卡片HTML
        news_cards = ""
        
        # 只显示前5条新闻
        for news in news_list[:5]:
            title = news.get("title", "未知标题")
            brief = news.get("brief", "暂无摘要")
            time = news.get("time", "")
            image = news.get("image", "")
            url = news.get("url", "#")
            
            # 处理图片URL（移除可能的额外引号）
            if image:
                image = image.strip().strip("'\"`")
            else:
                image = "https://via.placeholder.com/300x160?text=News"
            
            # 处理URL（移除可能的额外引号）
            if url:
                url = url.strip().strip("'\"`")
            
            news_card = f"""
            <div class="news-card bg-card rounded-xl p-4 border border-gray-800 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
                <a href="{url}" target="_blank" rel="noopener noreferrer" class="block">
                    <div class="flex flex-col lg:flex-row space-y-4 lg:space-y-0 lg:space-x-4">
                        <div class="lg:w-1/3">
                            <img src="{image}" alt="{title}" class="w-full h-40 object-cover rounded-lg shadow-md">
                        </div>
                        <div class="lg:w-2/3">
                            <div class="flex items-center mb-2">
                                <span class="text-xs text-muted mr-2">{time}</span>
                                <span class="text-xs bg-accent text-white px-2 py-0.5 rounded-full">新闻</span>
                            </div>
                            <h3 class="text-white font-semibold text-lg mb-2 line-clamp-2 hover:text-accent transition-colors">{title}</h3>
                            <p class="text-gray-400 text-sm line-clamp-3">{brief}</p>
                        </div>
                    </div>
                </a>
            </div>
            """
            
            news_cards += news_card
        
        # 添加提示信息
        note_html = '<p class="text-gray-500 text-xs mt-4 text-center">📢 点击卡片查看完整新闻内容</p>'
        
        return news_cards + note_html
        
    except Exception as e:
        print(f"[ERROR] 新闻查询异常: {str(e)}")
        return f"{nickname} 新闻查询失败，请稍后重试"

# 处理音乐命令
def handle_music_command(nickname, song_name=None):
    try:
        # 新的音乐API地址
        url = "https://api.qqsuu.cn/api/dm-randmusic"
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0'
        }
        
        # 请求参数
        params = {
            'sort': '热歌榜',
            'format': 'json'
        }
        
        # 注意：当前API不支持搜索功能，只能获取随机音乐
        if song_name:
            # 如果用户指定了歌曲名，仍然只能返回随机音乐
            print(f"[INFO] 用户请求歌曲: {song_name}，但API不支持搜索，将返回随机音乐")
        
        print(f"[INFO] 正在调用音乐API: {url}")
        response = requests.request("GET", url, params=params, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"[ERROR] 音乐API请求失败，状态码: {response.status_code}")
            return f"{nickname} 音乐查询失败，请稍后重试"
            
        data = response.json()
        
        if data.get("code") != 1:
            print(f"[ERROR] 音乐API返回错误: {data.get('msg', '未知错误')}")
            return f"{nickname} 音乐查询失败，请稍后重试"
            
        music_data = data.get("data", {})
        name = music_data.get("name", "未知歌名")
        url = music_data.get("url", "")
        picurl = music_data.get("picurl", "")
        artistsname = music_data.get("artistsname", "未知歌手")
        
        # 新API返回的picurl可能为空，设置默认图片
        if not picurl:
            picurl = "https://via.placeholder.com/120x120?text=Music"
        
        # 添加提示信息
        note_html = '<p class="text-gray-500 text-xs mt-2 italic">提示：当前API仅支持随机音乐，无法搜索指定歌曲</p>'
        
        # 构建音乐卡片的HTML
        audio_html = ""
        if url:
            audio_html = '<audio controls class="w-full mt-3 bg-gray-700 rounded-lg p-1">'
            audio_html += '<source src="' + url + '" type="audio/mpeg">'
            audio_html += '您的浏览器不支持音频播放'
            audio_html += '</audio>'
        else:
            audio_html = '<p class="text-gray-500 text-sm mt-3">当前歌曲无法播放</p>'
        
        music_card = f"""
        <div class="music-card bg-gradient-to-br from-gray-800 to-gray-900 rounded-xl p-4 border border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
            <div class="flex items-start space-x-4">
                <img src="{picurl}" alt="{name}" class="w-20 h-20 rounded-lg object-cover shadow-md">
                <div class="flex-1">
                    <h3 class="text-white font-semibold text-lg truncate">{name}</h3>
                    <p class="text-gray-400 text-sm mt-1">{artistsname}</p>
                    {audio_html}
                    {note_html}
                </div>
            </div>
        </div>
        """
        
        return music_card
        
    except Exception as e:
        print(f"[ERROR] 音乐查询异常: {str(e)}")
        return f"{nickname} 音乐查询失败，请稍后重试"

# 生成命令响应
def generate_command_response(nickname, message):
    # 匹配特殊命令
    if '@成小理' in message:
        # 对于@成小理命令，返回开始处理的提示
        return f'成小理正在思考中...'
    elif '@音乐一下' in message:
        return f'{nickname} 正在调用 @音乐一下 的功能...'
    elif '@天气' in message:
        # @天气命令已经实现，不需要显示开发中提示
        return f'{nickname} 正在查询天气...'
    elif '@新闻' in message:
        return f'{nickname} 正在查询最新新闻...'
    elif '@小视频' in message:
        return f'{nickname} 正在调用 @小视频 的功能...（接口开发中）'
    else:
        # 默认响应
        return f'{nickname} 发送了一条特殊消息，但功能正在开发中'

if __name__ == '__main__':
    # 初始化数据库
    init_db()
    # 使用socketio.run启动应用，使用默认异步模式
    socketio.run(app, host='0.0.0.0', port=8000, debug=True, allow_unsafe_werkzeug=True)