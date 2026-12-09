// ProjectCard component
import { Link } from 'react-router-dom'
import type { ProjectListItem } from '../api'

interface ProjectCardProps {
  project: ProjectListItem
}

const statusClasses: Record<string, string> = {
  active: 'status-active',
  idle: 'status-idle',
  stale: 'status-stale',
  unknown: 'status-unknown',
}

export function ProjectCard({ project }: ProjectCardProps) {
  const statusClass = statusClasses[project.status] || 'status-unknown'

  // Format last commit time
  const getLastCommitAge = (dateStr: string | null) => {
    if (!dateStr) return 'Never'
    const date = new Date(dateStr)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    const diffMinutes = Math.floor(diffMs / (1000 * 60))

    if (diffDays > 0) return `${diffDays}d ago`
    if (diffHours > 0) return `${diffHours}h ago`
    if (diffMinutes > 0) return `${diffMinutes}m ago`
    return 'Just now'
  }

  return (
    <article className="card project-card">
      <Link to={`/projects/${project.id}`} className="block">
        <header className="project-card-header">
          <div>
            <h3 className="project-name">{project.name}</h3>
            <p className="project-path">{project.path}</p>
          </div>
          <span className={`status-pill ${statusClass}`}>
            {project.status}
          </span>
        </header>

        {project.readme_excerpt && (
          <p className="project-summary">{project.readme_excerpt}</p>
        )}

        <div className="project-meta">
          {project.languages.slice(0, 3).map(lang => (
            <span key={lang.name} className="chip">{lang.name}</span>
          ))}
          {project.current_branch && (
            <span className="chip">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="mr-1 inline">
                <line x1="6" y1="3" x2="6" y2="15" />
                <circle cx="18" cy="12" r="3" />
              </svg>
              {project.current_branch}
            </span>
          )}
        </div>

        <footer className="project-footer">
          <span className="project-footer-item">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <circle cx="12" cy="12" r="10" />
              <polyline points="12 6 12 12 16 14" />
            </svg>
            {getLastCommitAge(project.last_commit_date)}
          </span>
          {project.todo_count > 0 && (
            <span className="project-footer-item">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                <line x1="9" y1="11" x2="9" y2="17" />
                <line x1="15" y1="11" x2="15" y2="17" />
                <path d="M21 11V7a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v4" />
              </svg>
              {project.todo_count}
            </span>
          )}
        </footer>
      </Link>
    </article>
  )
}