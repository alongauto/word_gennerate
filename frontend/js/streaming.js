/**
 * SSE 流式生成管理
 */

class StreamingGenerator {
    constructor(chapterId, contentContainerId) {
        this.chapterId = chapterId;
        this.container = document.getElementById(contentContainerId);
        this.eventSource = null;
        this.fullContent = '';
    }

    start(mode = 'single', includeSubsequent = false) {
        // 清空内容区
        this.container.innerHTML = '<div class="alert alert-info">正在准备生成...</div>';

        // 建立 SSE 连接
        const url = `http://localhost:5000/api/stream/generate/${this.chapterId}?mode=${mode}&subsequent=${includeSubsequent}`;
        this.eventSource = new EventSource(url);

        // 接收流式数据
        this.eventSource.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);

                switch(data.type) {
                    case 'start':
                        this.handleStart(data);
                        break;
                    case 'chunk':
                        this.handleChunk(data);
                        break;
                    case 'complete':
                        this.handleComplete(data);
                        break;
                    case 'error':
                        this.handleError(data);
                        break;
                }
            } catch (e) {
                console.error('解析 SSE 数据失败:', e);
            }
        };

        this.eventSource.onerror = (error) => {
            console.error('SSE 连接错误:', error);
            this.handleError({ error: 'SSE 连接失败' });
            this.stop();
        };
    }

    handleStart(data) {
        console.log(`开始生成章节: ${data.chapter_title}`);
        this.fullContent = '';
        this.container.innerHTML = `
            <div class="border-bottom pb-2 mb-3">
                <h4>${escapeHtml(data.chapter_title)}</h4>
                <div class="spinner-border spinner-border-sm text-primary" role="status">
                    <span class="visually-hidden">生成中...</span>
                </div>
                <span class="text-muted ms-2">正在生成中...</span>
            </div>
            <div class="content-display" style="white-space: pre-wrap;"></div>
        `;
    }

    handleChunk(data) {
        // 实时追加内容
        this.fullContent += data.content;
        const contentDiv = this.container.querySelector('.content-display');
        if (contentDiv) {
            contentDiv.textContent = this.fullContent;

            // 自动滚动到底部
            this.container.scrollTop = this.container.scrollHeight;
        }
    }

    handleComplete(data) {
        console.log(`章节生成完成，用时: ${data.generation_time}s`);

        // 更新状态显示
        const statusDiv = this.container.querySelector('.border-bottom');
        if (statusDiv) {
            statusDiv.innerHTML = `
                <h4>生成完成 ✓</h4>
                <p class="text-success mb-0">
                    用时: ${data.generation_time} 秒
                    <button class="btn btn-sm btn-primary ms-2" onclick="loadChapters()">刷新列表</button>
                </p>
            `;
        }

        this.stop();

        // 刷新章节列表
        if (typeof loadChapters === 'function') {
            setTimeout(() => loadChapters(), 500);
        }
    }

    handleError(data) {
        console.error('生成失败:', data.error);

        this.container.innerHTML = `
            <div class="alert alert-danger">
                <h5>生成失败</h5>
                <p>${escapeHtml(data.error || '未知错误')}</p>
                <button class="btn btn-danger btn-sm" onclick="location.reload()">刷新页面</button>
            </div>
        `;

        this.stop();
    }

    stop() {
        if (this.eventSource) {
            this.eventSource.close();
            this.eventSource = null;
        }
    }
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
