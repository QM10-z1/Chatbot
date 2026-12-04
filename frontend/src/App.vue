<script setup>
import { ref, reactive, computed } from 'vue'

// ========== 基础数据 ==========
const totalCount = 40 // 班级人数
const today = new Date().toLocaleDateString('zh-CN') // 获取今天的日期

// ========== 表单数据 ==========
const form = reactive({
  studentId: '',
  studentName: '',
  projectUrl: '',
  taskType: '个人主页', // select 的 v-model 绑定
  note: ''
})

// ========== 错误提示 ==========
const errors = reactive({
  studentId: '',
  studentName: '',
  projectUrl: ''
})

// ========== 列表数据 (v-for 渲染用) ==========
// 假数据测试
const records = ref([
  {
    id: 1,
    studentId: '2023001',
    studentName: '张三',
    projectUrl: 'https://github.com/zhangsan',
    taskType: '个人主页',
    note: '已经做完了'
  },
  {
    id: 2,
    studentId: '2023002',
    studentName: '李四',
    projectUrl: 'https://github.com/lisi',
    taskType: '聊天机器人',
    note: ''
  }
])

// ========== 计算属性 (computed) ==========
const submittedCount = computed(() => records.value.length)
const unsubmittedCount = computed(() => totalCount - submittedCount.value)
const completionRate = computed(() => Math.floor((submittedCount.value / totalCount) * 100))

const personalCount = computed(() => records.value.filter(item => item.taskType === '个人主页').length)
const chatbotCount = computed(() => records.value.filter(item => item.taskType === '聊天机器人').length)
const otherCount = computed(() => records.value.filter(item => item.taskType === '其他').length)

// ========== 方法 ==========
// 提交表单
const submitForm = () => {
  // 每次提交前先把错误清空
  errors.studentId = ''
  errors.studentName = ''
  errors.projectUrl = ''

  let ok = true

  // 校验学号
  if (!form.studentId) {
    errors.studentId = '学号不能为空'
    ok = false
  }
  // 校验姓名
  if (!form.studentName) {
    errors.studentName = '姓名不能为空'
    ok = false
  }
  // 校验地址
  if (!form.projectUrl) {
    errors.projectUrl = '项目地址不能为空'
    ok = false
  }

  // 如果有错误，直接返回，不往下执行
  if (!ok) return

  // 插入新记录
  records.value.push({
    id: Date.now(), // 用时间戳当唯一ID
    studentId: form.studentId,
    studentName: form.studentName,
    projectUrl: form.projectUrl,
    taskType: form.taskType,
    note: form.note
  })

  // 清空表单
  form.studentId = ''
  form.studentName = ''
  form.projectUrl = ''
  form.taskType = '个人主页'
  form.note = ''
}

// 删除单条
const removeRecord = (id) => {
  records.value = records.value.filter(item => item.id !== id)
}

// 清空全部
const clearAll = () => {
  if (confirm('确定要清空所有记录吗？')) {
    records.value = []
  }
}
</script>

<template>
  <div class="box">
    <!-- 头部 -->
    <div class="header">
      <h1>班级作业提交板</h1>
      <p>Web 前端开发 · 个人主页</p>
      <p>📅 {{ today }}</p>
    </div>

    <!-- 提示区 (v-html) -->
    <div class="notice">
      <span v-html="'<strong>提示：</strong> 请保证链接能打开哦！'"></span>
      <a :href="'https://cn.vuejs.org/'" target="_blank">去 Vue 官网复习</a>
    </div>

    <!-- 统计区 -->
    <div class="stats">
      <p>总人数：{{ totalCount }} | 已提交：{{ submittedCount }} | 未提交：{{ unsubmittedCount }} | 完成率：{{ completionRate }}%</p>
      
      <!-- 进度条 -->
      <div class="progress-bg">
        <div 
          class="progress-fill" 
          :style="{ width: completionRate + '%' }"
          :class="{ 'finished': completionRate === 100, 'doing': completionRate > 0 && completionRate < 100 }"
        ></div>
      </div>

      <!-- 状态文字 (v-if) -->
      <p v-if="completionRate === 100" class="green-text">全部交完啦！</p>
      <p v-else-if="completionRate >= 50" class="orange-text">大家加油，一半了！</p>
      <p v-else class="red-text">还没交的抓紧时间！</p>

      <!-- v-show 提示 -->
      <p v-show="submittedCount > 0" class="small-tip">已经有 {{ submittedCount }} 人交了。</p>
    </div>

    <!-- 分类统计 -->
    <div class="type-stats">
      <div>个人主页：{{ personalCount }}</div>
      <div>聊天机器人：{{ chatbotCount }}</div>
      <div>其他：{{ otherCount }}</div>
    </div>

    <!-- 表单区 -->
    <div class="form-box">
      <h3>提交记录</h3>
      <form @submit.prevent="submitForm">
        <div class="field">
          <label>学号 *</label>
          <input v-model.trim="form.studentId" type="text" placeholder="请输入学号">
          <p v-if="errors.studentId" class="error">{{ errors.studentId }}</p>
        </div>

        <div class="field">
          <label>姓名 *</label>
          <input v-model.trim="form.studentName" type="text" placeholder="请输入姓名">
          <p v-if="errors.studentName" class="error">{{ errors.studentName }}</p>
        </div>

        <div class="field">
          <label>项目地址 *</label>
          <input v-model.trim="form.projectUrl" type="text" placeholder="https://...">
          <p v-if="errors.projectUrl" class="error">{{ errors.projectUrl }}</p>
        </div>

        <div class="field">
          <label>作业类型</label>
          <select v-model="form.taskType">
            <option value="个人主页">个人主页</option>
            <option value="聊天机器人">聊天机器人</option>
            <option value="其他">其他</option>
          </select>
        </div>

        <div class="field">
          <label>备注</label>
          <textarea v-model="form.note" maxlength="100" placeholder="选填..."></textarea>
          <p class="count">{{ form.note.length }}/100</p>
        </div>

        <button type="submit" class="btn-submit">提交</button>
      </form>
    </div>

    <!-- 列表区 -->
    <div class="list-box">
      <div class="list-header">
        <h3>已提交列表</h3>
        <button @click="clearAll" class="btn-clear">清空全部</button>
      </div>

      <ul v-if="records.length > 0">
        <li v-for="item in records" :key="item.id" class="record">
          <div>
            <p><b>{{ item.studentId }}</b> - {{ item.studentName }}</p>
            <a :href="item.projectUrl" target="_blank">{{ item.projectUrl }}</a>
            <span class="tag">{{ item.taskType }}</span>
            <p v-if="item.note" class="note-text">备注：{{ item.note }}</p>
          </div>
          <button @click="removeRecord(item.id)" class="btn-del">删除</button>
        </li>
      </ul>
      <p v-else class="empty">暂无提交记录</p>
    </div>
  </div>
</template>

<style scoped>

:global(body),
:global(#app) {
  margin: 0;
  padding: 0;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5; 
}

.box {
  max-width: 720px;
  margin: 20px auto; 
  padding: 20px;
  font-family: sans-serif;
  color: #333;
  background-color: #fff;
  min-height: calc(100vh - 40px); 
  box-shadow: 0 0 10px rgba(0,0,0,0.1); 
  border-radius: 8px;
}

.header {
  text-align: center;
  margin-bottom: 20px;
}

.header h1 {
  margin: 0 0 10px 0;
}

.notice {
  background-color: #fff3cd;
  border-left: 4px solid #ffc107;
  padding: 10px;
  margin-bottom: 15px;
}
.notice a {
  color: #42b983;
  margin-left: 10px;
}

.stats {
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
}
.stats p {
  margin: 5px 0;
}

.progress-bg {
  height: 10px;
  background-color: #e9ecef;
  border-radius: 5px;
  margin: 10px 0;
  overflow: hidden;
}
.progress-fill {
  height: 100%;
  transition: width 0.3s;
}
.doing {
  background-color: #ffc107;
}
.finished {
  background-color: #28a745;
}

.green-text { color: #28a745; font-weight: bold; }
.orange-text { color: #ffc107; font-weight: bold; }
.red-text { color: #dc3545; font-weight: bold; }
.small-tip { font-size: 12px; color: #666; }

.type-stats {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}
.type-stats div {
  flex: 1;
  background: #fff;
  border: 1px solid #ddd;
  padding: 10px;
  text-align: center;
  border-radius: 5px;
}

.form-box {
  background-color: #fff;
  border: 1px solid #ddd;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.field {
  margin-bottom: 15px;
}
.field label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}
.field input,
.field select,
.field textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-sizing: border-box;
}
.field input:focus,
.field select:focus,
.field textarea:focus {
  border-color: #42b983;
  outline: none;
}

.error {
  color: #dc3545;
  font-size: 12px;
  margin-top: 5px;
}

.count {
  text-align: right;
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}

.btn-submit {
  width: 100%;
  padding: 10px;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
.btn-submit:hover {
  background-color: #369f6e;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.btn-clear {
  background-color: #fff;
  border: 1px solid #dc3545;
  color: #dc3545;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
}
.btn-clear:hover {
  background-color: #dc3545;
  color: #fff;
}

.record {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  background: #fff;
  border: 1px solid #ddd;
  padding: 15px;
  margin-bottom: 10px;
  border-radius: 5px;
}

.record p {
  margin: 0 0 5px 0;
}
.record a {
  color: #42b983;
  font-size: 13px;
  word-break: break-all;
}

.tag {
  display: inline-block;
  background-color: #e9ecef;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  margin-top: 5px;
}

.note-text {
  font-size: 13px;
  color: #666;
  margin-top: 5px;
}

.btn-del {
  background: none;
  border: none;
  color: #dc3545;
  cursor: pointer;
}
.btn-del:hover {
  text-decoration: underline;
}

.empty {
  text-align: center;
  color: #999;
  padding: 20px;
}
</style>