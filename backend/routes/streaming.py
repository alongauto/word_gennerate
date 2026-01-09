"""
流式生成 API (SSE)
"""

from flask import Blueprint, Response, stream_with_context, request
from models import db
from models.chapter import Chapter
from models.document import Document
from models.config import Config
from models.generation_history import GenerationHistory
from services.llm_service import ChapterGenerationService
import json
import time

bp = Blueprint('streaming', __name__, url_prefix='/api/stream')


@bp.route('/generate/<int:chapter_id>', methods=['GET'])
def stream_generate_chapter(chapter_id):
    """SSE 流式生成章节"""

    # 获取参数
    mode = request.args.get('mode', 'single')  # single/sequential/batch
    include_subsequent = request.args.get('subsequent', 'false') == 'true'

    def generate():
        try:
            # 获取章节和配置
            chapter = Chapter.query.get(chapter_id)
            if not chapter:
                yield f"data: {json.dumps({'type': 'error', 'error': '章节不存在'}, ensure_ascii=False)}\n\n"
                return

            document = Document.query.get(chapter.document_id)
            config = Config.query.first()

            if not config or not config.llm_api_key:
                yield f"data: {json.dumps({'type': 'error', 'error': '请先配置 AI 模型'}, ensure_ascii=False)}\n\n"
                return

            # 创建生成服务
            service = ChapterGenerationService(
                document_id=chapter.document_id,
                config=config
            )

            # 确定要生成的章节列表
            chapters_to_generate = []

            if mode == 'single' and not include_subsequent:
                chapters_to_generate = [chapter]
            elif mode == 'single' and include_subsequent:
                # 当前章节及后续所有章节
                chapters_to_generate = Chapter.query.filter(
                    Chapter.document_id == chapter.document_id,
                    Chapter.order_index >= chapter.order_index
                ).order_by(Chapter.order_index).all()
            elif mode == 'sequential':
                # 从第一章开始顺序生成
                chapters_to_generate = Chapter.query.filter_by(
                    document_id=chapter.document_id
                ).order_by(Chapter.order_index).all()

            # 逐章生成
            for ch in chapters_to_generate:
                # 发送开始事件
                yield f"data: {json.dumps({'type': 'start', 'chapter_id': ch.id, 'chapter_title': ch.title}, ensure_ascii=False)}\n\n"

                # 更新状态
                ch.status = 'generating'
                ch.generation_mode = mode
                db.session.commit()

                # 流式生成内容
                start_time = time.time()
                full_content = ""

                try:
                    for chunk in service.generate_chapter_streaming(ch):
                        full_content += chunk
                        # 发送内容块
                        yield f"data: {json.dumps({'type': 'chunk', 'content': chunk}, ensure_ascii=False)}\n\n"

                    generation_time = time.time() - start_time

                    # 保存生成结果
                    ch.generated_content = full_content
                    ch.status = 'completed'
                    ch.generation_time = generation_time
                    ch.error_message = None

                    # 保存到历史记录
                    history = GenerationHistory(
                        chapter_id=ch.id,
                        version=GenerationHistory.query.filter_by(chapter_id=ch.id).count() + 1,
                        generated_content=full_content,
                        generation_time=generation_time
                    )
                    db.session.add(history)

                    # 更新文档状态
                    document.update_chapter_count()

                    db.session.commit()

                    # 发送完成事件
                    yield f"data: {json.dumps({'type': 'complete', 'chapter_id': ch.id, 'generation_time': round(generation_time, 2)}, ensure_ascii=False)}\n\n"

                except Exception as e:
                    # 生成失败
                    ch.status = 'failed'
                    ch.error_message = str(e)
                    db.session.commit()

                    yield f"data: {json.dumps({'type': 'error', 'chapter_id': ch.id, 'error': str(e)}, ensure_ascii=False)}\n\n"

        except Exception as e:
            # 整体错误
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)}, ensure_ascii=False)}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )


@bp.route('/generate/batch/<int:document_id>', methods=['GET'])
def stream_generate_all(document_id):
    """批量生成所有章节"""

    def generate():
        try:
            document = Document.query.get(document_id)
            if not document:
                yield f"data: {json.dumps({'type': 'error', 'error': '文档不存在'}, ensure_ascii=False)}\n\n"
                return

            config = Config.query.first()
            if not config or not config.llm_api_key:
                yield f"data: {json.dumps({'type': 'error', 'error': '请先配置 AI 模型'}, ensure_ascii=False)}\n\n"
                return

            # 获取所有章节
            chapters = Chapter.query.filter_by(document_id=document_id)\
                .order_by(Chapter.order_index).all()

            if not chapters:
                yield f"data: {json.dumps({'type': 'error', 'error': '文档没有章节'}, ensure_ascii=False)}\n\n"
                return

            # 创建生成服务
            service = ChapterGenerationService(document_id, config)

            # 逐章生成
            for ch in chapters:
                yield f"data: {json.dumps({'type': 'start', 'chapter_id': ch.id, 'chapter_title': ch.title}, ensure_ascii=False)}\n\n"

                ch.status = 'generating'
                ch.generation_mode = 'batch'
                db.session.commit()

                start_time = time.time()
                full_content = ""

                try:
                    for chunk in service.generate_chapter_streaming(ch):
                        full_content += chunk
                        yield f"data: {json.dumps({'type': 'chunk', 'content': chunk}, ensure_ascii=False)}\n\n"

                    generation_time = time.time() - start_time

                    ch.generated_content = full_content
                    ch.status = 'completed'
                    ch.generation_time = generation_time

                    history = GenerationHistory(
                        chapter_id=ch.id,
                        version=GenerationHistory.query.filter_by(chapter_id=ch.id).count() + 1,
                        generated_content=full_content,
                        generation_time=generation_time
                    )
                    db.session.add(history)
                    document.update_chapter_count()
                    db.session.commit()

                    yield f"data: {json.dumps({'type': 'complete', 'chapter_id': ch.id, 'generation_time': round(generation_time, 2)}, ensure_ascii=False)}\n\n"

                except Exception as e:
                    ch.status = 'failed'
                    ch.error_message = str(e)
                    db.session.commit()
                    yield f"data: {json.dumps({'type': 'error', 'chapter_id': ch.id, 'error': str(e)}, ensure_ascii=False)}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)}, ensure_ascii=False)}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )
