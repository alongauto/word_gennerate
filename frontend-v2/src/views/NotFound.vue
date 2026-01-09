<template>
  <div class="min-h-screen flex items-center justify-center">
    <div class="text-center">
      <h1 class="text-6xl font-bold text-primary mb-4">404</h1>
      <h2 class="text-2xl font-semibold text-text-primary mb-2">页面未找到</h2>
      <p class="text-text-secondary mb-8">抱歉,您访问的页面不存在</p>
      <Button variant="primary" @click="$router.push('/')">
        返回首页
      </Button>
    </div>
  </div>
</template>

<script setup lang="ts">
import Button from '../components/ui/Button.vue'
</script>
