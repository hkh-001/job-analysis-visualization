"""
PyInstaller 打包入口文件。
开发模式请继续使用 uvicorn 直接加载 main:app。
"""
import uvicorn

from main import app

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
