"""
使用 PyInstaller 将 FastAPI 后端打包为独立可执行文件，供 Tauri 桌面应用作为 sidecar 调用。

运行前请确保：
1. 已安装 PyInstaller: pip install pyinstaller
2. 处于 backend 虚拟环境中（如有）
3. 数据文件（如 DataEngineer.csv、api_key.txt、prompts/、db/）已存在

产物：backend/dist/backend_server.exe
"""
import os
import shutil
import subprocess
import sys

# 当前脚本所在目录 = backend/
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BACKEND_DIR, "dist")
BUILD_DIR = os.path.join(BACKEND_DIR, "build")

def clean():
    """清理旧的构建目录，避免 PyInstaller 缓存问题。"""
    for d in (DIST_DIR, BUILD_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"[BUILD] Removed old dir: {d}")

def build():
    """执行 PyInstaller 打包。"""
    entry_py = os.path.join(BACKEND_DIR, "server_entry.py")
    if not os.path.exists(entry_py):
        print(f"[BUILD] Error: {entry_py} not found.")
        sys.exit(1)

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "backend_server",
        "--onefile",
        "--distpath", DIST_DIR,
        "--workpath", BUILD_DIR,
        "--specpath", BACKEND_DIR,
        "--add-data", f"prompts{os.pathsep}prompts",
        "--add-data", f"db{os.pathsep}db",
        "--add-data", f"models{os.pathsep}models",
        "--add-data", f"services{os.pathsep}services",
        "--add-data", f"routers{os.pathsep}routers",
        entry_py,
    ]

    # 项目根目录中的关键数据文件也一并打包
    data_files = ["DataEngineer.csv", "api_key.txt"]
    for f in data_files:
        src = os.path.join(os.path.dirname(BACKEND_DIR), f)
        if os.path.exists(src):
            cmd.extend(["--add-data", f"{src}{os.pathsep}."])
            print(f"[BUILD] Added data file: {f}")

    print(f"[BUILD] Running: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=BACKEND_DIR, check=True)
    print(f"[BUILD] Success: {os.path.join(DIST_DIR, 'backend_server.exe')}")

if __name__ == "__main__":
    clean()
    build()
