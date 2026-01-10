<template>
  <div class="min-h-screen pt-16">
    <Header title="我的文档">
      <template #right>
        <!-- View Mode Toggle -->
        <div class="flex items-center space-x-1 bg-bg-tertiary rounded-lg p-1 mr-3">
          <button
            :class="[
              'p-2 rounded transition-all',
              viewMode === 'grid' ? 'bg-bg-primary text-primary' : 'text-text-secondary hover:text-text-primary'
            ]"
            @click="setViewMode('grid')"
            title="网格视图"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
            </svg>
          </button>
          <button
            :class="[
              'p-2 rounded transition-all',
              viewMode === 'list' ? 'bg-bg-primary text-primary' : 'text-text-secondary hover:text-text-primary'
            ]"
            @click="setViewMode('list')"
            title="列表视图"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
        </div>

        <!-- New Document Button -->
        <Button variant="primary" @click="showCreateModal = true">
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
          新建文档
        </Button>
      </template>
    </Header>

    <div class="p-8">
      <!-- Filter Tabs -->
      <div class="flex items-center space-x-4 mb-6">
        <button
          v-for="filter in filters"
          :key="filter.value"
          :class="[
            'px-4 py-2 rounded-lg text-sm font-medium transition-all',
            currentFilter === filter.value
              ? 'bg-bg-tertiary text-primary'
              : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary/50'
          ]"
          @click="currentFilter = filter.value"
        >
          {{ filter.label }}
        </button>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="grid grid-cols-3 gap-6">
        <div v-for="i in 6" :key="i" class="skeleton-card h-48 bg-bg-secondary rounded-xl animate-pulse" />
      </div>

      <!-- Empty State -->
      <div v-else-if="documents.length === 0" class="text-center py-20">
        <div class="w-20 h-20 mx-auto mb-4 bg-bg-tertiary rounded-full flex items-center justify-center">
          <svg class="w-10 h-10 text-text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <h3 class="text-xl font-semibold text-text-primary mb-2">还没有文档</h3>
        <p class="text-text-secondary mb-6">创建您的第一个AI文档吧!</p>
        <Button variant="primary" @click="showCreateModal = true">
          创建文档
        </Button>
      </div>

      <!-- Document Grid -->
      <div v-else :class="viewMode === 'grid' ? 'grid grid-cols-3 gap-6' : 'space-y-4'">
        <DocumentCard
          v-for="doc in filteredDocuments"
          :key="doc.id"
          :document="doc"
          @edit="handleEdit"
          @delete="handleDelete"
          @export="handleExport"
        />
      </div>
    </div>

    <!-- Create Document Modal -->
    <Modal
      v-model="showCreateModal"
      title="新建文档"
      size="md"
    >
      <form @submit.prevent="handleCreate" class="space-y-4">
        <Input
          v-model="formData.title"
          label="文档标题"
          placeholder="例如: 智能办公系统需求文档"
          required
          :max-length="100"
        />

        <Input
          v-model="formData.description"
          type="textarea"
          label="文档描述"
          placeholder="简要描述文档内容..."
          :rows="4"
          :max-length="500"
        />
      </form>

      <template #footer>
        <Button variant="ghost" @click="showCreateModal = false">
          取消
        </Button>
        <Button
          variant="primary"
          :loading="creating"
          @click="handleCreate"
        >
          创建
        </Button>
      </template>
    </Modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDocumentStore } from '../stores/document'
import { useUIStore } from '../stores/ui'
import { useToast } from '../composables/useToast'
import Header from '../components/layout/Header.vue'
import Button from '../components/ui/Button.vue'
import Modal from '../components/ui/Modal.vue'
import Input from '../components/ui/Input.vue'
import DocumentCard from '../components/features/DocumentCard.vue'

const router = useRouter()
const documentStore = useDocumentStore()
const uiStore = useUIStore()
const { success, error } = useToast()

const loading = ref(true)
const showCreateModal = ref(false)
const creating = ref(false)
const currentFilter = ref('all')

const formData = ref({
  title: '',
  description: ''
})

const viewMode = computed(() => uiStore.viewMode)
const documents = computed(() => documentStore.sortedDocuments)

const filters = [
  { label: '全部', value: 'all' },
  { label: '最近', value: 'recent' },
  { label: '进行中', value: 'generating' },
  { label: '已完成', value: 'completed' }
]

const filteredDocuments = computed(() => {
  if (currentFilter.value === 'all') return documents.value
  if (currentFilter.value === 'recent') return documents.value.slice(0, 10)
  return documents.value.filter(d => d.status === currentFilter.value)
})

function setViewMode(mode: 'grid' | 'list') {
  uiStore.setViewMode(mode)
}

function handleEdit(id: number) {
  router.push(`/editor/${id}`)
}

async function handleDelete(id: number) {
  if (confirm('确定要删除这个文档吗?')) {
    try {
      await documentStore.deleteDocument(id)
      success('文档删除成功')
    } catch (e) {
      error('文档删除失败')
    }
  }
}

function handleExport(id: number) {
  window.location.href = `/api/documents/${id}/export`
}

async function handleCreate() {
  if (!formData.value.title.trim()) {
    error('请输入文档标题')
    return
  }

  creating.value = true
  try {
    const newDoc = await documentStore.createDocument({
      title: formData.value.title,
      description: formData.value.description
    })

    success('文档创建成功')
    showCreateModal.value = false

    // 重置表单
    formData.value = {
      title: '',
      description: ''
    }

    // 跳转到编辑页面
    router.push(`/editor/${newDoc.id}`)
  } catch (e) {
    error('文档创建失败')
  } finally {
    creating.value = false
  }
}

onMounted(async () => {
  try {
    await documentStore.fetchDocuments()
  } finally {
    loading.value = false
  }
})
</script>
