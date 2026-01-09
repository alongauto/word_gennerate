"""
文档管理 API
"""

from flask import Blueprint, request, jsonify
from models import db
from models.document import Document
from models.chapter import Chapter

bp = Blueprint('documents', __name__, url_prefix='/api/documents')


@bp.route('', methods=['GET'])
def get_documents():
    """获取所有文档"""
    documents = Document.query.order_by(Document.updated_at.desc()).all()
    return jsonify([doc.to_dict() for doc in documents])


@bp.route('', methods=['POST'])
def create_document():
    """创建新文档"""
    data = request.json

    if not data or 'title' not in data:
        return jsonify({'error': '标题不能为空'}), 400

    document = Document(
        title=data['title'],
        description=data.get('description', '')
    )

    db.session.add(document)
    db.session.commit()

    return jsonify(document.to_dict()), 201


@bp.route('/<int:document_id>', methods=['GET'])
def get_document(document_id):
    """获取单个文档详情"""
    document = Document.query.get_or_404(document_id)

    # 更新章节统计
    document.update_chapter_count()
    db.session.commit()

    return jsonify(document.to_dict())


@bp.route('/<int:document_id>', methods=['PUT'])
def update_document(document_id):
    """更新文档"""
    document = Document.query.get_or_404(document_id)
    data = request.json

    if 'title' in data:
        document.title = data['title']
    if 'description' in data:
        document.description = data['description']
    if 'status' in data:
        document.status = data['status']

    db.session.commit()
    return jsonify(document.to_dict())


@bp.route('/<int:document_id>', methods=['DELETE'])
def delete_document(document_id):
    """删除文档"""
    document = Document.query.get_or_404(document_id)

    db.session.delete(document)
    db.session.commit()

    return jsonify({'success': True, 'message': '文档删除成功'})
