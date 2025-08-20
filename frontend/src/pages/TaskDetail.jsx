import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function TaskDetail({ taskId, onClose }) {
  const [task, setTask] = useState(null)
  const [comments, setComments] = useState([])
  const [comment, setComment] = useState('')

  useEffect(() => {
    api.tasks.get(taskId).then(setTask)
    api.tasks.comments.list(taskId).then(setComments)
  }, [taskId])

  const addComment = async () => {
    if (!comment.trim()) return
    const c = await api.tasks.comments.add(taskId, comment.trim())
    setComments([...comments, c])
    setComment('')
  }

  if (!task) return null

  return (
    <div className="fixed inset-0 bg-black/40 grid place-items-center">
      <div className="card w-full max-w-2xl">
        <div className="flex justify-between items-center">
          <div className="text-lg font-semibold">Detaje: {task.title}</div>
          <button onClick={onClose}>✕</button>
        </div>
        <div className="mt-3">
          <div className="text-slate-300 whitespace-pre-wrap">{task.description}</div>
        </div>
        <div className="mt-4">
          <div className="text-sm text-slate-400">Statusi: {task.status} • Prioriteti: {task.priority}</div>
        </div>

        <div className="mt-5">
          <div className="font-medium mb-2">Komente</div>
          <div className="space-y-2 max-h-60 overflow-auto">
            {comments.map(c => (
              <div key={c.id} className="bg-slate-800 rounded-xl px-3 py-2 text-sm">
                {c.content}
              </div>
            ))}
          </div>
          <div className="flex gap-2 mt-3">
            <input value={comment} onChange={e=>setComment(e.target.value)} className="flex-1 bg-slate-800 rounded-xl px-3 py-2" placeholder="Shto një koment..." />
            <button onClick={addComment} className="btn btn-primary">Dergo</button>
          </div>
        </div>
      </div>
    </div>
  )
}
