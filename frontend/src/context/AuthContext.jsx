import React, { createContext, useContext, useState, useEffect } from 'react'
import { login as loginApi, register as registerApi, fetchMe } from '../services/authService'

const AuthContext = createContext(null)
const DEMO_MODE = import.meta.env.VITE_DEMO_MODE !== 'false'
const DEMO_USER = { id:'demo-user', name:'College Demo Student', email:'demo@campusnote.ai', role:'student', semester:'4', department:'AI & Data Science' }

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (DEMO_MODE) {
      localStorage.setItem('campusnote_token','demo-token')
      setUser(DEMO_USER)
      setLoading(false)
      return
    }
    const token = localStorage.getItem('campusnote_token')
    if (!token) { setLoading(false); return }
    fetchMe().then(setUser).catch(() => {
      localStorage.removeItem('campusnote_token')
      localStorage.removeItem('campusnote_user')
    }).finally(() => setLoading(false))
  }, [])

  const login = async (email, password) => {
    if (DEMO_MODE) { setUser(DEMO_USER); localStorage.setItem('campusnote_token','demo-token'); return DEMO_USER }
    const data = await loginApi(email, password)
    localStorage.setItem('campusnote_token', data.access_token)
    const me = await fetchMe(); setUser(me); return me
  }

  const register = async (payload) => {
    if (DEMO_MODE) { setUser({...DEMO_USER, name: payload.name || DEMO_USER.name}); localStorage.setItem('campusnote_token','demo-token'); return user || DEMO_USER }
    const data = await registerApi(payload)
    localStorage.setItem('campusnote_token', data.access_token)
    const me = await fetchMe(); setUser(me); return me
  }

  const logout = () => {
    localStorage.removeItem('campusnote_token'); localStorage.removeItem('campusnote_user')
    if (DEMO_MODE) { setUser(DEMO_USER); return }
    setUser(null); window.location.href = '/login'
  }

  return <AuthContext.Provider value={{ user, loading, login, register, logout, isAdmin: user?.role === 'admin', demoMode: DEMO_MODE }}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
