<template>
  <div class="message-list" ref="listRef">
    <div v-if="chat.loading && chat.messages.length === 0" class="empty">加载中...</div>
    <div v-else-if="chat.messages.length === 0" class="empty">暂无消息，开始聊天吧！</div>
    <template v-else>
      <MessageItem v-for="(msg, index) in chat.messages" :key="index" :message="msg" />
      <div v-if="chat.loading" class="loading-tip">🤖 正在思考 / 搜索中...</div>
    </template>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import MessageItem from './MessageItem.vue'

const chat = useChatStore()
const listRef = ref(null)

// 自动滚动到底部
watch(() => [chat.messages.length, chat.loading], async () => {
  await nextTick()
  if (listRef.value) {
    listRef.value.scrollTop = listRef.value.scrollHeight
  }
}, { deep: true, immediate: true })
</script>

<style scoped>
.message-list { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; }
.empty { text-align: center; color: #999; margin-top: 50px; }
.loading-tip { text-align: center; color: #888; font-size: 14px; margin-top: 10px; }
</style>