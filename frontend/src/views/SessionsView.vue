<template>
  <div class="sessions-page">
    <h2>会话管理</h2>
    <p>在这里可以查看、切换和删除你所有的历史会话。</p>
    <div class="session-wrapper">
      <SessionList />
    </div>
  </div>
</template>

<script setup>
import SessionList from '@/components/SessionList.vue'
</script>

<style scoped>
.sessions-page { padding: 20px; max-width: 600px; margin: 0 auto; }
.session-wrapper { margin-top: 20px; border: 1px solid #eee; border-radius: 8px; overflow: hidden; background: white; min-height: 400px; }
</style>