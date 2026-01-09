<template>
  <div class="input-group">
    <!-- Label -->
    <label v-if="label" :for="inputId" class="input-label">
      <span class="label-text">{{ label }}</span>
      <span v-if="required" class="label-badge">必填</span>
    </label>

    <!-- Input Wrapper -->
    <div class="input-wrapper">
      <!-- Icon -->
      <span v-if="icon" class="input-icon">
        <component :is="icon" class="w-4 h-4" />
      </span>

      <!-- Input/Textarea -->
      <textarea
        v-if="type === 'textarea'"
        :id="inputId"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :rows="rows"
        :maxlength="maxLength"
        :class="inputClasses"
        @input="handleInput"
        @focus="handleFocus"
        @blur="handleBlur"
      />
      <input
        v-else
        :id="inputId"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :maxlength="maxLength"
        :class="inputClasses"
        @input="handleInput"
        @focus="handleFocus"
        @blur="handleBlur"
      />

      <!-- Character Counter -->
      <span v-if="maxLength && showCounter" class="input-counter">
        {{ currentLength }}/{{ maxLength }}
      </span>

      <!-- Clear Button -->
      <button
        v-if="clearable && modelValue"
        type="button"
        class="input-clear"
        @click="handleClear"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- Hint -->
    <p v-if="hint" class="input-hint">{{ hint }}</p>

    <!-- Error -->
    <p v-if="error" class="input-error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

interface Props {
  modelValue: string | number
  type?: 'text' | 'email' | 'password' | 'number' | 'textarea'
  label?: string
  placeholder?: string
  hint?: string
  error?: string
  icon?: any
  disabled?: boolean
  required?: boolean
  clearable?: boolean
  showCounter?: boolean
  maxLength?: number
  rows?: number
}

const props = withDefaults(defineProps<Props>(), {
  type: 'text',
  disabled: false,
  required: false,
  clearable: false,
  showCounter: true,
  rows: 4
})

const emit = defineEmits<{
  'update:modelValue': [value: string | number]
  focus: []
  blur: []
}>()

const focused = ref(false)
const inputId = `input-${Math.random().toString(36).substr(2, 9)}`

const currentLength = computed(() => {
  return String(props.modelValue || '').length
})

const inputClasses = computed(() => {
  const base = 'input-field w-full bg-bg-tertiary border border-border-primary rounded-lg px-4 py-2.5 text-text-primary placeholder-text-tertiary transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed'
  const withIcon = props.icon ? 'pl-10' : ''
  const withCounter = props.maxLength && props.showCounter ? 'pr-16' : ''
  const withClear = props.clearable && props.modelValue ? 'pr-10' : ''
  const hasError = props.error ? 'border-red-500 focus:ring-red-500' : ''

  return [base, withIcon, withCounter, withClear, hasError].filter(Boolean).join(' ')
})

function handleInput(event: Event) {
  const target = event.target as HTMLInputElement | HTMLTextAreaElement
  emit('update:modelValue', target.value)
}

function handleFocus() {
  focused.value = true
  emit('focus')
}

function handleBlur() {
  focused.value = false
  emit('blur')
}

function handleClear() {
  emit('update:modelValue', '')
}
</script>

<style scoped>
.input-group {
  @apply space-y-2;
}

.input-label {
  @apply flex items-center justify-between text-sm font-medium text-text-primary;
}

.label-badge {
  @apply px-2 py-0.5 text-xs bg-red-500/20 text-red-400 rounded;
}

.input-wrapper {
  @apply relative;
}

.input-icon {
  @apply absolute left-3 top-1/2 -translate-y-1/2 text-text-tertiary pointer-events-none;
}

.input-counter {
  @apply absolute right-3 top-1/2 -translate-y-1/2 text-xs text-text-tertiary;
}

.input-clear {
  @apply absolute right-3 top-1/2 -translate-y-1/2 text-text-tertiary hover:text-text-primary transition-colors;
}

.input-hint {
  @apply text-xs text-text-tertiary;
}

.input-error {
  @apply text-xs text-red-400;
}

textarea.input-field {
  @apply resize-none;
}
</style>
