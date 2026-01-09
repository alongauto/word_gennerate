"""
Word 文档生成服务
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
import markdown
from bs4 import BeautifulSoup
import os
import time


class WordDocumentGenerator:
    """Word 文档生成器（支持 Markdown）"""

    def __init__(self):
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        """设置文档样式"""
        # 设置中文字体
        self.doc.styles['Normal'].font.name = '微软雅黑'
        self.doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        self.doc.styles['Normal'].font.size = Pt(12)

        # 设置标题样式
        for i in range(1, 4):
            heading_style = self.doc.styles[f'Heading {i}']
            heading_style.font.name = '微软雅黑'
            heading_style.font.bold = True
            heading_style.font.color.rgb = RGBColor(0, 0, 0)

    def generate(self, document_id):
        """生成 Word 文档"""
        from models.document import Document as DocModel
        from models.chapter import Chapter

        # 获取文档信息
        document = DocModel.query.get(document_id)
        if not document:
            raise ValueError(f"文档 {document_id} 不存在")

        # 添加文档标题
        title = self.doc.add_heading(document.title, 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        # 添加文档描述
        if document.description:
            desc_para = self.doc.add_paragraph(document.description)
            desc_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        # 添加目录占位符
        self.doc.add_page_break()
        self.doc.add_paragraph('目录', style='Heading 1')
        toc_paragraph = self.doc.add_paragraph()
        toc_paragraph.add_run('【在 Word 中右键点击此处 → 更新域 → 更新整个目录】')
        toc_paragraph.style.font.color.rgb = RGBColor(255, 0, 0)

        # 插入分页
        self.doc.add_page_break()

        # 获取所有章节
        chapters = Chapter.query.filter_by(
            document_id=document_id
        ).order_by(Chapter.order_index).all()

        # 逐章处理
        for chapter in chapters:
            # 使用编辑后的内容（如果有），否则使用生成的内容
            content = chapter.edited_content or chapter.generated_content

            if not content:
                # 如果章节没有内容，跳过
                continue

            # 添加章节标题
            self.doc.add_heading(chapter.title, 1)

            # 解析 Markdown 内容
            self._parse_markdown_content(content)

            # 章节间不强制分页（可根据需要调整）
            # self.doc.add_page_break()

        # 保存文档
        output_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'outputs')
        os.makedirs(output_dir, exist_ok=True)

        filename = f'document_{document_id}_{int(time.time())}.docx'
        output_path = os.path.join(output_dir, filename)
        self.doc.save(output_path)

        return output_path

    def _parse_markdown_content(self, markdown_text):
        """解析 Markdown 内容并转换为 Word 格式"""

        # 转换 Markdown 为 HTML
        html = markdown.markdown(
            markdown_text,
            extensions=['tables', 'fenced_code', 'nl2br']
        )

        # 解析 HTML
        soup = BeautifulSoup(html, 'html.parser')

        for element in soup.children:
            if not element.name:
                # 纯文本节点
                if element.strip():
                    self.doc.add_paragraph(element.strip())
                continue

            if element.name == 'h1':
                self.doc.add_heading(element.get_text(), 1)
            elif element.name == 'h2':
                self.doc.add_heading(element.get_text(), 2)
            elif element.name == 'h3':
                self.doc.add_heading(element.get_text(), 3)
            elif element.name == 'p':
                self._add_paragraph_with_images(element)
            elif element.name == 'ul':
                self._add_list(element, ordered=False)
            elif element.name == 'ol':
                self._add_list(element, ordered=True)
            elif element.name == 'table':
                self._add_table(element)
            elif element.name == 'pre':
                self._add_code_block(element)
            elif element.name == 'blockquote':
                self._add_blockquote(element)

    def _add_paragraph_with_images(self, p_element):
        """添加段落（处理图片和内联格式）"""
        paragraph = self.doc.add_paragraph()

        for content in p_element.children:
            if isinstance(content, str):
                if content.strip():
                    paragraph.add_run(content)
            elif content.name == 'img':
                # 处理图片
                img_src = content.get('src')
                img_alt = content.get('alt', '')

                # 如果是本地文件，插入图片
                if img_src and os.path.exists(img_src):
                    try:
                        paragraph.add_run().add_picture(img_src, width=Inches(4))
                    except:
                        # 插入失败则显示占位符
                        run = paragraph.add_run(f'[图片: {img_alt}]')
                        run.font.color.rgb = RGBColor(255, 0, 0)
                else:
                    # 占位符
                    run = paragraph.add_run(f'[图片: {img_alt}]')
                    run.font.color.rgb = RGBColor(255, 0, 0)

            elif content.name == 'strong' or content.name == 'b':
                paragraph.add_run(content.get_text()).bold = True
            elif content.name == 'em' or content.name == 'i':
                paragraph.add_run(content.get_text()).italic = True
            elif content.name == 'code':
                run = paragraph.add_run(content.get_text())
                run.font.name = 'Consolas'
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(220, 50, 47)
            elif content.name == 'a':
                run = paragraph.add_run(content.get_text())
                run.font.color.rgb = RGBColor(0, 0, 255)
                run.font.underline = True

    def _add_list(self, list_element, ordered=False):
        """添加列表"""
        for i, li in enumerate(list_element.find_all('li', recursive=False)):
            text = li.get_text().strip()
            if text:
                paragraph = self.doc.add_paragraph(text, style='List Number' if ordered else 'List Bullet')

    def _add_table(self, table_element):
        """添加表格"""
        rows = table_element.find_all('tr')
        if not rows:
            return

        # 计算列数
        first_row_cells = rows[0].find_all(['th', 'td'])
        cols = len(first_row_cells)

        if cols == 0:
            return

        # 创建表格
        table = self.doc.add_table(rows=len(rows), cols=cols)
        table.style = 'Light Grid Accent 1'

        # 填充数据
        for i, tr in enumerate(rows):
            cells = tr.find_all(['th', 'td'])
            for j, cell in enumerate(cells):
                if j < cols:
                    table.rows[i].cells[j].text = cell.get_text().strip()

                    # 表头加粗
                    if cell.name == 'th':
                        for paragraph in table.rows[i].cells[j].paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True

    def _add_code_block(self, pre_element):
        """添加代码块"""
        code = pre_element.get_text()
        if code.strip():
            paragraph = self.doc.add_paragraph()
            run = paragraph.add_run(code)
            run.font.name = 'Consolas'
            run.font.size = Pt(9)
            paragraph.paragraph_format.left_indent = Inches(0.5)
            paragraph.paragraph_format.space_before = Pt(6)
            paragraph.paragraph_format.space_after = Pt(6)

    def _add_blockquote(self, blockquote_element):
        """添加引用块"""
        text = blockquote_element.get_text().strip()
        if text:
            paragraph = self.doc.add_paragraph(text)
            paragraph.paragraph_format.left_indent = Inches(0.5)
            paragraph.paragraph_format.right_indent = Inches(0.5)
            paragraph.style.font.italic = True
