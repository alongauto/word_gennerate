<template>
  <header class="fixed top-0 right-0 h-16 bg-bg-secondary/80 backdrop-blur-sm border-b border-border-primary z-30"
    :style="{ left: sidebarCollapsed ? '4rem' : '16rem' }"
  >
    <div class="h-full px-6 flex items-center justify-between">
      <!-- Left Side -->
      <div class="flex items-center space-x-4">
        <slot name="left">
          <h1 class="text-xl font-semibold text-text-primary">{{ title }}</h1>
        </slot>
      </div>

      <!-- Right Side -->
      <div class="flex items-center space-x-3">
        <slot name="right">
          <!-- Search Button -->
          <button
            class="p-2 text-text-secondary hover:text-text-primary hover:bg-bg-tertiary rounded-lg transition-all"
            title="搜索"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </button>

          <!-- Theme Toggle -->
          <button
            @click="toggleTheme"
            class="p-2 text-text-secondary hover:text-text-primary hover:bg-bg-tertiary rounded-lg transition-all"
            :title="theme === 'dark' ? '切换到亮色' : '切换到暗色'"
          >
            <svg v-if="theme === 'dark'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
            </svg>
            <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
            </svg>
          </button>

          <!-- Notifications -->
          <button
            class="relative p-2 text-text-secondary hover:text-text-primary hover:bg-bg-tertiary rounded-lg transition-all"
            title="通知"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
            <span class="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
          </button>
        </slot>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useUIStore } from '../stores/ui'

interface Props {
  title?: string
}

defineProps<Props>()

const uiStore = useUIStore()

const sidebarCollapsed = computed(() => uiStore.sidebarCollapsed)
const theme = computed(() => uiStore.theme)

function toggleTheme() {
  uiStore.toggleTheme()
}
</script>
