// NeedsAttention page
import { useProjects, useStats } from '../hooks/useProjects'
import { ProjectCard, StatusPill } from '../components'
import type { ProjectListItem } from '../api'

export function NeedsAttentionPage() {
  const { projects, loading, error } = useProjects()
  const { stats } = useStats()

  // Filter projects needing attention
  const staleProjects = projects.filter(p => p.status === 'stale')
  const dirtyProjects = projects.filter(p => p.is_dirty)
  const noReadmeProjects = projects.filter(p => !p.has_readme)
  const manyTodosProjects = projects.filter(p => p.todo_count > 20).sort((a, b) => b.todo_count - a.todo_count)

  const sections = [
    {
      id: 'stale',
      title: 'Stale Projects',
      description: 'No commits in 14+ days',
      count: staleProjects.length,
      projects: staleProjects,
      icon: StaleIcon,
    },
    {
      id: 'dirty',
      title: 'Dirty Working Trees',
      description: 'Uncommitted changes',
      count: dirtyProjects.length,
      projects: dirtyProjects,
      icon: DirtyIcon,
    },
    {
      id: 'no-readme',
      title: 'Missing README',
      description: 'No README file found',
      count: noReadmeProjects.length,
      projects: noReadmeProjects,
      icon: NoReadmeIcon,
    },
    {
      id: 'many-todos',
      title: 'Many TODOs',
      description: 'More than 20 open TODOs',
      count: manyTodosProjects.length,
      projects: manyTodosProjects,
      icon: ManyTodosIcon,
    },
  ]

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <span className="loading-spinner" aria-hidden="true" />
        <span className="sr-only">Loading...</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="card p-6 text-center text-red-600">
        <p>Error: {error}</p>
      </div>
    )
  }

  const totalAttention = staleProjects.length + dirtyProjects.length + noReadmeProjects.length + manyTodosProjects.length

  return (
    <div>
      <header className="page-header">
        <div>
          <h1 className="page-title">Needs Attention</h1>
          <p className="text-muted">Projects that need your attention</p>
        </div>
        <div className="card stat-card" style={{ minWidth: '160px' }}>
          <div className="stat-value" style={{ color: 'var(--color-accent)' }}>{totalAttention}</div>
          <div className="stat-label">Total Items</div>
        </div>
      </header>

      {sections.map(section => (
        <section key={section.id} className="mb-10" aria-labelledby={`section-${section.id}`}>
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <section.icon className="w-6 h-6" style={{ color: 'var(--color-accent)' }} aria-hidden="true" />
              <div>
                <h2 id={`section-${section.id}`} className="text-lg font-semibold">{section.title}</h2>
                <p className="text-sm text-muted">{section.description}</p>
              </div>
            </div>
            <span className="status-pill status-stale">{section.count}</span>
          </div>

          {section.projects.length === 0 ? (
            <div className="card p-6 text-center text-muted">
              <p>No projects in this category ✓</p>
            </div>
          ) : (
            <div className="project-grid" role="list" aria-label={section.title}>
              {section.projects.map(project => (
                <ProjectCard key={project.id} project={project} />
              ))}
            </div>
          )}
        </section>
      ))}

      {totalAttention === 0 && (
        <div className="empty-state">
          <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
            <polyline points="22 4 12 14.01 9 11.01" />
          </svg>
          <h2 className="text-xl font-semibold mb-2">All caught up!</h2>
          <p className="text-muted">No projects need attention right now.</p>
        </div>
      )}
    </div>
  )
}

// Icons
function StaleIcon({ className, style }: { className?: string; style?: React.CSSProperties }) {
  return (
    <svg className={className} style={style} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <circle cx="12" cy="12" r="10" />
      <polyline points="12 6 12 12 16 14" />
    </svg>
  )
}

function DirtyIcon({ className, style }: { className?: string; style?: React.CSSProperties }) {
  return (
    <svg className={className} style={style} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z" />
    </svg>
  )
}

function NoReadmeIcon({ className, style }: { className?: string; style?: React.CSSProperties }) {
  return (
    <svg className={className} style={style} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <line x1="16" y1="13" x2="8" y2="13" />
      <line x1="16" y1="17" x2="8" y2="17" />
      <polyline points="10 9 9 9 8 9" />
      <line x1="12" y1="8" x2="12" y2="12" />
    </svg>
  )
}

function ManyTodosIcon({ className, style }: { className?: string; style?: React.CSSProperties }) {
  return (
    <svg className={className} style={style} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <line x1="9" y1="11" x2="9" y2="17" />
      <line x1="15" y1="11" x2="15" y2="17" />
      <path d="M21 11V7a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v4" />
      <line x1="9" y1="7" x2="15" y2="7" />
    </svg>
  )
}