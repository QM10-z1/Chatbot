<template>
  <div class="session-list">
    <div class="header">
      <button @click="newSession">+ 新建会话</button>
    </div>
    <ul class="list">
      <li 
        v-for="s in chat.sessions" 
        :key="s.id" 
        :class="{ active: s.id === chat.activeId }"
        @click="select(s.id)"
      >
        {{ s.id }}
        <span class="del" @click.stop="remove(s.id)">×</span>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { useChatStore } from '@/stores/chat'
import { useRouter } from 'vue-router'

const chat = useChatStore()
const router = useRouter()

function select(id) {
  router.push({ name: 'chat', params: { sessionId: id } })
}

function newSession() {
  // 生成一个临时 ID；首条消息发送后由后端决定最终会话 ID
  const id = crypto.randomUUID()
  chat.createSession(id)
  router.push({ name: 'chat', params: { sessionId: id } })
}
async function remove(id) {
  if (confirm('确定删除该会话吗？')) {
    await chat.removeSession(id)
    if (chat.activeId === id) router.push('/chat')
  }
}
</script>

<style scoped>
.session-list { display: flex; flex-direction: column; height: 100%; }
.header { padding: 10px; border-bottom: 1px solid #eee; }
.header button { width: 100%; padding: 8px; background: #42b983; color: white; border: none; border-radius: 4px; cursor: pointer; }
.list { list-style: none; padding: 0; margin: 0; overflow-y: auto; }
.list li { padding: 12px 15px; border-bottom: 1px solid #f5f5f5; cursor: pointer; display: flex; justify-content: space-between; }
.list li.active { background: #e8f5e9; color: #42b983; font-weight: bold; }
.del { color: #999; cursor: pointer; }
.del:hover { color: red; }
</style>
