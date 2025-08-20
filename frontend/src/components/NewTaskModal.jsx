import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function NewTaskModal({ open, onClose, onCreated }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState('normal')
  const [assigneeId, setAssigneeId] = useState(null)
  const [labels, setLabels] = useState('')
  const [users, setUsers] = useState([])

  useEffect(() => {
    if (open) api.users().then(setUsers)
  }, [open])

  if (!open) return null
  const submit = async () => {
    const data = { title, description, priority, assignee_id: assigneeId ? Number(assigneeId) : null, labels }
    const t = await api.tasks.create(data)
    onCreated(t)
    onClose()
  }
  return (
    <div className="fixed inset-0 bg-black/40 grid place-items-center">
      <div className="card w-full max-w-lg">
        <div className="flex items-center justify-between">
          <div className="text-lg font-semibold">Detyrë e re</div>
          <button onClick={onClose}>✕</button>
        </div>
        <div className="mt-3 space-y-3">
          <input className="w-full bg-slate-800 rounded-xl px-3 py-2" placeholder="Titulli" value={title} onChange={e=>setTitle(e.target.value)} />
          <textarea className="w-full bg-slate-800 rounded-xl px-3 py-2" placeholder="Përshkrimi" value={description} onChange={e=>setDescription(e.target.value)} />
          <div className="flex gap-3">
            <select value={priority} onChange={e=>setPriority(e.target.value)} className="bg-slate-800 rounded-xl px-3 py-2">
              <option value="low">Low</option>
              <option value="normal">Normal</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
            <select value={assigneeId || ''} onChange={e=>setAssigneeId(e.target.value)} className="bg-slate-800 rounded-xl px-3 py-2 flex-1">
              <option value="">Pa përgjegjës</option>
              {users.map(u => <option key={u.id} value={u.id}>{u.name}</option>)}
            </select>
          </div>
          <input className="w-full bg-slate-800 rounded-xl px-3 py-2" placeholder="Etiketa, p.sh. bug, klient, urgjent" value={labels} onChange={e=>setLabels(e.target.value)} />
          <div className="flex justify-end">
            <button onClick={submit} className="btn btn-primary">Krijo</button>
          </div>
        </div>
      </div>
    </div>
  )
}
