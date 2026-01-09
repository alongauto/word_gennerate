<template>
  <button
    :type="type"
    :disabled="disabled || loading"
    :class="buttonClasses"
    @click="handleClick"
  >
    <!-- Loading Icon -->
    <svg
      v-if="loading"
      class="animate-spin -ml-1 mr-2 h-4 w-4"
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
      <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
    </svg>

    <!-- Icon -->
    <span v-if="icon && !loading" class="icon">
      <component :is="icon" />
    </span>

    <!-- Content -->
    <span><slot /></span>

    <!-- Keyboard Shortcut Badge -->
    <kbd v-if="kbd" class="kbd">{{ kbd }}</kbd>
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  type?: 'button' | 'submit' | 'reset'
  disabled?: boolean
  loading?: boolean
  icon?: any
  kbd?: string
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'primary',
  size: 'md',
  type: 'button',
  disabled: false,
  loading: false
})

const emit = defineEmits<{
  click: [event: MouseEvent]
}>()

const buttonClasses = computed(() => {
  const base = 'inline-flex items-center justify-center font-medium rounded-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-bg-primary disabled:opacity-50 disabled:cursor-not-allowed'

  const variants = {
    primary: 'bg-gradient-to-r from-indigo-500 to-purple-500 text-white hover:from-indigo-600 hover:to-purple-600 hover:scale-105 focus:ring-indigo-500 shadow-lg shadow-indigo-500/30',
    secondary: 'bg-secondary text-white hover:bg-purple-700 hover:scale-105 focus:ring-secondary shadow-lg shadow-secondary/30',
    ghost: 'bg-transparent text-text-secondary hover:bg-bg-tertiary hover:text-text-primary focus:ring-border-focus',
    danger: 'bg-red-500 text-white hover:bg-red-600 hover:scale-105 focus:ring-red-500 shadow-lg shadow-red-500/30'
  }

  const sizes = {
    sm: 'h-8 px-3 text-sm',
    md: 'h-10 px-4 text-base',
    lg: 'h-12 px-6 text-lg'
  }

  return [
    base,
    variants[props.variant],
    sizes[props.size]
  ].join(' ')
})

function handleClick(event: MouseEvent) {
  if (!props.disabled && !props.loading) {
    emit('click', event)
  }
}
</script>

<style scoped>
.icon {
  @apply flex items-center justify-center w-4 h-4 mr-2;
}

.icon svg {
  @apply w-full h-full;
}

.kbd {
  @apply ml-2 px-2 py-0.5 text-xs font-mono bg-bg-primary/50 border border-border-primary rounded;
}

button:active:not(:disabled) {
  transform: scale(0.98);
}

@keyframes ripple {
  to {
    transform: scale(4);
    opacity: 0;
  }
}
</style>
