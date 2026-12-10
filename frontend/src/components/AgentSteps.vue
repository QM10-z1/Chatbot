<template>
  <div v-if="chat.steps.length || chat.sources.length" class="agent-steps">
    <div v-if="chat.steps.length" class="steps">
      <p class="title">🔍 思考与搜索过程：</p>
      <ul>
        <li v-for="(step, i) in chat.steps" :key="i">
          搜索：{{ step.query }}（找到 {{ step.count }} 条结果）
        </li>
      </ul>
    </div>
    <div v-if="chat.sources.length" class="sources">
      <p class="title">📚 参考来源：</p>
      <ul>
        <li v-for="source in chat.sources" :key="source.url">
          <a :href="source.url" target="_blank" rel="noopener">{{ source.title || source.url }}</a>
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { useChatStore } from '@/stores/chat'
const chat = useChatStore()
</script>

<style scoped>
.agent-steps { background: #f8f9fa; border: 1px solid #e9ecef; border-radius: 8px; padding: 10px; margin-bottom: 15px; font-size: 13px; }
.title { font-weight: bold; margin: 0 0 5px 0; color: #555; }
ul { margin: 0; padding-left: 20px; color: #666; }
a { color: #42b983; }
</style>