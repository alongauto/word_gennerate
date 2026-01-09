/**
 * 编辑器页面逻辑
 */

let documentId;
let chapters = [];
let chapterModal;
let currentEditingChapter = null;
let quillEditor;

// 初始化
window.onload = async function() {
    const params = new URLSearchParams(window.location.search);
    documentId = params.get('id');

    if (!documentId) {
        alert('缺少文档 ID');
        window.location.href = 'index.html';
        return;
    }

    // 初始化模态框
    chapterModal = new bootstrap.Modal(document.getElementById('chapterModal'));

    // 初始化 Quill 编辑器
    quillEditor = new Quill('#quillEditor', {
        theme: 'snow',
        modules: {
            toolbar: [
                ['bold', 'italic', 'underline'],
                ['blockquote', 'code-block'],
                [{ 'list': 'ordered'}, { 'list': 'bullet' }],
                [{ 'header': [1, 2, 3, false] }],
                ['link', 'image'],
                ['clean']
            ]
        }
    });

    // 加载文档和章节
    await loadDocument();
    await loadChapters();
};

// 加载文档信息
async function loadDocument() {
    try {
        const doc = await DocumentAPI.getDocument(documentId);
        document.getElementById('docTitle').textContent = doc.title;
        document.title = doc.title + ' - Word AI';
    } catch (error) {
        console.error('加载文档失败:', error);
        alert('加载文档失败');
    }
}

// 加载章节列表
async function loadChapters() {
    try {
        chapters = await DocumentAPI.getChapters(documentId);
        renderChapters();
    } catch (error) {
        console.error('加载章节失败:', error);
        alert('加载章节失败');
    }
}

// 渲染章节列表
function renderChapters() {
    const tbody = document.getElementById('chapterList');

    if (chapters.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">还没有章节，点击"添加章节"开始创建</td></tr>';
        return;
    }

    tbody.innerHTML = chapters.map((ch, index) => `
        <tr data-chapter-id="${ch.id}">
            <td>${index + 1}</td>
            <td>
                <input type="text" class="form-control form-control-sm" value="${escapeHtml(ch.title)}"
                    onchange="updateChapterField(${ch.id}, 'title', this.value)">
            </td>
            <td>
                <textarea class="form-control form-control-sm" rows="2"
                    onchange="updateChapterField(${ch.id}, 'user_description', this.value)">${escapeHtml(ch.user_description || '')}</textarea>
            </td>
            <td>
                <textarea class="form-control form-control-sm" rows="2"
                    onchange="updateChapterField(${ch.id}, 'chapter_prompt', this.value)">${escapeHtml(ch.chapter_prompt || '')}</textarea>
            </td>
            <td>
                <div class="btn-group-vertical btn-group-sm">
                    <button class="btn btn-success btn-sm" onclick="generateChapter(${ch.id})">生成</button>
                    <button class="btn btn-info btn-sm" onclick="viewChapter(${ch.id})" ${ch.status !== 'completed' && ch.status !== 'edited' ? 'disabled' : ''}>查看</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteChapter(${ch.id})">删除</button>
                </div>
                ${getStatusBadge(ch.status)}
            </td>
        </tr>
    `).join('');
}

// 获取状态徽章
function getStatusBadge(status) {
    const badges = {
        'pending': '<span class="badge bg-secondary mt-1">待生成</span>',
        'generating': '<span class="badge bg-warning mt-1">生成中...</span>',
        'completed': '<span class="badge bg-success mt-1">已完成</span>',
        'edited': '<span class="badge bg-info mt-1">已编辑</span>',
        'failed': '<span class="badge bg-danger mt-1">失败</span>'
    };
    return badges[status] || '';
}

// 添加章节
function addChapter() {
    document.getElementById('editChapterId').value = '';
    document.getElementById('chapterTitle').value = '';
    document.getElementById('chapterDescription').value = '';
    document.getElementById('chapterPrompt').value = '';
    chapterModal.show();
}

// 保存章节
async function saveChapter() {
    const chapterId = document.getElementById('editChapterId').value;
    const title = document.getElementById('chapterTitle').value.trim();
    const description = document.getElementById('chapterDescription').value.trim();
    const prompt = document.getElementById('chapterPrompt').value.trim();

    if (!title || !prompt) {
        alert('请填写章节标题和 Prompt');
        return;
    }

    try {
        if (chapterId) {
            // 更新
            await DocumentAPI.updateChapter(chapterId, {
                title,
                user_description: description,
                chapter_prompt: prompt
            });
        } else {
            // 创建
            await DocumentAPI.createChapter(documentId, title, description, prompt);
        }

        chapterModal.hide();
        await loadChapters();
    } catch (error) {
        console.error('保存章节失败:', error);
        alert('保存章节失败');
    }
}

// 更新章节字段
async function updateChapterField(chapterId, field, value) {
    try {
        await DocumentAPI.updateChapter(chapterId, { [field]: value });
    } catch (error) {
        console.error('更新章节失败:', error);
    }
}

// 删除章节
async function deleteChapter(chapterId) {
    if (!confirm('确定要删除这个章节吗？')) {
        return;
    }

    try {
        await DocumentAPI.deleteChapter(chapterId);
        await loadChapters();
    } catch (error) {
        console.error('删除章节失败:', error);
        alert('删除章节失败');
    }
}

// 生成章节
function generateChapter(chapterId) {
    const generator = new StreamingGenerator(chapterId, 'previewArea');
    generator.start('single', false);
}

// 生成全部章节
function generateAll() {
    if (chapters.length === 0) {
        alert('请先添加章节');
        return;
    }

    const generator = new StreamingGenerator(chapters[0].id, 'previewArea');
    generator.start('sequential', false);
}

// 查看章节内容
function viewChapter(chapterId) {
    const chapter = chapters.find(ch => ch.id === chapterId);
    if (!chapter) return;

    const content = chapter.final_content || '暂无内容';
    const previewArea = document.getElementById('previewArea');

    previewArea.innerHTML = `
        <div class="border-bottom pb-2 mb-3">
            <h4>${escapeHtml(chapter.title)}</h4>
            <button class="btn btn-sm btn-primary" onclick="editChapter(${chapterId})">编辑内容</button>
            <button class="btn btn-sm btn-warning" onclick="generateChapter(${chapterId})">重新生成</button>
        </div>
        <div class="content-display">
            ${markdownToHtml(content)}
        </div>
    `;

    currentEditingChapter = chapterId;
}

// 编辑章节内容
function editChapter(chapterId) {
    const chapter = chapters.find(ch => ch.id === chapterId);
    if (!chapter) return;

    const content = chapter.final_content || '';

    document.getElementById('previewArea').style.display = 'none';
    document.getElementById('editorArea').style.display = 'block';

    quillEditor.root.innerHTML = markdownToHtml(content);
    currentEditingChapter = chapterId;
}

// 保存编辑
async function saveEdit() {
    if (!currentEditingChapter) return;

    const content = quillEditor.root.innerHTML;

    try {
        await DocumentAPI.updateChapter(currentEditingChapter, {
            edited_content: content
        });

        alert('保存成功');
        cancelEdit();
        await loadChapters();
        viewChapter(currentEditingChapter);
    } catch (error) {
        console.error('保存失败:', error);
        alert('保存失败');
    }
}

// 取消编辑
function cancelEdit() {
    document.getElementById('previewArea').style.display = 'block';
    document.getElementById('editorArea').style.display = 'none';
    currentEditingChapter = null;
}

// 保存所有
async function saveAll() {
    alert('所有更改已自动保存');
}

// 导出文档
function exportDocument() {
    const url = DocumentAPI.getExportUrl(documentId);
    window.open(url, '_blank');
}

// 简单的 Markdown 到 HTML 转换
function markdownToHtml(markdown) {
    if (!markdown) return '';

    // 简单转换（生产环境应使用专业库如 marked.js）
    let html = markdown
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>');

    return html;
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
