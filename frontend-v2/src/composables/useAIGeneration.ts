import { ref } from 'vue'

export interface GenerationProgress {
  chapterId: number
  status: 'idle' | 'connecting' | 'generating' | 'completed' | 'error' | 'cancelled'
  content: string
  progress: number // 0-100
  error?: string
  startTime?: number
  endTime?: number
}

export interface GenerationStats {
  totalTokens: number
  tokensPerSecond: number
  elapsedTime: number
}

export function useAIGeneration() {
  const activeGenerations = ref<Map<number, GenerationProgress>>(new Map())
  const eventSources = ref<Map<number, EventSource>>(new Map())

  function getProgress(chapterId: number): GenerationProgress | undefined {
    return activeGenerations.value.get(chapterId)
  }

  function isGenerating(chapterId: number): boolean {
    const progress = activeGenerations.value.get(chapterId)
    return progress?.status === 'generating' || progress?.status === 'connecting'
  }

  function getStats(chapterId: number): GenerationStats | null {
    const progress = activeGenerations.value.get(chapterId)
    if (!progress?.startTime) return null

    const elapsedTime = progress.endTime
      ? progress.endTime - progress.startTime
      : Date.now() - progress.startTime

    const totalTokens = Math.floor(progress.content.length / 4) // Rough token estimation
    const tokensPerSecond = totalTokens / (elapsedTime / 1000)

    return {
      totalTokens,
      tokensPerSecond,
      elapsedTime
    }
  }

  async function startGeneration(
    chapterId: number,
    onUpdate?: (content: string, progress: number) => void,
    onComplete?: (content: string) => void,
    onError?: (error: string) => void
  ): Promise<void> {
    // Cancel existing generation for this chapter
    if (isGenerating(chapterId)) {
      cancelGeneration(chapterId)
    }

    // Initialize progress
    activeGenerations.value.set(chapterId, {
      chapterId,
      status: 'connecting',
      content: '',
      progress: 0,
      startTime: Date.now()
    })

    return new Promise((resolve, reject) => {
      try {
        // Create SSE connection
        const eventSource = new EventSource(`/api/stream/generate/${chapterId}`)
        eventSources.value.set(chapterId, eventSource)

        // Update status to generating
        const progress = activeGenerations.value.get(chapterId)!
        progress.status = 'generating'

        // Handle incoming chunks
        eventSource.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data)
            const progress = activeGenerations.value.get(chapterId)!

            if (data.type === 'content') {
              // Append new content
              progress.content += data.content
              progress.progress = Math.min(data.progress || 0, 99)

              if (onUpdate) {
                onUpdate(progress.content, progress.progress)
              }
            } else if (data.type === 'done') {
              // Generation complete
              progress.status = 'completed'
              progress.progress = 100
              progress.endTime = Date.now()

              eventSource.close()
              eventSources.value.delete(chapterId)

              if (onComplete) {
                onComplete(progress.content)
              }
              resolve()
            } else if (data.type === 'error') {
              // Error occurred
              progress.status = 'error'
              const errorMsg = data.error || 'Unknown error'
              progress.error = errorMsg
              progress.endTime = Date.now()

              eventSource.close()
              eventSources.value.delete(chapterId)

              if (onError) {
                onError(errorMsg)
              }
              reject(new Error(errorMsg))
            }
          } catch (e) {
            console.error('Failed to parse SSE data:', e)
          }
        }

        // Handle connection errors
        eventSource.onerror = () => {
          const progress = activeGenerations.value.get(chapterId)!
          progress.status = 'error'
          progress.error = 'Connection error'
          progress.endTime = Date.now()

          eventSource.close()
          eventSources.value.delete(chapterId)

          if (onError) {
            onError('Connection error')
          }
          reject(new Error('SSE connection error'))
        }

      } catch (e) {
        const progress = activeGenerations.value.get(chapterId)!
        progress.status = 'error'
        progress.error = e instanceof Error ? e.message : 'Unknown error'
        progress.endTime = Date.now()

        if (onError) {
          onError(progress.error)
        }
        reject(e)
      }
    })
  }

  function cancelGeneration(chapterId: number): void {
    const eventSource = eventSources.value.get(chapterId)
    if (eventSource) {
      eventSource.close()
      eventSources.value.delete(chapterId)
    }

    const progress = activeGenerations.value.get(chapterId)
    if (progress) {
      progress.status = 'cancelled'
      progress.endTime = Date.now()
    }
  }

  function clearProgress(chapterId: number): void {
    cancelGeneration(chapterId)
    activeGenerations.value.delete(chapterId)
  }

  function clearAllProgress(): void {
    // Close all active connections
    eventSources.value.forEach((es) => es.close())
    eventSources.value.clear()
    activeGenerations.value.clear()
  }

  return {
    activeGenerations,
    getProgress,
    isGenerating,
    getStats,
    startGeneration,
    cancelGeneration,
    clearProgress,
    clearAllProgress
  }
}
