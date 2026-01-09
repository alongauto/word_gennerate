import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface Document {
  id: number
  title: string
  description: string
  total_chapters: number
  completed_chapters: number
  status: 'draft' | 'generating' | 'completed' | 'failed'
  created_at: string
  updated_at: string
}

export const useDocumentStore = defineStore('document', () => {
  const documents = ref<Document[]>([])
  const currentDocument = ref<Document | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const sortedDocuments = computed(() => {
    return [...documents.value].sort((a, b) =>
      new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
    )
  })

  const recentDocuments = computed(() => {
    return sortedDocuments.value.slice(0, 5)
  })

  async function fetchDocuments() {
    loading.value = true
    error.value = null
    try {
      const response = await fetch('/api/documents')
      if (!response.ok) throw new Error('获取文档列表失败')
      documents.value = await response.json()
    } catch (e) {
      error.value = e instanceof Error ? e.message : '未知错误'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function fetchDocument(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await fetch(`/api/documents/${id}`)
      if (!response.ok) throw new Error('获取文档失败')
      currentDocument.value = await response.json()
      return currentDocument.value
    } catch (e) {
      error.value = e instanceof Error ? e.message : '未知错误'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function createDocument(data: { title: string; description: string }) {
    loading.value = true
    error.value = null
    try {
      const response = await fetch('/api/documents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      })
      if (!response.ok) throw new Error('创建文档失败')
      const newDoc = await response.json()
      documents.value.unshift(newDoc)
      return newDoc
    } catch (e) {
      error.value = e instanceof Error ? e.message : '未知错误'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function deleteDocument(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await fetch(`/api/documents/${id}`, {
        method: 'DELETE'
      })
      if (!response.ok) throw new Error('删除文档失败')
      documents.value = documents.value.filter(d => d.id !== id)
    } catch (e) {
      error.value = e instanceof Error ? e.message : '未知错误'
      throw e
    } finally {
      loading.value = false
    }
  }

  return {
    documents,
    currentDocument,
    loading,
    error,
    sortedDocuments,
    recentDocuments,
    fetchDocuments,
    fetchDocument,
    createDocument,
    deleteDocument
  }
})
