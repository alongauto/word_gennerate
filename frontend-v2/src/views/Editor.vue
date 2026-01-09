<template>
  <div class="min-h-screen pt-16">
    <Header title="编辑文档">
      <template #right>
        <Button variant="ghost" @click="handleBack">
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          返回
        </Button>
        <Button variant="primary" @click="handleExport">
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          导出
        </Button>
      </template>
    </Header>

    <div class="p-8">
      <div v-if="loading" class="text-center py-20">
        <div class="inline-block w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin"></div>
        <p class="mt-4 text-text-secondary">加载中...</p>
      </div>

      <div v-else-if="error" class="text-center py-20">
        <p class="text-red-400">{{ error }}</p>
      </div>

      <div v-else class="max-w-4xl mx-auto">
        <Card>
          <h2 class="text-2xl font-bold mb-2">{{ document?.title }}</h2>
          <p class="text-text-secondary mb-6">{{ document?.description }}</p>

          <div class="space-y-4">
            <p class="text-text-tertiary">编辑器界面 - 待在阶段二实现</p>
            <p class="text-sm text-text-disabled">
              章节数: {{ document?.total_chapters }}<br>
              已完成: {{ document?.completed_chapters }}<br>
              状态: {{ document?.status }}
            </p>
          </div>
        </Card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDocumentStore } from '../stores/document'
import Header from '../components/layout/Header.vue'
import Button from '../components/ui/Button.vue'
import Card from '../components/ui/Card.vue'

const route = useRoute()
const router = useRouter()
const documentStore = useDocumentStore()

const loading = ref(true)
const error = ref<string | null>(null)

const document = ref(documentStore.currentDocument)

function handleBack() {
  router.push('/')
}

function handleExport() {
  if (document.value) {
    window.location.href = `/api/documents/${document.value.id}/export`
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
    document.value = await documentStore.fetchDocument(id)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  } finally {
    loading.value = false
  }
})
</script>
