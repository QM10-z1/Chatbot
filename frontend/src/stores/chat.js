import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { api } from '@/api/client'
import { streamChat } from '@/api/client'

export const useChatStore = defineStore('chat', () => {
  const sessions = ref([])
  const activeId = ref('')
  const messages = ref([])
  const loading = ref(false)
  const error = ref('')
  const steps = ref([])
  const sources = ref([])

  const activeSession = computed(() =>
    sessions.value.find((item) => item.id === activeId.value),
  )

  async function loadSessions() {
    try {
      const data = await api.listSessions()
      sessions.value = (data.sessions || []).map((id) => ({ id }))
      if (!activeId.value && sessions.value[0]) {
        activeId.value = sessions.value[0].id
      }
    } catch (e) {
      error.value = e.message
    }
  }

    async function loadMessages(id) {
    activeId.value = id
    loading.value = true
    error.value = ''
    messages.value = []
    try {
      const data = await api.listMessages(id)
      messages.value = data.messages || []
    } catch (e) {
      if (e.status !== 404) {
        error.value = e.message
      }
    } finally {
      loading.value = false
    }
  }

  function createSession(id) {
    sessions.value.unshift({ id })
    activeId.value = id
    messages.value = []
  }

  async function removeSession(id) {
    try {
      await api.deleteSession(id)
      sessions.value = sessions.value.filter((item) => item.id !== id)
      if (activeId.value === id) activeId.value = sessions.value[0]?.id || ''
    } catch (e) {
      error.value = e.message
    }
  }

  async function send(text, useAgent = false) {
    const id = activeId.value || crypto.randomUUID()
    if (!sessions.value.some((item) => item.id === id)) createSession(id)

    // 记录当前是不是第一条消息
    // 注意：因为下面马上要 push 两条消息，所以当前的 length 如果是 0，说明是第一条
    const isFirstMessage = messages.value.length === 0

    messages.value.push({ role: 'user', content: text })
    const assistantIndex = messages.value.length
    messages.value.push({ role: 'assistant', content: '思考中...' })

    loading.value = true
    error.value = ''
    steps.value = []
    sources.value = []
    
    try {
      // 首条消息（可能触发自动改名）或 Agent 模式（多轮工具调用）走阻塞接口
      if (useAgent || isFirstMessage) {
        let data
        if (useAgent) {
          data = await api.agent(id, text)
          steps.value = data.steps || []
          sources.value = data.sources || []
        } else {
          data = await api.chat(id, text)
        }
        
        messages.value[assistantIndex] = { role: 'assistant', content: data.reply }

        // 以服务端返回的 session_id 为准（自动标题可能已经改了会话 ID）
        const finalId = data.session_id || id
        if (finalId !== id) {
          activeId.value = finalId
          window.history.replaceState(
            {},
            '',
            `/chat/${encodeURIComponent(finalId)}`,
          )
          await loadSessions() // 刷新左侧列表
        }
      } else {
        // 【后续的普通消息】走流式打字机效果
        let fullReply = ""
        await streamChat({
          sessionId: id,
          message: text,
          onDelta: (chunk) => {
            fullReply += chunk
            // 实时刷新气泡内容，实现打字机效果
            messages.value[assistantIndex] = { role: 'assistant', content: fullReply }
          }
        })
      }
    } catch (e) {
      messages.value.pop() 
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  return {
    sessions, activeId, messages, loading, error, steps, sources,
    activeSession, loadSessions, loadMessages, createSession, removeSession, send,
  }
})
