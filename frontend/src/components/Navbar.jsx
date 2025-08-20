import React from 'react'
import { api } from '../api'

export default function Navbar({ me, onSearch }) {
  return (
    <div className="flex items-center gap-3 p-4 border-b border-slate-800">
      <div className="text-lg font-semibold">RememberX</div>
      <input onChange={(e)=>onSearch(e.target.value)} placeholder="Kërko detyra..." className="flex-1 bg-slate-800/60 rounded-xl px-3 py-2 focus:outline-none" />
      <div className="flex items-center gap-3">
        <img src={me.avatar} className="w-8 h-8 rounded-full" alt="avatar" />
        <button className="btn" onClick={()=>api.logout().then(()=>window.location.reload())}>Dil</button>
      </div>
    </div>
  )
}
