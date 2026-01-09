"""
生成历史表模型
"""

from . import db
from datetime import datetime


class GenerationHistory(db.Model):
    """生成历史表（版本控制）"""
    __tablename__ = 'generation_history'

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapters.id', ondelete='CASCADE'), nullable=False)
    version = db.Column(db.Integer, default=1)
    prompt_used = db.Column(db.Text)
    generated_content = db.Column(db.Text)
    global_context = db.Column(db.Text)  # Memory 快照
    tokens_used = db.Column(db.Integer, default=0)
    generation_time = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'chapter_id': self.chapter_id,
            'version': self.version,
            'prompt_used': self.prompt_used,
            'generated_content': self.generated_content,
            'global_context': self.global_context,
            'tokens_used': self.tokens_used,
            'generation_time': self.generation_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<GenerationHistory chapter={self.chapter_id} version={self.version}>'
