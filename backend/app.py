"""
Flask 应用入口
"""

from flask import Flask
from flask_cors import CORS
from models import db
from config import config
import os


def create_app(config_name='default'):
    """应用工厂函数"""

    app = Flask(__name__, static_folder='../frontend', static_url_path='')

    # 加载配置
    app.config.from_object(config[config_name])

    # 启用 CORS
    CORS(app)

    # 初始化数据库
    db.init_app(app)

    # 注册蓝图
    from routes import documents, chapters, config_routes, streaming, export

    app.register_blueprint(documents.bp)
    app.register_blueprint(chapters.bp)
    app.register_blueprint(config_routes.bp)
    app.register_blueprint(streaming.bp)
    app.register_blueprint(export.bp)

    # 首页路由
    @app.route('/')
    def index():
        return app.send_static_file('index.html')

    # 健康检查
    @app.route('/health')
    def health():
        return {'status': 'ok'}

    # 创建数据库表
    with app.app_context():
        db.create_all()
        print("数据库表创建成功")

    return app


if __name__ == '__main__':
    # 获取配置环境
    env = os.environ.get('FLASK_ENV', 'development')
    app = create_app(env)

    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║        Word AI 文档生成系统                              ║
    ║        后端服务已启动                                    ║
    ║                                                          ║
    ║        访问地址: http://localhost:5000                   ║
    ║        API 文档: http://localhost:5000/api/              ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=(env == 'development')
    )
