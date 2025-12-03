import subprocess
import sys
import os

# 安装依赖
print("正在安装依赖...")
subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

# 启动应用
print("正在启动应用...")
subprocess.check_call([sys.executable, 'app.py'])
