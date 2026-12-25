import { ref } from 'vue'

const API_BASE = 'http://localhost:5000/api'
const STORAGE_KEY = 'mets_session_id'

const sessionId = ref(localStorage.getItem(STORAGE_KEY) || 'demo')
const completedStages = ref([])

export function useSession() {
  const initSession = async () => {
    const res = await fetch(`${API_BASE}/sessions/${sessionId.value}`)
    if (res.ok) {
      const data = await res.json()
      completedStages.value = data.completedStages || []
      return
    }
    // If saved session doesn't exist (e.g., server restarted), create a new one
    await startNewSession()
  }

  const startNewSession = async () => {
    const res = await fetch(`${API_BASE}/sessions`, { method: 'POST' })
    const data = await res.json()
    sessionId.value = data.sessionId
    completedStages.value = []
    localStorage.setItem(STORAGE_KEY, data.sessionId)
  }

  const useDemoSession = async () => {
    sessionId.value = 'demo'
    localStorage.setItem(STORAGE_KEY, 'demo')
    await initSession()
  }

  return {
    API_BASE,
    sessionId,
    completedStages,
    initSession,
    startNewSession,
    useDemoSession,
  }
}