"""
配置表模型
"""

from . import db
from datetime import datetime


class Config(db.Model):
    """AI 模型配置表"""
    __tablename__ = 'configs'

    id = db.Column(db.Integer, primary_key=True)
    llm_provider = db.Column(db.String(50), nullable=False, default='openai')
    llm_model = db.Column(db.String(100), nullable=False, default='gpt-3.5-turbo')
    llm_api_key = db.Column(db.Text, nullable=False)
    llm_base_url = db.Column(db.Text)
    llm_temperature = db.Column(db.Float, default=0.7)
    llm_max_tokens = db.Column(db.Integer, default=2000)
    global_system_prompt = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'llm_provider': self.llm_provider,
            'llm_model': self.llm_model,
            'llm_api_key': self.llm_api_key[:10] + '...' if self.llm_api_key else None,  # 隐藏完整密钥
            'llm_base_url': self.llm_base_url,
            'llm_temperature': self.llm_temperature,
            'llm_max_tokens': self.llm_max_tokens,
            'global_system_prompt': self.global_system_prompt,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<Config {self.llm_provider}:{self.llm_model}>'
