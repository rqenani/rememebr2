import React, { useEffect, useState } from 'react'
import { api } from './api'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'

export default function App() {
  const [me, setMe] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.me().then(setMe).catch(() => setMe(null)).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="p-10">Duke ngarkuar...</div>
  if (!me) return <Login />

  return <Dashboard me={me} />
}
