import apiClient from './client'

export interface Config {
  id: number
  llm_provider: string
  llm_model: string
  llm_base_url: string
  llm_api_key: string
  llm_temperature: number
  llm_max_tokens: number
  global_system_prompt: string
  created_at: string
  updated_at: string
}

export const configApi = {
  // 获取配置
  get: () => apiClient.get<Config>('/config'),

  // 更新配置
  update: (data: Partial<Config>) => apiClient.put<Config>('/config', data)
}
