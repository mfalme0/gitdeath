// Projects page
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useProjects, useStats, useFolders, useScanStatus, useLanguageStats } from '../hooks/useProjects'
import { ProjectCard, StatusPill, LanguageChips } from '../components'
import type { ProjectListItem } from '../api'

const STATUS_OPTIONS = [
  { value: 'all', label: 'All' },
  { value: 'active', label: 'Active' },
  { value: 'idle', label: 'Idle' },
  { value: 'stale', label: 'Stale' },
] as const

export function ProjectsPage() {
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'idle' | 'stale'>('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [debouncedQuery, setDebouncedQuery] = useState('')

  // Debounce search
  const { projects, loading, error, refetch, totalCount } = useProjects({
    status: statusFilter === 'all' ? undefined : statusFilter,
    q: debouncedQuery || undefined,
  })

  const { stats, loading: statsLoading } = useStats()
  const { folders, addFolder } = useFolders()
  const { status: scanStatus, triggerScan } = useScanStatus()
  const { stats: languageStats } = useLanguageStats()

  // Filter projects by status for counts
  const statusCounts = {
    all: projects.length,
    active: projects.filter(p => p.status === 'active').length,
    idle: projects.filter(p => p.status === 'idle').length,
    stale: projects.filter(p => p.status === 'stale').length,
  }

  const handleSearch = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setSearchQuery(value)
    // Debounce
    setTimeout(() => setDebouncedQuery(value), 300)
  }

  const handleAddFolder = async () => {
    const path = prompt('Enter folder path to watch:')
    if (path) {
      try {
        await addFolder(path)
        refetch()
      } catch (e) {
        alert(e instanceof Error ? e.message : 'Failed to add folder')
      }
    }
  }

  return (
    <div>
      {/* Header */}
      <header className="page-header">
        <div>
          <h1 className="page-title">Projects</h1>
          <p className="text-muted">All your git repositories at a glance</p>
        </div>
        <div className="flex gap-2">
          <button
            className="btn btn-primary"
            onClick={handleAddFolder}
            disabled={scanStatus.is_running}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <line x1="12" y1="5" x2="12" y2="19" />
              <line x1="5" y1="12" x2="19" y2="12" />
            </svg>
            Add Folder
          </button>
          <button
            className="btn btn-primary"
            onClick={triggerScan}
            disabled={scanStatus.is_running}
          >
            {scanStatus.is_running ? (
              <>
                <span className="loading-spinner" aria-hidden="true" />
                Scanning...
              </>
            ) : (
              <>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                  <polyline points="23 4 23 10 17 10" />
                  <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
                </svg>
                Rescan Now
              </>
            )}
          </button>
        </div>
      </header>

      {/* Watched folders chips */}
      {folders.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-6" role="group" aria-label="Watched folders">
          {folders.map(folder => (
            <span key={folder.id} className="chip">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="mr-1 inline" aria-hidden="true">
                <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
              </svg>
              {folder.path.split('/').pop() || folder.path}
            </span>
          ))}
        </div>
      )}

      {/* Search */}
      <div className="mb-6">
        <label htmlFor="search" className="sr-only">Search projects</label>
        <input
          id="search"
          type="search"
          className="input"
          placeholder="Search projects..."
          value={searchQuery}
          onChange={handleSearch}
          aria-describedby="search-hint"
        />
        <div id="search-hint" className="sr-only">
          Type to filter projects by name or path
        </div>
      </div>

      {/* Stat cards */}
      <div className="stats-grid" role="region" aria-label="Statistics">
        <div className="card stat-card">
          <div className="stat-value">{stats?.projects_tracked ?? 0}</div>
          <div className="stat-label">Projects Tracked</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{stats?.committed_this_week ?? 0}</div>
          <div className="stat-label">Committed This Week</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{stats?.stale_count ?? 0}</div>
          <div className="stat-label">Stale (14+ days)</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{stats?.total_todos ?? 0}</div>
          <div className="stat-label">Open TODOs</div>
        </div>
      </div>

      {/* Filter tabs */}
      <div className="filter-tabs" role="tablist" aria-label="Filter by status">
        {STATUS_OPTIONS.map(opt => (
          <button
            key={opt.value}
            role="tab"
            aria-selected={statusFilter === opt.value}
            aria-controls={`panel-${opt.value}`}
            id={`tab-${opt.value}`}
            className={`filter-tab ${statusFilter === opt.value ? 'active' : ''}`}
            onClick={() => setStatusFilter(opt.value)}
          >
            {opt.label}
            <span className="filter-tab-count">{statusCounts[opt.value]}</span>
          </button>
        ))}
      </div>

      {/* Project grid */}
      {loading ? (
        <div className="flex justify-center py-12">
          <span className="loading-spinner" aria-hidden="true" />
          <span className="sr-only">Loading projects...</span>
        </div>
      ) : error ? (
        <div className="card p-6 text-center text-red-600">
          <p>Error: {error}</p>
          <button className="btn btn-secondary mt-4" onClick={refetch}>Retry</button>
        </div>
      ) : projects.length === 0 ? (
        <div className="empty-state">
          <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
          </svg>
          <h2 className="text-xl font-semibold mb-2">No projects found</h2>
          <p className="text-muted mb-4">
            {folders.length === 0
              ? 'Add a watched folder to get started'
              : 'No git repositories found in watched folders'}
          </p>
          {folders.length === 0 && (
            <button className="btn btn-primary" onClick={handleAddFolder}>
              Add Folder
            </button>
          )}
        </div>
      ) : (
        <div className="project-grid" role="list" aria-label="Projects">
          {projects.map(project => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      )}

      {/* Language stats */}
      {languageStats.length > 0 && (
        <section className="mt-12" aria-labelledby="languages-heading">
          <h2 id="languages-heading" className="detail-section-title">Languages</h2>
          <div className="card p-4">
            <LanguageChips languages={languageStats} max={10} />
          </div>
        </section>
      )}
    </div>
  )
}