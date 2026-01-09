"""
章节表模型
"""

from . import db
from datetime import datetime


class Chapter(db.Model):
    """章节表"""
    __tablename__ = 'chapters'

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False)
    order_index = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    user_description = db.Column(db.Text)
    chapter_prompt = db.Column(db.Text, nullable=False)
    generated_content = db.Column(db.Text)
    edited_content = db.Column(db.Text)
    content_type = db.Column(db.String(20), default='text')  # text, markdown
    status = db.Column(db.String(20), default='pending')  # pending, generating, completed, edited, failed
    generation_mode = db.Column(db.String(20))  # single, sequential, batch
    error_message = db.Column(db.Text)
    tokens_used = db.Column(db.Integer, default=0)
    generation_time = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 唯一约束：同一文档中章节顺序唯一
    __table_args__ = (
        db.UniqueConstraint('document_id', 'order_index', name='uq_doc_order'),
    )

    # 关联生成历史
    history = db.relationship('GenerationHistory', backref='chapter', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'order_index': self.order_index,
            'title': self.title,
            'user_description': self.user_description,
            'chapter_prompt': self.chapter_prompt,
            'generated_content': self.generated_content,
            'edited_content': self.edited_content,
            'final_content': self.edited_content or self.generated_content,  # 优先使用编辑后的内容
            'content_type': self.content_type,
            'status': self.status,
            'generation_mode': self.generation_mode,
            'error_message': self.error_message,
            'tokens_used': self.tokens_used,
            'generation_time': self.generation_time,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def get_final_content(self):
        """获取最终内容（优先使用编辑后的内容）"""
        return self.edited_content or self.generated_content

    def __repr__(self):
        return f'<Chapter {self.id}: {self.title}>'
