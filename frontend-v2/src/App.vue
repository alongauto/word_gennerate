<script setup lang="ts">
import { onMounted } from 'vue'
import { useUIStore } from './stores/ui'
import Sidebar from './components/layout/Sidebar.vue'
import Toast from './components/ui/Toast.vue'

const uiStore = useUIStore()

onMounted(() => {
  uiStore.init()
})
</script>

<template>
  <div id="app" class="min-h-screen bg-bg-primary">
    <Sidebar />

    <main
      :class="[
        'transition-all duration-300',
        uiStore.sidebarCollapsed ? 'ml-16' : 'ml-64'
      ]"
    >
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- Global Toast Notifications -->
    <Toast />
  </div>
</template>

<style>
/* Global Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
