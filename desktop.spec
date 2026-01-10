# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 分析主程序和依赖
a = Analysis(
    ['desktop_launcher.py'],
    pathex=[],
    binaries=[],
    datas=[
        # 包含前端静态文件
        ('frontend', 'frontend'),
        ('frontend-v2/dist', 'frontend-v2/dist'),  # 如果使用 Vue 3 构建后的文件
        # 包含数据库文件(可选,打包后会在用户目录创建新的)
        # ('backend/database.db', 'backend'),
        # 包含模型配置和其他资源
        ('models', 'models') if os.path.exists('models') else None,
        ('outputs', 'outputs') if os.path.exists('outputs') else None,
    ],
    hiddenimports=[
        'flask',
        'flask_cors',
        'flask_sqlalchemy',
        'sqlalchemy',
        'langchain',
        'langchain_openai',
        'langchain_anthropic',
        'langchain_community',
        'python-docx',
        'markdown',
        'beautifulsoup4',
        'lxml',
        'tiktoken',
        'python-dotenv',
        'requests',
        'webview',
        # 添加所有路由模块
        'routes.documents',
        'routes.chapters',
        'routes.streaming',
        'routes.config_routes',
        'routes.export',
        # 添加所有服务模块
        'services.llm_service',
        'services.memory_service',
        'services.word_service',
        # 添加所有模型
        'models.config',
        'models.document',
        'models.chapter',
        'models.generation_history',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'IPython',
        'notebook',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 过滤掉 None 值
a.datas = [(name, path, type_) for name, path, type_ in a.datas if path is not None]

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='WordAI文档生成系统',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 隐藏控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app.ico' if os.path.exists('app.ico') else None,  # 应用图标(可选)
)
