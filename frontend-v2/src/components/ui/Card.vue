<template>
  <div :class="cardClasses">
    <!-- Background Gradient (shown on hover) -->
    <div class="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity" />

    <!-- Content -->
    <div class="relative">
      <!-- Header -->
      <div v-if="$slots.header || title" class="flex items-start justify-between mb-4">
        <div class="flex-1 min-w-0">
          <slot name="header">
            <h3 v-if="title" class="text-lg font-semibold text-text-primary truncate">
              {{ title }}
            </h3>
          </slot>
        </div>
        <div v-if="$slots.actions" class="ml-3 flex items-center space-x-2">
          <slot name="actions" />
        </div>
      </div>

      <!-- Body -->
      <div :class="['card-body', bodyClass]">
        <slot />
      </div>

      <!-- Footer -->
      <div v-if="$slots.footer" class="mt-4 pt-4 border-t border-border-primary">
        <slot name="footer" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  title?: string
  hoverable?: boolean
  clickable?: boolean
  bodyClass?: string
}

const props = withDefaults(defineProps<Props>(), {
  hoverable: true,
  clickable: false
})

const cardClasses = computed(() => {
  const base = 'group relative rounded-xl bg-bg-secondary/50 backdrop-blur-sm border border-border-primary transition-all duration-300 overflow-hidden'
  const hover = props.hoverable ? 'hover:border-border-secondary hover:shadow-lg hover:shadow-indigo-500/10' : ''
  const cursor = props.clickable ? 'cursor-pointer' : ''

  return [base, hover, cursor, 'p-6'].filter(Boolean).join(' ')
})
</script>

<style scoped>
.card-body {
  @apply text-text-secondary;
}
</style>
