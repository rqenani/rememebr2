import React, { useEffect, useMemo, useState } from 'react'
import { api } from '../api'
import Navbar from '../components/Navbar'
import Sidebar from '../components/Sidebar'
import TaskCard from '../components/TaskCard'
import NewTaskModal from '../components/NewTaskModal'
import TaskDetail from './TaskDetail'

export default function Dashboard({ me }) {
  const [filter, setFilter] = useState(null)
  const [q, setQ] = useState('')
  const [tasks, setTasks] = useState([])
  const [openNew, setOpenNew] = useState(false)
  const [selected, setSelected] = useState(null)
  const [notifs, setNotifs] = useState([])

  const load = () => {
    api.tasks.list({ status: filter || undefined, q: q || undefined }).then(setTasks)
    api.notifications.list().then(setNotifs)
  }

  useEffect(() => { load() }, [filter, q])

  const statusCols = useMemo(() => ({
    open: tasks.filter(t => t.status === 'open'),
    in_progress: tasks.filter(t => t.status === 'in_progress'),
    blocked: tasks.filter(t => t.status === 'blocked'),
    done: tasks.filter(t => t.status === 'done'),
  }), [tasks])

  return (
    <div className="min-h-screen grid grid-rows-[auto_1fr]">
      <Navbar me={me} onSearch={setQ} />
      <div className="grid grid-cols-[14rem_1fr]">
        <Sidebar filter={filter} setFilter={setFilter} />
        <div className="p-4">
          <div className="flex items-center justify-between">
            <div className="text-xl font-semibold">Puna ime</div>
            <div className="flex items-center gap-2">
              <button className="btn btn-primary" onClick={()=>setOpenNew(true)}>+ Detyrë</button>
              <div className="relative">
                <button className="btn">🔔</button>
                {notifs.length > 0 && <span className="absolute -top-1 -right-1 bg-red-500 w-4 h-4 rounded-full text-xs grid place-items-center">{notifs.filter(n=>!n.read).length}</span>}
              </div>
            </div>
          </div>
          {/* Kanban-like columns */}
          <div className="grid md:grid-cols-4 gap-4 mt-4">
            {['open','in_progress','blocked','done'].map(col => (
              <div key={col} className="card">
                <div className="font-medium capitalize mb-3">{col.replace('_',' ')}</div>
                <div className="space-y-3">
                  {statusCols[col].map(t => <TaskCard key={t.id} task={t} onClick={()=>setSelected(t.id)} />)}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      <NewTaskModal open={openNew} onClose={()=>setOpenNew(false)} onCreated={(t)=>{ setOpenNew(false); setTasks([...tasks, t]) }} />
      {selected && <TaskDetail taskId={selected} onClose={()=>{ setSelected(null); load(); }} />}
    </div>
  )
}
