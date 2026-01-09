/**
 * 首页 - 文档列表功能
 */

let createModal;

// 加载文档列表
async function loadDocuments() {
    try {
        const documents = await DocumentAPI.getDocuments();
        const container = document.getElementById('documentList');

        if (documents.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center text-muted py-5">
                    <p>还没有文档，点击右上角"新建文档"开始创建</p>
                </div>
            `;
            return;
        }

        container.innerHTML = documents.map(doc => `
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="card">
                    <div class="card-body">
                        <h5 class="card-title">${escapeHtml(doc.title)}</h5>
                        <p class="card-text text-muted small">${escapeHtml(doc.description || '暂无描述')}</p>
                        <div class="d-flex justify-content-between align-items-center">
                            <div class="small text-muted">
                                <span class="badge bg-secondary">${doc.total_chapters} 章节</span>
                                <span class="badge bg-success">${doc.completed_chapters} 已完成</span>
                            </div>
                            <div class="progress" style="width: 100px; height: 8px;">
                                <div class="progress-bar" role="progressbar" style="width: ${doc.progress}%"></div>
                            </div>
                        </div>
                        <div class="mt-3">
                            <a href="editor.html?id=${doc.id}" class="btn btn-primary btn-sm">编辑</a>
                            <button class="btn btn-success btn-sm" onclick="exportDocument(${doc.id}, '${escapeHtml(doc.title)}')">导出</button>
                            <button class="btn btn-danger btn-sm" onclick="deleteDocument(${doc.id})">删除</button>
                        </div>
                        <div class="small text-muted mt-2">
                            创建于 ${new Date(doc.created_at).toLocaleString('zh-CN')}
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('加载文档列表失败:', error);
        alert('加载文档列表失败: ' + error.message);
    }
}

// 显示创建对话框
function showCreateDialog() {
    if (!createModal) {
        createModal = new bootstrap.Modal(document.getElementById('createModal'));
    }
    document.getElementById('docTitle').value = '';
    document.getElementById('docDescription').value = '';
    createModal.show();
}

// 创建文档
async function createDocument() {
    const title = document.getElementById('docTitle').value.trim();
    const description = document.getElementById('docDescription').value.trim();

    if (!title) {
        alert('请输入文档标题');
        return;
    }

    try {
        const result = await DocumentAPI.createDocument(title, description);
        createModal.hide();
        // 跳转到编辑页面
        window.location.href = `editor.html?id=${result.id}`;
    } catch (error) {
        console.error('创建文档失败:', error);
        alert('创建文档失败: ' + error.message);
    }
}

// 导出文档
function exportDocument(documentId, title) {
    const url = DocumentAPI.getExportUrl(documentId);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${title}.docx`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

// 删除文档
async function deleteDocument(documentId) {
    if (!confirm('确定要删除这个文档吗？删除后无法恢复。')) {
        return;
    }

    try {
        await DocumentAPI.deleteDocument(documentId);
        await loadDocuments();
    } catch (error) {
        console.error('删除文档失败:', error);
        alert('删除文档失败: ' + error.message);
    }
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
