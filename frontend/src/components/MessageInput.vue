<template>
  <div class="input-area">
    <div class="agent-toggle">
      <label>
        <input type="checkbox" v-model="useAgent" />
        启用 Agent 模式（联网搜索）
      </label>
    </div>
    <div class="input-row">
      <input 
        v-model="text" 
        @keyup.enter="send" 
        placeholder="输入消息..." 
        :disabled="chat.loading"
      />
      <button @click="send" :disabled="chat.loading || !text.trim()">发送</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useChatStore } from '@/stores/chat'

const chat = useChatStore()
const text = ref('')
const useAgent = ref(false)

function send() {
  if (!text.value.trim()) return
  chat.send(text.value.trim(), useAgent.value)
  text.value = ''
}
</script>

<style scoped>
.input-area { padding: 15px; background: white; border-top: 1px solid #eee; }
.agent-toggle { margin-bottom: 10px; font-size: 14px; color: #555; }
.input-row { display: flex; gap: 10px; }
.input-row input {
  flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 4px; outline: none;
}
.input-row button {
  padding: 10px 20px; background: #42b983; color: white; border: none; border-radius: 4px; cursor: pointer;
}
.input-row button:disabled { background: #ccc; }
</style>