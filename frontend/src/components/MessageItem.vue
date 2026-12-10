<template>
  <div :class="['message-item', message.role]">
    <div class="avatar">{{ message.role === 'user' ? '👤' : '🤖' }}</div>
    <div class="bubble">{{ message.content }}</div>
  </div>
</template>

<script setup>
defineProps({
  message: { type: Object, required: true }
})
</script>

<style scoped>
.message-item {
  display: flex;
  margin-bottom: 15px;
  gap: 10px;
}
.message-item.user { flex-direction: row-reverse; }
.avatar { width: 32px; height: 32px; border-radius: 50%; display: flex; justify-content: center; align-items: center; background: #eee; }
.bubble {
  max-width: 70%;
  padding: 10px 15px;
  border-radius: 8px;
  background: white;
  line-height: 1.5;
  white-space: pre-wrap;
}
.user .bubble { background: #d9f7be; }
</style>