import React, { useEffect, useState } from 'react'
import { Pencil, Plus, Trash2, X } from 'lucide-react'
import { createSubject, deleteSubject, listSubjects, updateSubject } from '../../services/subjectService'

export default function AdminSubjectsPage() {
  const [subjects, setSubjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(null)

  const load = () => {
    setLoading(true)
    listSubjects().then(setSubjects).catch(() => setError('Unable to load subjects.')).finally(() => setLoading(false))
  }

  useEffect(load, [])

  const save = async (payload) => {
    try {
      if (editing?.id) await updateSubject(editing.id, payload)
      else await createSubject(payload)
      setEditing(null)
      load()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Unable to save subject.')
    }
  }

  const remove = async (id) => {
    if (!window.confirm('Delete this subject and its units?')) return
    try {
      await deleteSubject(id)
      setSubjects((current) => current.filter((subject) => subject.id !== id))
    } catch (err) {
      setError(err?.response?.data?.detail || 'Unable to delete subject.')
    }
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="max-w-6xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-6">
          <div><h1 className="text-2xl font-bold">Subjects & Units</h1><p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Organize the academic context used by CampusNote AI.</p></div>
          <button onClick={() => setEditing({})} className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-accent-500 hover:bg-accent-600 text-white text-sm font-semibold"><Plus size={16} /> Add Subject</button>
        </div>
        {error && <div className="mb-4 text-sm text-red-600 bg-red-50 dark:bg-red-500/10 rounded-lg px-3 py-2">{error}</div>}
        <div className="grid gap-4 md:grid-cols-2">
          {loading ? <div className="text-sm text-gray-400">Loading subjects...</div> : subjects.length === 0 ? <div className="text-sm text-gray-400">No subjects created yet.</div> : subjects.map((subject) => (
            <article key={subject.id} className="rounded-2xl border border-gray-200 dark:border-navy-800 bg-white dark:bg-navy-900 p-5">
              <div className="flex items-start justify-between gap-4"><div><h2 className="font-semibold">{subject.name}</h2><p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{subject.code || 'No course code'}{subject.semester ? ` · Semester ${subject.semester}` : ''}</p></div><div className="flex items-center gap-3"><button onClick={() => setEditing(subject)} title="Edit subject" className="text-gray-400 hover:text-accent-500"><Pencil size={16} /></button><button onClick={() => remove(subject.id)} title="Delete subject" className="text-gray-400 hover:text-red-500"><Trash2 size={16} /></button></div></div>
              <div className="flex flex-wrap gap-2 mt-5">{(subject.units || []).length ? subject.units.map((unit) => <span key={unit.id} className="rounded-full bg-gray-100 dark:bg-navy-800 px-3 py-1 text-xs text-gray-600 dark:text-gray-300">{unit.name}</span>) : <span className="text-xs text-gray-400">No units added</span>}</div>
            </article>
          ))}
        </div>
      </div>
      {editing && <SubjectModal subject={editing} onClose={() => setEditing(null)} onSave={save} />}
    </div>
  )
}

function SubjectModal({ subject, onClose, onSave }) {
  const [name, setName] = useState(subject.name || '')
  const [code, setCode] = useState(subject.code || '')
  const [semester, setSemester] = useState(subject.semester || '')
  return <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 px-4"><form onSubmit={(event) => { event.preventDefault(); onSave({ name, code, semester }) }} className="bg-white dark:bg-navy-900 rounded-2xl w-full max-w-md p-6 space-y-4"><div className="flex items-center justify-between"><h2 className="font-semibold text-lg">{subject.id ? 'Edit Subject' : 'Add Subject'}</h2><button type="button" onClick={onClose}><X size={18} className="text-gray-400" /></button></div><Field label="Subject name" value={name} onChange={setName} placeholder="Data Structures" required /><Field label="Course code" value={code} onChange={setCode} placeholder="CS204" /><Field label="Semester" value={semester} onChange={setSemester} placeholder="4" /><button type="submit" disabled={!name.trim()} className="w-full py-2.5 rounded-xl bg-accent-500 hover:bg-accent-600 disabled:opacity-60 text-white font-semibold text-sm">Save Subject</button></form></div>
}

function Field({ label, value, onChange, placeholder, required }) {
  return <label className="block"><span className="text-xs font-medium text-gray-500 mb-1 block">{label}</span><input required={required} value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-navy-700 bg-white dark:bg-navy-800 text-sm focus:outline-none focus:ring-2 focus:ring-accent-500" /></label>
}
