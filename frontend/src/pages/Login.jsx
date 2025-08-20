import React, { useState } from 'react'
import { api } from '../api'

export default function Login() {
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [err, setErr] = useState('')

  const submit = async () => {
    try {
      setErr('')
      if (mode === 'register') {
        await api.register({ name, email, password })
      } else {
        await api.login({ email, password })
      }
      window.location.reload()
    } catch (e) {
      setErr('Nuk u krye: ' + (e.message || 'gabim'))
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="card max-w-md w-full space-y-6">
        <div className="text-center">
          <h1 className="text-3xl font-bold">RememberX</h1>
          <p className="text-slate-400 mt-2">Hyr me Google ose email/fjalëkalim.</p>
        </div>

        <button className="btn btn-primary w-full" onClick={() => api.googleLogin()}>
          Vazhdo me Google
        </button>

        <div className="text-center text-slate-500">— ose —</div>

        <div className="space-y-3">
          {mode === 'register' && (
            <input placeholder="Emri" className="w-full bg-slate-800 rounded-xl px-3 py-2" value={name} onChange={e=>setName(e.target.value)} />
          )}
          <input placeholder="Email" className="w-full bg-slate-800 rounded-xl px-3 py-2" value={email} onChange={e=>setEmail(e.target.value)} />
          <input placeholder="Fjalëkalim" type="password" className="w-full bg-slate-800 rounded-xl px-3 py-2" value={password} onChange={e=>setPassword(e.target.value)} />
          {err && <div className="text-rose-400 text-sm">{err}</div>}
          <button className="btn btn-primary w-full" onClick={submit}>
            {mode === 'register' ? 'Krijo llogari' : 'Hyr'}
          </button>
          <div className="text-sm text-slate-400 text-center">
            {mode === 'register' ? 'Ke llogari?' : 'I ri këtu?'}{' '}
            <button className="underline" onClick={()=>setMode(mode==='register'?'login':'register')}>
              {mode === 'register' ? 'Hyr këtu' : 'Regjistrohu'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
