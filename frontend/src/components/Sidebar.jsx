import React from 'react'

export default function Sidebar({ filter, setFilter }) {
  const items = [
    { key: null, label: 'Të gjitha' },
    { key: 'open', label: 'Hapura' },
    { key: 'in_progress', label: 'Në punë' },
    { key: 'blocked', label: 'Bllokuar' },
    { key: 'done', label: 'Përfunduar' },
  ]
  return (
    <div className="w-56 p-4 border-r border-slate-800">
      <div className="text-slate-400 uppercase text-xs mb-2">Filtrat</div>
      <div className="space-y-2">
        {items.map(it => (
          <button key={it.key ?? 'all'} onClick={()=>setFilter(it.key)} className={`w-full text-left px-2 py-2 rounded-lg ${filter===it.key ? 'bg-slate-800' : 'hover:bg-slate-900'}`}>
            {it.label}
          </button>
        ))}
      </div>
      <div className="mt-6 text-slate-500 text-xs">Planet: Free, Pro, Team</div>
    </div>
  )
}
