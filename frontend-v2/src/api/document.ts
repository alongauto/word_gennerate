import apiClient from './client'
import type { Document } from '../stores/document'

export const documentApi = {
  // 获取所有文档
  getAll: () => apiClient.get<Document[]>('/documents'),

  // 获取单个文档
  getById: (id: number) => apiClient.get<Document>(`/documents/${id}`),

  // 创建文档
  create: (data: { title: string; description: string }) =>
    apiClient.post<Document>('/documents', data),

  // 更新文档
  update: (id: number, data: Partial<Document>) =>
    apiClient.put<Document>(`/documents/${id}`, data),

  // 删除文档
  delete: (id: number) => apiClient.delete(`/documents/${id}`),

  // 导出文档
  export: (id: number) => {
    window.location.href = `/api/documents/${id}/export`
  }
}

export interface Chapter {
  id: number
  document_id: number
  title: string
  user_description: string
  chapter_prompt: string
  generated_content: string
  edited_content: string
  order: number
  status: 'pending' | 'generating' | 'completed' | 'failed'
  created_at: string
  updated_at: string
}

export const chapterApi = {
  // 获取文档的所有章节
  getByDocumentId: (documentId: number) =>
    apiClient.get<Chapter[]>(`/chapters/document/${documentId}`),

  // 获取单个章节
  getById: (id: number) => apiClient.get<Chapter>(`/chapters/${id}`),

  // 创建章节
  create: (data: {
    document_id: number
    title: string
    user_description?: string
    chapter_prompt: string
  }) => apiClient.post<Chapter>('/chapters', data),

  // 更新章节
  update: (id: number, data: Partial<Chapter>) =>
    apiClient.put<Chapter>(`/chapters/${id}`, data),

  // 删除章节
  delete: (id: number) => apiClient.delete(`/chapters/${id}`),

  // 生成章节内容 (流式)
  generateStream: (
    chapterId: number,
    mode: 'single' | 'subsequent',
    subsequent: boolean = false
  ) => {
    const url = `/api/stream/generate/${chapterId}?mode=${mode}&subsequent=${subsequent}`
    return new EventSource(url)
  }
}
