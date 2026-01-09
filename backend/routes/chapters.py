"""
章节管理 API
"""

from flask import Blueprint, request, jsonify
from models import db
from models.chapter import Chapter
from models.document import Document

bp = Blueprint('chapters', __name__, url_prefix='/api/chapters')


@bp.route('', methods=['GET'])
def get_chapters():
    """获取文档的所有章节"""
    document_id = request.args.get('document_id', type=int)

    if not document_id:
        return jsonify({'error': '缺少 document_id 参数'}), 400

    chapters = Chapter.query.filter_by(document_id=document_id)\
        .order_by(Chapter.order_index).all()

    return jsonify([ch.to_dict() for ch in chapters])


@bp.route('', methods=['POST'])
def create_chapter():
    """创建新章节"""
    data = request.json

    if not data or 'document_id' not in data or 'title' not in data or 'chapter_prompt' not in data:
        return jsonify({'error': '缺少必要参数'}), 400

    # 自动计算 order_index
    max_order = db.session.query(db.func.max(Chapter.order_index))\
        .filter_by(document_id=data['document_id']).scalar()
    order_index = (max_order or 0) + 1

    chapter = Chapter(
        document_id=data['document_id'],
        order_index=order_index,
        title=data['title'],
        user_description=data.get('user_description', ''),
        chapter_prompt=data['chapter_prompt']
    )

    db.session.add(chapter)

    # 更新文档的章节统计
    document = Document.query.get(data['document_id'])
    if document:
        document.update_chapter_count()

    db.session.commit()

    return jsonify(chapter.to_dict()), 201


@bp.route('/<int:chapter_id>', methods=['GET'])
def get_chapter(chapter_id):
    """获取单个章节"""
    chapter = Chapter.query.get_or_404(chapter_id)
    return jsonify(chapter.to_dict())


@bp.route('/<int:chapter_id>', methods=['PUT'])
def update_chapter(chapter_id):
    """更新章节"""
    chapter = Chapter.query.get_or_404(chapter_id)
    data = request.json

    # 可更新的字段
    updatable_fields = [
        'title', 'user_description', 'chapter_prompt',
        'edited_content', 'order_index'
    ]

    for field in updatable_fields:
        if field in data:
            setattr(chapter, field, data[field])

    # 如果编辑了内容，更新状态
    if 'edited_content' in data:
        chapter.status = 'edited'

    db.session.commit()
    return jsonify(chapter.to_dict())


@bp.route('/<int:chapter_id>', methods=['DELETE'])
def delete_chapter(chapter_id):
    """删除章节"""
    chapter = Chapter.query.get_or_404(chapter_id)
    document_id = chapter.document_id

    db.session.delete(chapter)

    # 更新文档的章节统计
    document = Document.query.get(document_id)
    if document:
        document.update_chapter_count()

    db.session.commit()

    return jsonify({'success': True, 'message': '章节删除成功'})


@bp.route('/reorder', methods=['POST'])
def reorder_chapters():
    """批量调整章节顺序"""
    data = request.json  # [{"id": 1, "order_index": 1}, ...]

    if not data or not isinstance(data, list):
        return jsonify({'error': '无效的请求数据'}), 400

    for item in data:
        if 'id' in item and 'order_index' in item:
            chapter = Chapter.query.get(item['id'])
            if chapter:
                chapter.order_index = item['order_index']

    db.session.commit()
    return jsonify({'success': True, 'message': '章节顺序调整成功'})
