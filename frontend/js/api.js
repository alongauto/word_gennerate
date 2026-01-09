/**
 * API 请求封装
 */

const API_BASE_URL = 'http://localhost:5000/api';

class DocumentAPI {
    // 文档管理
    static async getDocuments() {
        const response = await fetch(`${API_BASE_URL}/documents`);
        return response.json();
    }

    static async createDocument(title, description) {
        const response = await fetch(`${API_BASE_URL}/documents`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, description })
        });
        return response.json();
    }

    static async getDocument(documentId) {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`);
        return response.json();
    }

    static async updateDocument(documentId, data) {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return response.json();
    }

    static async deleteDocument(documentId) {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`, {
            method: 'DELETE'
        });
        return response.json();
    }

    // 章节管理
    static async getChapters(documentId) {
        const response = await fetch(`${API_BASE_URL}/chapters?document_id=${documentId}`);
        return response.json();
    }

    static async createChapter(documentId, title, description, prompt) {
        const response = await fetch(`${API_BASE_URL}/chapters`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                document_id: documentId,
                title,
                user_description: description,
                chapter_prompt: prompt
            })
        });
        return response.json();
    }

    static async updateChapter(chapterId, data) {
        const response = await fetch(`${API_BASE_URL}/chapters/${chapterId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return response.json();
    }

    static async deleteChapter(chapterId) {
        const response = await fetch(`${API_BASE_URL}/chapters/${chapterId}`, {
            method: 'DELETE'
        });
        return response.json();
    }

    static async reorderChapters(chapters) {
        const response = await fetch(`${API_BASE_URL}/chapters/reorder`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(chapters)
        });
        return response.json();
    }

    // 配置管理
    static async getConfig() {
        const response = await fetch(`${API_BASE_URL}/config`);
        return response.json();
    }

    static async saveConfig(config) {
        const response = await fetch(`${API_BASE_URL}/config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(config)
        });
        return response.json();
    }

    // 导出
    static getExportUrl(documentId) {
        return `${API_BASE_URL}/export/word/${documentId}`;
    }
}
