import axios from 'axios'

// Empty baseURL keeps the frontend and FastAPI demo on the same Vercel domain.
// Set VITE_API_URL only when you intentionally point the UI at a separate backend.
export const API_BASE_URL = import.meta.env.VITE_API_URL || ''

const api = axios.create({ baseURL: API_BASE_URL })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('campusnote_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export default api
