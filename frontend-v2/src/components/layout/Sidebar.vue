<template>
  <aside
    :class="[
      'fixed left-0 top-0 h-screen bg-bg-secondary border-r border-border-primary transition-all duration-300 z-40',
      collapsed ? 'w-16' : 'w-64'
    ]"
  >
    <!-- Logo -->
    <div class="h-16 flex items-center px-4 border-b border-border-primary">
      <div class="flex items-center space-x-3">
        <div class="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-500 rounded-lg flex items-center justify-center">
          <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <span v-if="!collapsed" class="text-lg font-semibold text-text-primary">Word AI</span>
      </div>
    </div>

    <!-- Navigation -->
    <nav class="p-4 space-y-2">
      <router-link
        v-for="item in navItems"
        :key="item.name"
        :to="item.path"
        :class="[
          'flex items-center space-x-3 px-3 py-2.5 rounded-lg transition-all duration-200',
          'hover:bg-bg-tertiary',
          isActive(item.path) ? 'bg-bg-tertiary text-primary' : 'text-text-secondary'
        ]"
      >
        <component :is="item.icon" class="w-5 h-5 flex-shrink-0" />
        <span v-if="!collapsed" class="text-sm font-medium">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Recent Documents -->
    <div v-if="!collapsed && recentDocuments.length > 0" class="px-4 mt-8">
      <h3 class="text-xs font-semibold text-text-tertiary uppercase mb-3">最近文档</h3>
      <div class="space-y-1">
        <router-link
          v-for="doc in recentDocuments"
          :key="doc.id"
          :to="`/editor/${doc.id}`"
          class="block px-3 py-2 rounded-lg text-sm text-text-secondary hover:bg-bg-tertiary hover:text-text-primary transition-all"
        >
          <div class="truncate">{{ doc.title }}</div>
        </router-link>
      </div>
    </div>

    <!-- Toggle Button -->
    <button
      @click="toggleCollapsed"
      class="absolute -right-3 top-20 w-6 h-6 bg-bg-secondary border border-border-primary rounded-full flex items-center justify-center hover:bg-bg-tertiary transition-colors"
    >
      <svg
        :class="['w-3 h-3 text-text-secondary transition-transform', collapsed && 'rotate-180']"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
      </svg>
    </button>
  </aside>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUIStore } from '../stores/ui'
import { useDocumentStore } from '../stores/document'

const route = useRoute()
const uiStore = useUIStore()
const documentStore = useDocumentStore()

const collapsed = computed(() => uiStore.sidebarCollapsed)
const recentDocuments = computed(() => documentStore.recentDocuments)

const navItems = [
  {
    name: 'home',
    path: '/',
    label: '我的文档',
    icon: 'HomeIcon'
  },
  {
    name: 'config',
    path: '/config',
    label: '系统配置',
    icon: 'SettingsIcon'
  }
]

function toggleCollapsed() {
  uiStore.toggleSidebar()
}

function isActive(path: string) {
  if (path === '/') {
    return route.path === '/'
  }
  return route.path.startsWith(path)
}

// Icon Components
const HomeIcon = {
  template: `
    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
    </svg>
  `
}

const SettingsIcon = {
  template: `
    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
    </svg>
  `
}
</script>
