const BASE = import.meta.env.VITE_API_BASE || '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  })
  if (!res.ok) {
    let detail = ''
    // 先把内容作为纯文本一次性读出来
    const rawText = await res.text()
    try {
      // 尝试把文本解析成 JSON
      const json = JSON.parse(rawText)
      detail = json.detail || json.message || rawText
    } catch {
      // 如果解析失败，直接用原始文本
      detail = rawText
    }
    const error = new Error(detail || `HTTP ${res.status}`)
    error.status = res.status
    throw error
  }
  return res.status === 204 ? null : res.json()
}

export const api = {
  listSessions: () => request('/sessions'),
  listMessages: (id) => request(`/sessions/${encodeURIComponent(id)}/messages`),
  deleteSession: (id) => request(`/sessions/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  chat: (sessionId, message) => request('/chat', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId, message }),
  }),
  agent: (sessionId, message) => request('/agent', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId, message }),
  }),
}

// 追加在 export const api = { ... } 的下面或者里面
export async function streamChat({ sessionId, message, onDelta }) {
  const BASE = import.meta.env.VITE_API_BASE || '/api'
  const res = await fetch(`${BASE}/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, message }),
  })
  
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`)
  }
  
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  
  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    // 把实时读到的文字块传给回调函数
    onDelta(decoder.decode(value, { stream: true }))
  }
}