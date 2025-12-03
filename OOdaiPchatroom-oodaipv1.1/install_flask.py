import subprocess
import sys

# 安装所有必要的依赖
print("正在安装所有必要的依赖...")
dependencies = [
    "flask",
    "flask_socketio",
    "requests"
]

for dep in dependencies:
    print(f"正在安装 {dep}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", dep])

print("所有依赖安装完成！")
