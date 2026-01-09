<template>
  <div
    class="group relative rounded-xl bg-bg-secondary/50 backdrop-blur-sm border border-border-primary
           hover:border-border-secondary hover:shadow-lg hover:shadow-indigo-500/10
           transition-all duration-300 cursor-pointer overflow-hidden"
    @click="$emit('edit', document.id)"
  >
    <!-- Background Gradient -->
    <div class="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity" />

    <!-- Content -->
    <div class="relative p-6">
      <!-- Header -->
      <div class="flex items-start justify-between mb-4">
        <div class="flex-1 min-w-0">
          <h3 class="text-lg font-semibold text-text-primary truncate mb-1">
            {{ document.title }}
          </h3>
          <p class="text-sm text-text-tertiary line-clamp-2">
            {{ document.description || '暂无描述' }}
          </p>
        </div>

        <!-- Status Indicator -->
        <div :class="statusColor" class="w-2 h-2 rounded-full ml-3 flex-shrink-0" />
      </div>

      <!-- Progress Bar -->
      <div v-if="document.total_chapters > 0" class="mb-4">
        <div class="flex items-center justify-between text-xs text-text-tertiary mb-1">
          <span>章节进度</span>
          <span>{{ document.completed_chapters }} / {{ document.total_chapters }}</span>
        </div>
        <div class="h-1.5 bg-bg-primary rounded-full overflow-hidden">
          <div
            class="h-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all duration-500"
            :style="{ width: `${progress}%` }"
          />
        </div>
      </div>

      <!-- Meta Info -->
      <div class="flex items-center justify-between text-xs text-text-disabled">
        <div class="flex items-center space-x-4">
          <span class="flex items-center">
            <svg class="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/>
              <path fill-rule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5z"/>
            </svg>
            {{ document.total_chapters }} 章
          </span>
          <span>{{ formatTimeAgo(document.updated_at) }}</span>
        </div>

        <!-- Quick Actions -->
        <div class="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <button
            @click.stop="$emit('export', document.id)"
            class="p-1.5 hover:bg-bg-primary rounded-lg transition-colors"
            title="导出"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
            </svg>
          </button>
          <button
            @click.stop="$emit('delete', document.id)"
            class="p-1.5 hover:bg-red-500/20 text-red-400 rounded-lg transition-colors"
            title="删除"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Document } from '../../stores/document'

interface Props {
  document: Document
}

const props = defineProps<Props>()

defineEmits<{
  edit: [id: number]
  delete: [id: number]
  export: [id: number]
}>()

const statusColor = computed(() => {
  const colors = {
    draft: 'bg-gray-500',
    generating: 'bg-blue-500 animate-pulse',
    completed: 'bg-green-500',
    failed: 'bg-red-500'
  }
  return colors[props.document.status] || colors.draft
})

const progress = computed(() => {
  return Math.round(
    (props.document.completed_chapters / props.document.total_chapters) * 100
  )
})

function formatTimeAgo(dateString: string) {
  const date = new Date(dateString)
  const now = new Date()
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (seconds < 60) return '刚刚'
  if (seconds < 3600) return `${Math.floor(seconds / 60)}分钟前`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}小时前`
  if (seconds < 604800) return `${Math.floor(seconds / 86400)}天前`
  return date.toLocaleDateString('zh-CN')
}
</script>
