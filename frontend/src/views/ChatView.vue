<template>
  <div class="chat-view">
    <aside class="sidebar">
      <SessionList />
    </aside>
    <section class="chat-area">
      <div class="chat-header">
        <span>当前会话：{{ chat.activeId || '新会话' }}</span>
      </div>
      <MessageList />
      <AgentSteps />
      <MessageInput />
      <div v-if="chat.error" class="error-toast">{{ chat.error }}</div>
    </section>
  </div>
</template>

<script setup>
import { watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useChatStore } from '@/stores/chat'
import SessionList from '@/components/SessionList.vue'
import MessageList from '@/components/MessageList.vue'
import MessageInput from '@/components/MessageInput.vue'
import AgentSteps from '@/components/AgentSteps.vue'

const route = useRoute()
const router = useRouter()
const chat = useChatStore()

onMounted(() => {
  chat.loadSessions()
})

watch(
  () => route.params.sessionId,
  (newId) => {
    // 只有当新 ID 和当前 Store 里的 ID 完全不一样，才去查历史
    if (newId && newId !== chat.activeId) {
      chat.loadMessages(newId)
    }
  },
  { immediate: true }
)

// 如果新建了会话，URL 跟着变
watch(() => chat.activeId, (newId) => {
  if (newId && route.params.sessionId !== newId) {
    router.push({ name: 'chat', params: { sessionId: newId } })
  }
})
</script>

<style scoped>
.chat-view { display: flex; height: 100%; }
.sidebar { width: 260px; background: white; border-right: 1px solid #eee; }
.chat-area { flex: 1; display: flex; flex-direction: column; background: #f9f9f9; position: relative;}
.chat-header { padding: 10px 20px; border-bottom: 1px solid #eee; background: white; font-weight: bold; }
.error-toast { position: absolute; bottom: 80px; left: 50%; transform: translateX(-50%); background: #ff4d4f; color: white; padding: 8px 16px; border-radius: 4px; }
</style>