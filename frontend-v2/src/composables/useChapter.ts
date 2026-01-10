import { ref } from 'vue'
import type { Chapter } from '../api/document'

export interface ChapterStore {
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

export const useChapterStore = () => {
  const chapters = ref<Chapter[]>([])
  const currentChapter = ref<Chapter | null>(null)
  const loading = ref(false)

  async function fetchChaptersByDocument(documentId: number) {
    loading.value = true
    try {
      const response = await fetch(`/api/chapters/document/${documentId}`)
      if (!response.ok) throw new Error('Failed to fetch chapters')
      chapters.value = await response.json()
      return chapters.value
    } finally {
      loading.value = false
    }
  }

  async function createChapter(data: {
    document_id: number
    title: string
    user_description?: string
    chapter_prompt: string
  }) {
    const response = await fetch('/api/chapters', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    })
    if (!response.ok) throw new Error('Failed to create chapter')
    const newChapter = await response.json()
    chapters.value.push(newChapter)
    return newChapter
  }

  async function updateChapter(id: number, data: Partial<Chapter>) {
    const response = await fetch(`/api/chapters/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    })
    if (!response.ok) throw new Error('Failed to update chapter')
    const updated = await response.json()

    const index = chapters.value.findIndex(c => c.id === id)
    if (index > -1) {
      chapters.value[index] = updated
    }

    return updated
  }

  async function deleteChapter(id: number) {
    const response = await fetch(`/api/chapters/${id}`, {
      method: 'DELETE'
    })
    if (!response.ok) throw new Error('Failed to delete chapter')

    const index = chapters.value.findIndex(c => c.id === id)
    if (index > -1) {
      chapters.value.splice(index, 1)
    }
  }

  function setCurrentChapter(chapter: Chapter | null) {
    currentChapter.value = chapter
  }

  return {
    chapters,
    currentChapter,
    loading,
    fetchChaptersByDocument,
    createChapter,
    updateChapter,
    deleteChapter,
    setCurrentChapter
  }
}
