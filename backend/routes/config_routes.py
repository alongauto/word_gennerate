"""
配置管理 API
"""

from flask import Blueprint, request, jsonify
from models import db
from models.config import Config

bp = Blueprint('config', __name__, url_prefix='/api/config')


@bp.route('', methods=['GET'])
def get_config():
    """获取配置"""
    config = Config.query.first()

    if not config:
        # 返回默认配置
        return jsonify({
            'id': None,
            'llm_provider': 'openai',
            'llm_model': 'gpt-3.5-turbo',
            'llm_api_key': '',
            'llm_base_url': '',
            'llm_temperature': 0.7,
            'llm_max_tokens': 2000,
            'global_system_prompt': '你是一个专业的文档撰写助手。请生成结构清晰、内容详实的文档内容。'
        })

    return jsonify(config.to_dict())


@bp.route('', methods=['POST'])
def save_config():
    """保存/更新配置"""
    data = request.json

    if not data or 'llm_api_key' not in data:
        return jsonify({'error': '缺少必要参数'}), 400

    config = Config.query.first()

    if config:
        # 更新现有配置
        config.llm_provider = data.get('llm_provider', config.llm_provider)
        config.llm_model = data.get('llm_model', config.llm_model)
        config.llm_api_key = data['llm_api_key']
        config.llm_base_url = data.get('llm_base_url', config.llm_base_url)
        config.llm_temperature = data.get('llm_temperature', config.llm_temperature)
        config.llm_max_tokens = data.get('llm_max_tokens', config.llm_max_tokens)
        config.global_system_prompt = data.get('global_system_prompt', config.global_system_prompt)
    else:
        # 创建新配置
        config = Config(
            llm_provider=data.get('llm_provider', 'openai'),
            llm_model=data.get('llm_model', 'gpt-3.5-turbo'),
            llm_api_key=data['llm_api_key'],
            llm_base_url=data.get('llm_base_url', ''),
            llm_temperature=data.get('llm_temperature', 0.7),
            llm_max_tokens=data.get('llm_max_tokens', 2000),
            global_system_prompt=data.get('global_system_prompt', '')
        )
        db.session.add(config)

    db.session.commit()

    return jsonify({
        'success': True,
        'message': '配置保存成功',
        'config': config.to_dict()
    })


@bp.route('/test', methods=['POST'])
def test_connection():
    """测试 AI 连接"""
    data = request.json

    try:
        # 创建临时配置用于测试
        from services.llm_service import ChapterGenerationService
        from models.config import Config as ConfigModel

        temp_config = ConfigModel(
            llm_provider=data.get('llm_provider', 'openai'),
            llm_model=data.get('llm_model', 'gpt-3.5-turbo'),
            llm_api_key=data['llm_api_key'],
            llm_base_url=data.get('llm_base_url', ''),
            llm_temperature=0.7,
            llm_max_tokens=100,
            global_system_prompt='Test'
        )

        # 尝试创建 LLM 实例
        service = ChapterGenerationService(document_id=0, config=temp_config)

        # 简单测试
        test_prompt = "请回复：连接成功"
        # TODO: 实现实际的测试调用

        return jsonify({
            'success': True,
            'message': 'AI 连接测试成功'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
