<template>
  <div class="app-container">
    <nav class="navbar">
      <h1>🤖 Agent Chat</h1>
      <div class="nav-links">
        <router-link to="/chat">聊天</router-link>
        <router-link to="/sessions">会话管理</router-link>
      </div>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f0f2f5;
}
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.navbar h1 { margin: 0; font-size: 20px; }
.nav-links { display: flex; gap: 15px; }
.nav-links a {
  text-decoration: none;
  color: #555;
  font-weight: bold;
}
.nav-links a.router-link-active {
  color: #42b983;
}
.main-content {
  flex: 1;
  overflow: hidden;
}
</style>