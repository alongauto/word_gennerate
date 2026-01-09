import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUIStore = defineStore('ui', () => {
  const sidebarCollapsed = ref(false)
  const theme = ref<'dark' | 'light'>('dark')
  const viewMode = ref<'grid' | 'list'>('grid')

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  function toggleTheme() {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
    // 保存到 localStorage
    localStorage.setItem('theme', theme.value)
  }

  function setViewMode(mode: 'grid' | 'list') {
    viewMode.value = mode
    localStorage.setItem('viewMode', mode)
  }

  // 初始化时从 localStorage 读取
  function init() {
    const savedTheme = localStorage.getItem('theme')
    if (savedTheme === 'light' || savedTheme === 'dark') {
      theme.value = savedTheme
    }

    const savedViewMode = localStorage.getItem('viewMode')
    if (savedViewMode === 'grid' || savedViewMode === 'list') {
      viewMode.value = savedViewMode
    }
  }

  return {
    sidebarCollapsed,
    theme,
    viewMode,
    toggleSidebar,
    toggleTheme,
    setViewMode,
    init
  }
})
