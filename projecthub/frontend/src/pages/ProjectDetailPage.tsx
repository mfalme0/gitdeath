// ProjectDetail page
import React from 'react'
import { useParams, Link } from 'react-router-dom'
import { useProject, useOpenInEditor } from '../hooks/useProjects'
import { StatusPill, LanguageChips, CommitChart, TodoList, BranchList } from '../components'
import type { ProjectDetail } from '../api'

export function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const projectId = id ? parseInt(id, 10) : null
  const { project, loading, error, refetch } = useProject(projectId)
  const { open, loading: openLoading } = useOpenInEditor()

  if (!projectId) return null

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return 'Unknown'
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  const formatRelativeTime = (dateStr: string | null) => {
    if (!dateStr) return 'Never'
    const date = new Date(dateStr)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    const diffMinutes = Math.floor(diffMs / (1000 * 60))

    if (diffDays > 0) return `${diffDays} day${diffDays !== 1 ? 's' : ''} ago`
    if (diffHours > 0) return `${diffHours} hour${diffHours !== 1 ? 's' : ''} ago`
    if (diffMinutes > 0) return `${diffMinutes} minute${diffMinutes !== 1 ? 's' : ''} ago`
    return 'Just now'
  }

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <span className="loading-spinner" aria-hidden="true" />
        <span className="sr-only">Loading project...</span>
      </div>
    )
  }

  if (error || !project) {
    return (
      <div className="card p-6 text-center text-red-600">
        <p>{error || 'Project not found'}</p>
        <Link to="/" className="btn btn-secondary mt-4">Back to Projects</Link>
      </div>
    )
  }

  return (
    <div>
      {/* Header */}
      <header className="page-header">
        <div>
          <Link to="/" className="btn btn-ghost mb-4">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <line x1="19" y1="12" x2="5" y2="12" />
              <polyline points="12 19 5 12 12 5" />
            </svg>
            Back to Projects
          </Link>
          <div className="detail-header">
            <div>
              <h1 className="detail-title">{project.name}</h1>
              <p className="detail-path">{project.path}</p>
            </div>
            <div className="flex gap-2">
              <StatusPill status={project.status} />
              <button
                className="btn btn-primary"
                onClick={() => open(project.id)}
                disabled={openLoading}
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                  <line x1="16" y1="13" x2="8" y2="13" />
                  <line x1="16" y1="17" x2="8" y2="17" />
                  <polyline points="10 9 9 9 8 9" />
                </svg>
                Open in Editor
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Meta info */}
      <div className="detail-meta">
        {project.current_branch && (
          <div className="chip">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="mr-1 inline" aria-hidden="true">
              <line x1="6" y1="3" x2="6" y2="15" />
              <circle cx="18" cy="12" r="3" />
            </svg>
            {project.current_branch}
          </div>
        )}
        {project.remote_url && (
          <a href={project.remote_url} target="_blank" rel="noopener noreferrer" className="chip">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="mr-1 inline" aria-hidden="true">
              <circle cx="18" cy="5" r="3" />
              <circle cx="6" cy="19" r="3" />
              <path d="M13 19a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v5" />
            </svg>
            Remote
          </a>
        )}
        <span className="chip">
          {project.commits_7d} commits (7d)
        </span>
        <span className="chip">
          {project.commits_30d} commits (30d)
        </span>
        {project.is_dirty && (
          <span className="chip" style={{ backgroundColor: '#FEF3C7', color: '#78350F', borderColor: '#FCD34D' }}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="mr-1 inline" aria-hidden="true">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            Uncommitted changes
          </span>
        )}
        {project.ahead > 0 && (
          <span className="chip" style={{ backgroundColor: '#DBEAFE', color: '#1E40AF', borderColor: '#93C5FD' }}>
            {project.ahead} ahead
          </span>
        )}
        {project.behind > 0 && (
          <span className="chip" style={{ backgroundColor: '#FEE2E2', color: '#991B1B', borderColor: '#FCA5A5' }}>
            {project.behind} behind
          </span>
        )}
      </div>

      {/* Summary */}
      {project.summary && (
        <section className="detail-section">
          <h2 className="detail-section-title">Summary</h2>
          <div className="card p-4">
            <p>{project.summary}</p>
          </div>
        </section>
      )}

      {/* Commit activity chart */}
      <section className="detail-section">
        <h2 className="detail-section-title">Commit Activity (12 weeks)</h2>
        <div className="card p-4">
          <CommitChart data={project.daily_commits} />
        </div>
      </section>

      {/* Tabs for different sections */}
      <div className="border-t">
        <Tabs>
          <TabPanel label="README" icon={ReadmeIcon}>
            {project.has_readme ? (
              <div className="card p-4">
                {project.readme_excerpt ? (
                  <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', fontSize: 'var(--text-sm)', lineHeight: '1.6' }}>
                    {project.readme_excerpt}
                  </pre>
                ) : (
                  <p className="text-muted">README exists but could not be read</p>
                )}
              </div>
            ) : (
              <div className="empty-state">
                <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                  <line x1="16" y1="13" x2="8" y2="13" />
                  <line x1="16" y1="17" x2="8" y2="17" />
                  <polyline points="10 9 9 9 8 9" />
                </svg>
                <p>No README found</p>
              </div>
            )}
          </TabPanel>

          <TabPanel label="TODOs" icon={TodoIcon} badge={project.todos.length}>
            <TodoList todos={project.todos} />
          </TabPanel>

          <TabPanel label="Branches" icon={BranchIcon} badge={project.branches_detail.length}>
            <BranchList branches={project.branches_detail} />
          </TabPanel>

          <TabPanel label="Languages" icon={LanguageIcon} badge={project.languages.length}>
            <div className="card p-4">
              <LanguageChips languages={project.languages} max={20} />
            </div>
          </TabPanel>
        </Tabs>
      </div>
    </div>
  )
}

// Tabs component
function Tabs({ children }: { children: React.ReactNode }) {
  return (
    <div>
      <div className="flex border-b" role="tablist">
        {React.Children.map(children, (child, index) => {
          if (!React.isValidElement(child)) return null
          return React.cloneElement(child as React.ReactElement<any>, { index })
        })}
      </div>
      <div className="pt-4">
        {React.Children.map(children, (child, index) => {
          if (!React.isValidElement(child)) return null
          return React.cloneElement(child as React.ReactElement<any>, { index })
        })}
      </div>
    </div>
  )
}

function TabPanel({ label, icon: Icon, badge, children, index }: any) {
  const [activeIndex, setActiveIndex] = React.useState(0)
  const isActive = activeIndex === index

  return (
    <>
      <button
        role="tab"
        aria-selected={isActive}
        aria-controls={`panel-${index}`}
        id={`tab-${index}`}
        className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
          isActive
            ? 'border-accent text-accent'
            : 'border-transparent text-muted hover:text-text'
        }`}
        onClick={() => setActiveIndex(index)}
      >
        <Icon className="w-4 h-4" aria-hidden="true" />
        {label}
        {badge !== undefined && badge > 0 && (
          <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-page text-muted">
            {badge}
          </span>
        )}
      </button>
      <div
        role="tabpanel"
        id={`panel-${index}`}
        aria-labelledby={`tab-${index}`}
        hidden={!isActive}
      >
        {isActive && children}
      </div>
    </>
  )
}

// Icons
function ReadmeIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <line x1="16" y1="13" x2="8" y2="13" />
      <line x1="16" y1="17" x2="8" y2="17" />
      <polyline points="10 9 9 9 8 9" />
    </svg>
  )
}

function TodoIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <line x1="9" y1="11" x2="9" y2="17" />
      <line x1="15" y1="11" x2="15" y2="17" />
      <path d="M21 11V7a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v4" />
    </svg>
  )
}

function BranchIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <line x1="6" y1="3" x2="6" y2="15" />
      <circle cx="18" cy="12" r="3" />
    </svg>
  )
}

function LanguageIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <polyline points="4 7 4 4 20 4 20 7" />
      <line x1="9" y1="20" x2="15" y2="20" />
      <line x1="12" y1="4" x2="12" y2="20" />
    </svg>
  )
}