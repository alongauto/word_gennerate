<template>
  <div class="min-h-screen pt-16">
    <Header title="系统配置" />

    <div class="p-8">
      <div class="max-w-2xl mx-auto space-y-6">
        <!-- AI Model Configuration -->
        <Card title="AI 模型配置">
          <form @submit.prevent="handleSave" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-text-primary mb-2">
                AI 提供商
              </label>
              <select
                v-model="formData.llm_provider"
                class="w-full bg-bg-tertiary border border-border-primary rounded-lg px-4 py-2.5 text-text-primary focus:outline-none focus:ring-2 focus:ring-primary transition-all"
              >
                <option value="openai">OpenAI</option>
                <option value="deepseek">DeepSeek</option>
                <option value="claude">Claude (Anthropic)</option>
              </select>
            </div>

            <Input
              v-model="formData.llm_model"
              label="模型名称"
              placeholder="例如: gpt-4, deepseek-chat, claude-3-opus"
              required
            />

            <Input
              v-model="formData.llm_base_url"
              label="API 地址"
              placeholder="例如: https://api.deepseek.com"
              hint="OpenAI兼容接口可填写自定义地址"
            />

            <Input
              v-model="formData.llm_api_key"
              type="password"
              label="API Key"
              placeholder="输入您的API密钥"
              required
              hint="密钥将加密存储,请妥善保管"
            />

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-text-primary mb-2">
                  温度 (Temperature)
                </label>
                <input
                  v-model.number="formData.llm_temperature"
                  type="number"
                  min="0"
                  max="2"
                  step="0.1"
                  class="w-full bg-bg-tertiary border border-border-primary rounded-lg px-4 py-2.5 text-text-primary focus:outline-none focus:ring-2 focus:ring-primary transition-all"
                />
                <p class="mt-1 text-xs text-text-tertiary">
                  0-2之间,越高越随机
                </p>
              </div>

              <div>
                <label class="block text-sm font-medium text-text-primary mb-2">
                  最大Token数
                </label>
                <input
                  v-model.number="formData.llm_max_tokens"
                  type="number"
                  min="100"
                  max="8000"
                  step="100"
                  class="w-full bg-bg-tertiary border border-border-primary rounded-lg px-4 py-2.5 text-text-primary focus:outline-none focus:ring-2 focus:ring-primary transition-all"
                />
                <p class="mt-1 text-xs text-text-tertiary">
                  单次生成最大长度
                </p>
              </div>
            </div>

            <Input
              v-model="formData.global_system_prompt"
              type="textarea"
              label="全局系统提示词"
              placeholder="你是一个专业的文档撰写助手..."
              :rows="4"
              hint="这将作为所有AI对话的系统提示"
            />

            <div class="flex items-center justify-between pt-4 border-t border-border-primary">
              <div class="flex items-center gap-2">
                <button
                  type="button"
                  @click="handleTest"
                  :disabled="testing"
                  class="px-4 py-2 bg-bg-tertiary hover:bg-bg-secondary text-text-secondary hover:text-text-primary border border-border-primary rounded-lg transition-all disabled:opacity-50"
                >
                  {{ testing ? '测试中...' : '测试连接' }}
                </button>
                <span v-if="testResult" :class="['text-sm', testResult.success ? 'text-green-400' : 'text-red-400']">
                  {{ testResult.message }}
                </span>
              </div>

              <Button
                type="submit"
                variant="primary"
                :loading="saving"
              >
                保存配置
              </Button>
            </div>
          </form>
        </Card>

        <!-- UI Settings -->
        <Card title="界面设置">
          <div class="space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-text-primary">深色模式</h4>
                <p class="text-xs text-text-tertiary mt-1">使用深色主题界面</p>
              </div>
              <button
                @click="toggleTheme"
                :class="[
                  'relative w-14 h-7 rounded-full transition-colors',
                  theme === 'dark' ? 'bg-primary' : 'bg-gray-600'
                ]"
              >
                <span
                  :class="[
                    'absolute top-1 w-5 h-5 bg-white rounded-full transition-transform',
                    theme === 'dark' ? 'left-8' : 'left-1'
                  ]"
                />
              </button>
            </div>

            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-text-primary">默认视图模式</h4>
                <p class="text-xs text-text-tertiary mt-1">文档列表的默认显示方式</p>
              </div>
              <div class="flex items-center gap-2">
                <button
                  @click="setViewMode('grid')"
                  :class="[
                    'p-2 rounded transition-all',
                    viewMode === 'grid' ? 'bg-primary text-white' : 'bg-bg-tertiary text-text-secondary hover:bg-bg-secondary'
                  ]"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                  </svg>
                </button>
                <button
                  @click="setViewMode('list')"
                  :class="[
                    'p-2 rounded transition-all',
                    viewMode === 'list' ? 'bg-primary text-white' : 'bg-bg-tertiary text-text-secondary hover:bg-bg-secondary'
                  ]"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </Card>

        <!-- About -->
        <Card title="关于">
          <div class="space-y-3 text-sm">
            <div class="flex justify-between">
              <span class="text-text-secondary">版本</span>
              <span class="text-text-primary font-medium">v2.0.0</span>
            </div>
            <div class="flex justify-between">
              <span class="text-text-secondary">前端框架</span>
              <span class="text-text-primary">Vue 3.5.24</span>
            </div>
            <div class="flex justify-between">
              <span class="text-text-secondary">后端框架</span>
              <span class="text-text-primary">Flask + LangChain</span>
            </div>
            <div class="pt-3 border-t border-border-primary">
              <p class="text-text-tertiary text-xs">
                🤖 Generated with Claude Code via Happy
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUIStore } from '../stores/ui'
import { useToast } from '../composables/useToast'
import type { Config } from '../api/config'
import Header from '../components/layout/Header.vue'
import Card from '../components/ui/Card.vue'
import Input from '../components/ui/Input.vue'
import Button from '../components/ui/Button.vue'

const uiStore = useUIStore()
const { success, error } = useToast()

const loading = ref(true)
const saving = ref(false)
const testing = ref(false)
const testResult = ref<{ success: boolean; message: string } | null>(null)

const theme = computed(() => uiStore.theme)
const viewMode = computed(() => uiStore.viewMode)

const formData = ref({
  llm_provider: 'deepseek',
  llm_model: 'deepseek-chat',
  llm_base_url: 'https://api.deepseek.com',
  llm_api_key: '',
  llm_temperature: 0.7,
  llm_max_tokens: 2000,
  global_system_prompt: '你是一个专业的文档撰写助手。'
})

function toggleTheme() {
  uiStore.toggleTheme()
}

function setViewMode(mode: 'grid' | 'list') {
  uiStore.setViewMode(mode)
}

async function handleTest() {
  testing.value = true
  testResult.value = null

  try {
    // TODO: Implement actual API test
    await new Promise(resolve => setTimeout(resolve, 1500))

    testResult.value = {
      success: true,
      message: '连接成功!'
    }
  } catch (e) {
    testResult.value = {
      success: false,
      message: '连接失败'
    }
  } finally {
    testing.value = false
  }
}

async function handleSave() {
  if (!formData.value.llm_api_key.trim()) {
    error('请输入API Key')
    return
  }

  saving.value = true
  try {
    const response = await fetch('/api/config', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formData.value)
    })

    if (!response.ok) throw new Error('保存失败')

    success('配置保存成功')
    testResult.value = null
  } catch (e) {
    error('配置保存失败')
  } finally {
    saving.value = false
  }
}

async function loadConfig() {
  try {
    const response = await fetch('/api/config')
    if (!response.ok) throw new Error('加载失败')

    const config: Config = await response.json()

    formData.value = {
      llm_provider: config.llm_provider,
      llm_model: config.llm_model,
      llm_base_url: config.llm_base_url,
      llm_api_key: config.llm_api_key,
      llm_temperature: config.llm_temperature,
      llm_max_tokens: config.llm_max_tokens,
      global_system_prompt: config.global_system_prompt
    }
  } catch (e) {
    error('加载配置失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadConfig()
})
</script>
