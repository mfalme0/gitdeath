// BranchList component
import type { Branch } from '../api'

interface BranchListProps {
  branches: Branch[]
}

export function BranchList({ branches }: BranchListProps) {
  if (!branches.length) {
    return (
      <div className="empty-state">
        <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
          <line x1="6" y1="3" x2="6" y2="15" />
          <circle cx="18" cy="12" r="3" />
        </svg>
        <p>No branches</p>
      </div>
    )
  }

  return (
    <ul className="branch-list" role="list">
      {branches.map(branch => (
        <li key={branch.name} className={`branch-item ${branch.is_current ? 'current' : ''}`}>
          <span className="branch-name">{branch.name}{branch.is_current && ' (current)'}</span>
          <span className="branch-meta">
            {branch.is_current && (
              <span className="status-pill status-active">Current</span>
            )}
          </span>
        </li>
      ))}
    </ul>
  )
}