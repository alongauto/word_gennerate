"""
Word AI 文档生成系统 - 桌面应用启动器
使用 pywebview 将 Web 应用转换为桌面应用
"""

import webview
import threading
import time
import sys
import os
from pathlib import Path

# 添加 backend 目录到 Python 路径
backend_path = Path(__file__).parent / 'backend'
sys.path.insert(0, str(backend_path))

# 导入 Flask 应用
from app import create_app

# 创建应用实例
app = create_app('production')


class DesktopApp:
    def __init__(self):
        self.flask_thread = None
        self.flask_started = False

    def start_flask(self):
        """启动 Flask 后端服务"""
        try:
            print("正在启动后端服务...")
            # 禁用 Flask 的调试模式和重载功能
            app.run(
                host='127.0.0.1',
                port=5000,
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            print(f"Flask 启动失败: {e}")

    def wait_for_flask(self, max_wait=10):
        """等待 Flask 服务启动"""
        import requests

        print("等待后端服务启动...")
        start_time = time.time()

        while time.time() - start_time < max_wait:
            try:
                response = requests.get('http://127.0.0.1:5000/api/config', timeout=1)
                if response.status_code in [200, 404]:
                    print("后端服务已就绪!")
                    self.flask_started = True
                    return True
            except:
                time.sleep(0.5)

        print("警告: 后端服务启动超时")
        return False

    def on_closing(self):
        """窗口关闭时的清理操作"""
        print("正在关闭应用...")
        # 强制退出所有线程
        os._exit(0)

    def run(self):
        """运行桌面应用"""
        # 启动 Flask 后端(在守护线程中)
        self.flask_thread = threading.Thread(target=self.start_flask, daemon=True)
        self.flask_thread.start()

        # 等待 Flask 启动
        self.wait_for_flask()

        # 创建桌面窗口
        window = webview.create_window(
            title='Word AI 文档生成系统',
            url='http://127.0.0.1:5000',
            width=1400,
            height=900,
            resizable=True,
            fullscreen=False,
            min_size=(1200, 700),
            confirm_close=False
        )

        # 设置窗口关闭事件
        window.events.closing += self.on_closing

        # 启动 webview (阻塞主线程)
        print("正在启动桌面窗口...")
        webview.start(debug=False)


def main():
    """主入口函数"""
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║        Word AI 文档生成系统 - 桌面版                     ║
║        Desktop Application                               ║
║                                                          ║
║        正在启动...                                       ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)

    try:
        app = DesktopApp()
        app.run()
    except KeyboardInterrupt:
        print("\n应用已手动终止")
        sys.exit(0)
    except Exception as e:
        print(f"\n启动失败: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
        sys.exit(1)


if __name__ == '__main__':
    main()
