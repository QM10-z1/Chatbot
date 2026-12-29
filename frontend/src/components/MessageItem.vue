<template>
  <div :class="['message-item', message.role]">
    <div class="avatar">{{ message.role === 'user' ? '👤' : '🤖' }}</div>
    <div
      v-if="message.role === 'assistant'"
      class="bubble markdown"
      v-html="renderedContent"
    ></div>
    <div v-else class="bubble">{{ message.content }}</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

const props = defineProps({
  message: { type: Object, required: true }
})

// 助手回复可能是 Markdown；渲染后再用 DOMPurify 清洗，避免模型输出注入脚本
const renderedContent = computed(() =>
  DOMPurify.sanitize(marked.parse(props.message.content || ''))
)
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
.bubble.markdown { white-space: normal; }
.bubble :deep(p) { margin: 0 0 8px; }
.bubble :deep(p:last-child) { margin-bottom: 0; }
.bubble :deep(ul), .bubble :deep(ol) { margin: 6px 0; padding-left: 20px; }
.bubble :deep(code) {
  background: #f5f5f5;
  padding: 1px 4px;
  border-radius: 3px;
  font-family: Consolas, Monaco, monospace;
}
.bubble :deep(pre) {
  background: #f5f5f5;
  padding: 10px;
  border-radius: 6px;
  overflow-x: auto;
}
.bubble :deep(pre code) { background: transparent; padding: 0; }
.bubble :deep(a) { color: #42b983; }
.bubble :deep(blockquote) {
  border-left: 3px solid #ddd;
  margin: 6px 0;
  padding-left: 10px;
  color: #666;
}
.user .bubble { background: #d9f7be; }
</style>
