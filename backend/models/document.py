"""
文档表模型
"""

from . import db
from datetime import datetime


class Document(db.Model):
    """文档表"""
    __tablename__ = 'documents'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft')  # draft, generating, completed
    total_chapters = db.Column(db.Integer, default=0)
    completed_chapters = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联章节
    chapters = db.relationship('Chapter', backref='document', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'total_chapters': self.total_chapters,
            'completed_chapters': self.completed_chapters,
            'progress': round((self.completed_chapters / self.total_chapters * 100) if self.total_chapters > 0 else 0, 2),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def update_chapter_count(self):
        """更新章节统计"""
        from .chapter import Chapter
        self.total_chapters = Chapter.query.filter_by(document_id=self.id).count()
        self.completed_chapters = Chapter.query.filter_by(
            document_id=self.id,
            status='completed'
        ).count()

    def __repr__(self):
        return f'<Document {self.id}: {self.title}>'
