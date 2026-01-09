"""
导出 API
"""

from flask import Blueprint, send_file, jsonify
from services.word_service import WordDocumentGenerator
from models.document import Document
import os

bp = Blueprint('export', __name__, url_prefix='/api/export')


@bp.route('/word/<int:document_id>', methods=['GET'])
def export_word(document_id):
    """导出 Word 文档"""
    try:
        # 检查文档是否存在
        document = Document.query.get(document_id)
        if not document:
            return jsonify({'error': '文档不存在'}), 404

        # 生成 Word 文档
        generator = WordDocumentGenerator()
        file_path = generator.generate(document_id)

        # 检查文件是否生成成功
        if not os.path.exists(file_path):
            return jsonify({'error': 'Word 文档生成失败'}), 500

        # 发送文件
        return send_file(
            file_path,
            as_attachment=True,
            download_name=f'{document.title}.docx',
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )

    except Exception as e:
        return jsonify({'error': f'导出失败: {str(e)}'}), 500
