// WatchedFolders page
import { useState } from 'react'
import { useFolders } from '../hooks/useProjects'
import type { WatchedFolder } from '../api'

export function WatchedFoldersPage() {
  const { folders, loading, error, addFolder, removeFolder, refetch } = useFolders()
  const [newFolderPath, setNewFolderPath] = useState('')
  const [adding, setAdding] = useState(false)

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newFolderPath.trim()) return

    setAdding(true)
    try {
      await addFolder(newFolderPath.trim())
      setNewFolderPath('')
    } catch (e) {
      alert(e instanceof Error ? e.message : 'Failed to add folder')
    } finally {
      setAdding(false)
    }
  }

  const handleRemove = async (folder: WatchedFolder) => {
    if (!confirm(`Stop watching "${folder.path}"?`)) return

    try {
      await removeFolder(folder.id)
    } catch (e) {
      alert(e instanceof Error ? e.message : 'Failed to remove folder')
    }
  }

  return (
    <div>
      <header className="page-header">
        <div>
          <h1 className="page-title">Watched Folders</h1>
          <p className="text-muted">Directories to scan for git repositories</p>
        </div>
      </header>

      <form onSubmit={handleAdd} className="card p-4 mb-6">
        <div className="flex gap-3">
          <label htmlFor="folder-path" className="sr-only">Folder path</label>
          <input
            id="folder-path"
            type="text"
            className="input flex-1"
            placeholder="Enter folder path (e.g., ~/projects or /home/user/projects)"
            value={newFolderPath}
            onChange={e => setNewFolderPath(e.target.value)}
            disabled={adding}
          />
          <button type="submit" className="btn btn-primary" disabled={adding || !newFolderPath.trim()}>
            {adding ? (
              <>
                <span className="loading-spinner" aria-hidden="true" />
                Adding...
              </>
            ) : (
              'Add Folder'
            )}
          </button>
        </div>
        <p className="text-xs text-muted mt-2">
          Supports tilde expansion (~). Subdirectories will be recursively scanned for git repositories.
        </p>
      </form>

      {loading ? (
        <div className="flex justify-center py-12">
          <span className="loading-spinner" aria-hidden="true" />
        </div>
      ) : error ? (
        <div className="card p-6 text-center text-red-600">
          <p>Error: {error}</p>
          <button className="btn btn-secondary mt-4" onClick={refetch}>Retry</button>
        </div>
      ) : folders.length === 0 ? (
        <div className="empty-state">
          <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
          </svg>
          <h2 className="text-xl font-semibold mb-2">No watched folders</h2>
          <p className="text-muted mb-4">Add a folder above to start scanning for repositories.</p>
        </div>
      ) : (
        <ul className="folder-list" role="list" aria-label="Watched folders">
          {folders.map(folder => (
            <li key={folder.id} className="folder-item">
              <div className="flex items-center gap-3 flex-1 min-w-0">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                  <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
                </svg>
                <span className="folder-path truncate">{folder.path}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`status-pill ${folder.enabled ? 'status-active' : 'status-idle'}`}>
                  {folder.enabled ? 'Enabled' : 'Disabled'}
                </span>
                <button
                  onClick={() => handleRemove(folder)}
                  className="btn btn-ghost text-red-600 hover:text-red-700"
                  aria-label={`Remove ${folder.path}`}
                >
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                    <polyline points="3 6 5 6 21 6" />
                    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
                  </svg>
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}