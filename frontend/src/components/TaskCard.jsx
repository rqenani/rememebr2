import React from 'react'

export default function TaskCard({ task, onClick }) {
  const badge = (text, cls) => <span className={`px-2 py-1 rounded-lg text-xs ${cls}`}>{text}</span>
  const statusClr = {
    open: 'bg-blue-500/20 text-blue-300',
    in_progress: 'bg-yellow-500/20 text-yellow-300',
    blocked: 'bg-rose-500/20 text-rose-300',
    done: 'bg-emerald-500/20 text-emerald-300'
  }[task.status] || 'bg-slate-700 text-slate-300'

  const prClr = {
    low: 'bg-slate-600 text-slate-200',
    normal: 'bg-slate-600 text-slate-200',
    high: 'bg-orange-500/20 text-orange-300',
    urgent: 'bg-red-500/20 text-red-300'
  }[task.priority] || 'bg-slate-600 text-slate-200'

  return (
    <div onClick={onClick} className="card hover:bg-slate-900 cursor-pointer">
      <div className="flex items-center justify-between">
        <div className="font-medium">{task.title}</div>
        {badge(task.status.replace('_',' '), statusClr)}
      </div>
      {task.description && <div className="text-sm text-slate-400 mt-1 line-clamp-2">{task.description}</div>}
      <div className="flex items-center gap-2 mt-3">
        {badge(task.priority, prClr)}
        {task.labels && task.labels.split(',').slice(0,3).map(l => <span key={l} className="text-xs text-slate-400">#{l.trim()}</span>)}
      </div>
    </div>
  )
}
