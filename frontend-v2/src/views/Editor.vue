<template>
  <div class="min-h-screen">
    <Header :title="document?.title || '编辑文档'">
      <template #right>
        <Button variant="ghost" @click="handleBack">
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          返回
        </Button>
        <Button variant="primary" @click="handleExport" :disabled="!document">
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          导出
        </Button>
      </template>
    </Header>

    <!-- Loading State -->
    <div v-if="loading" class="flex items-center justify-center h-[calc(100vh-4rem)] pt-16">
      <div class="text-center">
        <div class="inline-block w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin mb-4"></div>
        <p class="text-text-secondary">加载中...</p>
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="flex items-center justify-center h-[calc(100vh-4rem)] pt-16">
      <div class="text-center">
        <p class="text-red-400 mb-4">{{ error }}</p>
        <Button variant="primary" @click="handleBack">返回首页</Button>
      </div>
    </div>

    <!-- Three Column Layout -->
    <div v-else class="h-[calc(100vh-4rem)] pt-16 flex">
      <!-- Left: Chapter List -->
      <div class="w-80 flex-shrink-0">
        <ChapterList
          :chapters="chapters"
          :current-chapter="currentChapter"
          :get-progress="getProgress"
          :get-stats="getStats"
          @add="showAddChapterModal = true"
          @select="handleSelectChapter"
          @edit="handleEditChapter"
          @delete="handleDeleteChapter"
          @generate="handleGenerateChapter"
          @regenerate="handleRegenerateChapter"
          @cancel="handleCancelGeneration"
        />
      </div>

      <!-- Middle: Editor/Preview -->
      <div class="flex-1 flex flex-col bg-bg-primary">
        <div v-if="currentChapter" class="h-full flex flex-col">
          <!-- Editor Header -->
          <div class="px-6 py-4 border-b border-border-primary">
            <h2 class="text-xl font-semibold text-text-primary mb-1">
              {{ currentChapter.title }}
            </h2>
            <p v-if="currentChapter.user_description" class="text-sm text-text-secondary">
              {{ currentChapter.user_description }}
            </p>
          </div>

          <!-- Content Area -->
          <div class="flex-1 overflow-y-auto p-6">
            <div class="max-w-4xl mx-auto">
              <!-- Generating State with Real-time Content -->
              <div v-if="isGenerating(currentChapter.id)" class="space-y-4">
                <!-- Generation Progress Banner -->
                <div class="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
                  <div class="flex items-center justify-between mb-3">
                    <div class="flex items-center gap-3">
                      <div class="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
                      <span class="text-sm font-medium text-blue-400">AI正在生成内容...</span>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      @click="cancelGeneration(currentChapter.id)"
                      class="text-red-400 hover:text-red-300"
                    >
                      取消生成
                    </Button>
                  </div>

                  <!-- Progress Info -->
                  <div v-if="generationStats" class="flex items-center gap-6 text-xs text-text-tertiary">
                    <span>已生成: {{ streamingContent.length }} 字符</span>
                    <span>速度: {{ Math.round(generationStats.tokensPerSecond) }} tokens/s</span>
                    <span>用时: {{ Math.round(generationStats.elapsedTime / 1000) }}s</span>
                  </div>
                </div>

                <!-- Real-time Streaming Content -->
                <div class="prose prose-invert max-w-none">
                  <div
                    class="markdown-body p-6 bg-bg-secondary rounded-lg border border-blue-500/30 relative"
                  >
                    <div v-html="renderMarkdown(streamingContent)"></div>
                    <!-- Blinking cursor -->
                    <span class="inline-block w-2 h-5 bg-blue-400 animate-pulse ml-1"></span>
                  </div>
                </div>
              </div>

              <!-- Generated Content (Not Generating) -->
              <div v-else-if="displayContent" class="prose prose-invert max-w-none">
                <div
                  class="markdown-body p-6 bg-bg-secondary rounded-lg border border-border-primary"
                  v-html="renderMarkdown(displayContent)"
                ></div>
              </div>

              <!-- Empty State -->
              <div v-else class="text-center py-20">
                <svg class="w-16 h-16 mx-auto mb-4 text-text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <h3 class="text-lg font-semibold text-text-primary mb-2">章节内容为空</h3>
                <p class="text-text-secondary mb-6">使用AI生成内容或手动编辑</p>
                <Button
                  variant="primary"
                  @click="handleGenerateChapter(currentChapter.id)"
                  :disabled="currentChapter.status === 'generating'"
                >
                  {{ currentChapter.status === 'generating' ? 'AI生成中...' : 'AI生成内容' }}
                </Button>
              </div>
            </div>
          </div>

          <!-- Footer Actions -->
          <div class="px-6 py-4 border-t border-border-primary bg-bg-secondary/50">
            <div class="flex items-center justify-between">
              <div class="text-sm text-text-tertiary">
                字数: {{ contentLength }} | 最后更新: {{ formatTime(currentChapter.updated_at) }}
              </div>
              <div class="flex items-center gap-2">
                <Button variant="ghost" size="sm">
                  <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                  </svg>
                  编辑
                </Button>
              </div>
            </div>
          </div>
        </div>

        <!-- No Chapter Selected -->
        <div v-else class="flex items-center justify-center h-full">
          <div class="text-center">
            <svg class="w-20 h-20 mx-auto mb-4 text-text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <h3 class="text-xl font-semibold text-text-primary mb-2">选择或创建章节</h3>
            <p class="text-text-secondary mb-6">从左侧列表选择章节开始编辑</p>
            <Button variant="primary" @click="showAddChapterModal = true">
              创建第一个章节
            </Button>
          </div>
        </div>
      </div>

      <!-- Right: AI Assistant (Placeholder) -->
      <div class="w-80 flex-shrink-0 bg-bg-secondary border-l border-border-primary p-4">
        <h3 class="text-lg font-semibold text-text-primary mb-4">AI 助手</h3>
        <div class="text-sm text-text-secondary">
          <p>AI助手功能待实现</p>
          <ul class="mt-4 space-y-2">
            <li>• 生成设置</li>
            <li>• Prompt模板</li>
            <li>• 历史版本</li>
            <li>• 优化建议</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- Add Chapter Modal -->
    <Modal
      v-model="showAddChapterModal"
      title="添加章节"
      size="md"
    >
      <form @submit.prevent="handleAddChapter" class="space-y-4">
        <Input
          v-model="chapterFormData.title"
          label="章节标题"
          placeholder="例如: 第一章 系统概述"
          required
          :max-length="100"
        />

        <Input
          v-model="chapterFormData.user_description"
          type="textarea"
          label="章节描述"
          placeholder="简要描述章节内容..."
          :rows="3"
          :max-length="200"
        />

        <Input
          v-model="chapterFormData.chapter_prompt"
          type="textarea"
          label="AI生成提示词"
          placeholder="告诉AI如何生成这一章节的内容..."
          :rows="4"
          :max-length="500"
        />
      </form>

      <template #footer>
        <Button variant="ghost" @click="showAddChapterModal = false">
          取消
        </Button>
        <Button
          variant="primary"
          :loading="addingChapter"
          @click="handleAddChapter"
        >
          添加
        </Button>
      </template>
    </Modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDocumentStore } from '../stores/document'
import { useChapterStore } from '../composables/useChapter'
import { useToast } from '../composables/useToast'
import { useAIGeneration } from '../composables/useAIGeneration'
import { marked } from 'marked'
import Header from '../components/layout/Header.vue'
import Button from '../components/ui/Button.vue'
import Modal from '../components/ui/Modal.vue'
import Input from '../components/ui/Input.vue'
import ChapterList from '../components/features/ChapterList.vue'

const route = useRoute()
const router = useRouter()
const documentStore = useDocumentStore()
const { success, error: showError } = useToast()

const loading = ref(true)
const error = ref<string | null>(null)
const document = ref(documentStore.currentDocument)
const showAddChapterModal = ref(false)
const addingChapter = ref(false)

const {
  chapters,
  currentChapter,
  fetchChaptersByDocument,
  createChapter,
  deleteChapter,
  setCurrentChapter,
  updateChapter
} = useChapterStore()

const {
  getProgress,
  isGenerating,
  getStats,
  startGeneration,
  cancelGeneration,
  clearAllProgress
} = useAIGeneration()

const chapterFormData = ref({
  title: '',
  user_description: '',
  chapter_prompt: ''
})

// Real-time streaming content for current chapter
const streamingContent = ref<string>('')

const contentLength = computed(() => {
  if (!currentChapter.value) return 0

  // Show streaming content length if generating
  if (isGenerating(currentChapter.value.id)) {
    return streamingContent.value.length
  }

  const content = currentChapter.value.edited_content || currentChapter.value.generated_content
  return content ? content.length : 0
})

// Get display content - streaming or saved
const displayContent = computed(() => {
  if (!currentChapter.value) return ''

  // Show real-time streaming content if generating
  if (isGenerating(currentChapter.value.id)) {
    return streamingContent.value
  }

  return currentChapter.value.edited_content || currentChapter.value.generated_content || ''
})

// Generation statistics
const generationStats = computed(() => {
  if (!currentChapter.value) return null
  return getStats(currentChapter.value.id)
})

// Watch for chapter changes and update streaming content
watch(currentChapter, (newChapter) => {
  if (newChapter && isGenerating(newChapter.id)) {
    const progress = getProgress(newChapter.id)
    streamingContent.value = progress?.content || ''
  } else {
    streamingContent.value = ''
  }
})

function renderMarkdown(content: string) {
  return marked(content || '')
}

function formatTime(dateString: string) {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

function handleBack() {
  router.push('/')
}

function handleExport() {
  if (document.value) {
    window.location.href = `/api/documents/${document.value.id}/export`
  }
}

function handleSelectChapter(chapter: any) {
  setCurrentChapter(chapter)
}

function handleEditChapter(chapter: any) {
  // TODO: Open editor modal
  setCurrentChapter(chapter)
}

async function handleDeleteChapter(id: number) {
  if (confirm('确定要删除这个章节吗?')) {
    try {
      await deleteChapter(id)
      success('章节删除成功')
      if (currentChapter.value?.id === id) {
        setCurrentChapter(null)
      }
    } catch (e) {
      showError('章节删除失败')
    }
  }
}

async function handleGenerateChapter(id: number) {
  const chapter = chapters.value.find(c => c.id === id)
  if (!chapter) {
    showError('章节不存在')
    return
  }

  // Update chapter status to generating
  try {
    await updateChapter(id, { status: 'generating' })
  } catch (e) {
    showError('更新章节状态失败')
    return
  }

  // Reset streaming content
  streamingContent.value = ''

  try {
    await startGeneration(
      id,
      // onUpdate callback - real-time content streaming
      (content) => {
        streamingContent.value = content
        // Update chapter progress
        updateChapter(id, { status: 'generating' }).catch(() => {})
      },
      // onComplete callback - save generated content
      async (content) => {
        try {
          await updateChapter(id, {
            generated_content: content,
            status: 'completed'
          })
          success('AI生成完成')
          streamingContent.value = ''

          // Refresh chapter to show saved content
          await fetchChaptersByDocument(document.value!.id)
        } catch (e) {
          showError('保存生成内容失败')
        }
      },
      // onError callback
      async (errorMsg) => {
        await updateChapter(id, { status: 'failed' }).catch(() => {})
        showError(`AI生成失败: ${errorMsg}`)
        streamingContent.value = ''
      }
    )
  } catch (e) {
    await updateChapter(id, { status: 'failed' }).catch(() => {})
    showError('AI生成失败')
    streamingContent.value = ''
  }
}

async function handleRegenerateChapter(id: number) {
  if (!confirm('确定要重新生成吗?原有内容将被替换。')) {
    return
  }

  // Clear existing content
  try {
    await updateChapter(id, {
      generated_content: '',
      status: 'pending'
    })
  } catch (e) {
    showError('重置章节失败')
    return
  }

  // Trigger generation
  await handleGenerateChapter(id)
}

async function handleCancelGeneration(id: number) {
  cancelGeneration(id)

  try {
    await updateChapter(id, { status: 'pending' })
    success('已取消生成')
    streamingContent.value = ''
  } catch (e) {
    showError('更新状态失败')
  }
}

async function handleAddChapter() {
  if (!chapterFormData.value.title.trim()) {
    showError('请输入章节标题')
    return
  }

  if (!document.value) return

  addingChapter.value = true
  try {
    const newChapter = await createChapter({
      document_id: document.value.id,
      title: chapterFormData.value.title,
      user_description: chapterFormData.value.user_description,
      chapter_prompt: chapterFormData.value.chapter_prompt
    })

    success('章节添加成功')
    showAddChapterModal.value = false

    // Reset form
    chapterFormData.value = {
      title: '',
      user_description: '',
      chapter_prompt: ''
    }

    // Select new chapter
    setCurrentChapter(newChapter)
  } catch (e) {
    showError('章节添加失败')
  } finally {
    addingChapter.value = false
  }
}

onMounted(async () => {
  const id = Number(route.params.id)
  if (!id) {
    error.value = '无效的文档ID'
    loading.value = false
    return
  }

  try {
    // Load document
    document.value = await documentStore.fetchDocument(id)

    // Load chapters
    await fetchChaptersByDocument(id)

    // Select first chapter if exists
    if (chapters.value.length > 0) {
      const firstChapter = chapters.value[0]
      if (firstChapter) {
        setCurrentChapter(firstChapter)
      }
    }
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  } finally {
    loading.value = false
  }
})

// Cleanup on unmount
onUnmounted(() => {
  clearAllProgress()
})
</script>

<style>
/* Markdown styling */
.markdown-body {
  color: var(--text-primary);
}

.markdown-body h1,
.markdown-body h2,
.markdown-body h3 {
  color: var(--text-primary);
  margin-top: 1.5em;
  margin-bottom: 0.5em;
}

.markdown-body p {
  margin-bottom: 1em;
  line-height: 1.7;
}

.markdown-body ul,
.markdown-body ol {
  margin-bottom: 1em;
  padding-left: 2em;
}

.markdown-body table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 1em;
}

.markdown-body th,
.markdown-body td {
  border: 1px solid var(--border-primary);
  padding: 0.5em;
}

.markdown-body code {
  background: var(--bg-tertiary);
  padding: 0.2em 0.4em;
  border-radius: 3px;
  font-size: 0.9em;
}
</style>
