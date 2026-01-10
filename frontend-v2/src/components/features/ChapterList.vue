<template>
  <div class="h-full flex flex-col bg-bg-secondary border-r border-border-primary">
    <!-- Header -->
    <div class="p-4 border-b border-border-primary">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-semibold text-text-primary">章节列表</h3>
        <button
          @click="$emit('add')"
          class="p-2 text-primary hover:bg-bg-tertiary rounded-lg transition-colors"
          title="添加章节"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
        </button>
      </div>

      <div class="text-xs text-text-tertiary">
        {{ chapters.length }} 个章节
        <span v-if="generatingCount > 0" class="text-blue-400 ml-2">
          • {{ generatingCount }} 个生成中
        </span>
      </div>
    </div>

    <!-- Chapter List -->
    <div class="flex-1 overflow-y-auto p-4 space-y-3">
      <div
        v-for="chapter in chapters"
        :key="chapter.id"
        :class="[
          'group relative p-4 rounded-lg border transition-all cursor-pointer',
          currentChapter?.id === chapter.id
            ? 'bg-bg-tertiary border-primary shadow-lg shadow-primary/20'
            : 'bg-bg-primary border-border-primary hover:border-border-secondary hover:bg-bg-tertiary/50'
        ]"
        @click="$emit('select', chapter)"
      >
        <!-- Drag Handle -->
        <div class="absolute left-2 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 transition-opacity">
          <svg class="w-4 h-4 text-text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 8h16M4 16h16" />
          </svg>
        </div>

        <!-- Content -->
        <div class="ml-4">
          <div class="flex items-start justify-between mb-2">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-1">
                <span class="text-xs font-mono text-text-tertiary">
                  #{{ props.chapters.indexOf(chapter) + 1 }}
                </span>
                <h4 class="text-sm font-semibold text-text-primary truncate">
                  {{ chapter.title }}
                </h4>
              </div>
              <p v-if="chapter.user_description" class="text-xs text-text-tertiary line-clamp-2">
                {{ chapter.user_description }}
              </p>
            </div>

            <!-- Status Badge -->
            <span :class="['ml-2 px-2 py-0.5 text-xs rounded-full whitespace-nowrap flex items-center gap-1', statusStyles[chapter.status]]">
              <span v-if="chapter.status === 'generating'" class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-pulse"></span>
              {{ statusText[chapter.status] }}
            </span>
          </div>

          <!-- Progress Bar for Generating -->
          <div v-if="chapter.status === 'generating'" class="mt-2 space-y-1">
            <div class="h-1.5 bg-bg-secondary rounded-full overflow-hidden">
              <div
                class="h-full bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 transition-all duration-300"
                :style="{ width: `${getChapterProgress(chapter.id)}%` }"
              ></div>
            </div>
            <div v-if="getChapterStats(chapter.id)" class="flex items-center gap-3 text-xs text-text-tertiary">
              <span>{{ getChapterStats(chapter.id)?.totalTokens || 0 }} tokens</span>
              <span>{{ Math.round(getChapterStats(chapter.id)?.tokensPerSecond || 0) }} t/s</span>
            </div>
          </div>

          <!-- Actions -->
          <div class="mt-3 flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <button
              v-if="chapter.status === 'pending' || chapter.status === 'failed'"
              @click.stop="$emit('generate', chapter.id)"
              class="px-2 py-1 text-xs bg-primary hover:bg-primary-hover text-white rounded transition-colors"
            >
              生成
            </button>
            <button
              v-if="chapter.status === 'generating'"
              @click.stop="$emit('cancel', chapter.id)"
              class="px-2 py-1 text-xs bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded transition-colors"
            >
              取消
            </button>
            <button
              v-if="chapter.status === 'completed'"
              @click.stop="$emit('regenerate', chapter.id)"
              class="px-2 py-1 text-xs bg-bg-secondary hover:bg-bg-tertiary text-text-secondary rounded transition-colors"
            >
              重新生成
            </button>
            <button
              v-if="chapter.status !== 'generating'"
              @click.stop="$emit('edit', chapter)"
              class="px-2 py-1 text-xs bg-bg-secondary hover:bg-bg-tertiary text-text-secondary rounded transition-colors"
            >
              编辑
            </button>
            <button
              v-if="chapter.status !== 'generating'"
              @click.stop="$emit('delete', chapter.id)"
              class="px-2 py-1 text-xs bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded transition-colors"
            >
              删除
            </button>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="chapters.length === 0" class="text-center py-12">
        <svg class="w-12 h-12 mx-auto mb-3 text-text-tertiary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <p class="text-sm text-text-secondary">还没有章节</p>
        <button
          @click="$emit('add')"
          class="mt-3 text-sm text-primary hover:underline"
        >
          添加第一个章节
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Chapter } from '../../api/document'
import type { GenerationStats } from '../../composables/useAIGeneration'

interface Props {
  chapters: Chapter[]
  currentChapter: Chapter | null
  getProgress?: (chapterId: number) => { progress: number } | undefined
  getStats?: (chapterId: number) => GenerationStats | null
}

const props = defineProps<Props>()

defineEmits<{
  add: []
  select: [chapter: Chapter]
  edit: [chapter: Chapter]
  delete: [id: number]
  generate: [id: number]
  regenerate: [id: number]
  cancel: [id: number]
}>()

const generatingCount = computed(() => {
  return props.chapters.filter(c => c.status === 'generating').length
})

function getChapterProgress(chapterId: number): number {
  if (!props.getProgress) return 0
  const progress = props.getProgress(chapterId)
  return progress?.progress || 0
}

function getChapterStats(chapterId: number): GenerationStats | null {
  if (!props.getStats) return null
  return props.getStats(chapterId)
}

const statusStyles = {
  pending: 'bg-gray-500/20 text-gray-400',
  generating: 'bg-blue-500/20 text-blue-400',
  completed: 'bg-green-500/20 text-green-400',
  failed: 'bg-red-500/20 text-red-400'
}

const statusText = {
  pending: '待生成',
  generating: '生成中',
  completed: '已完成',
  failed: '失败'
}
</script>
