// StatusPill component
interface StatusPillProps {
  status: string
  className?: string
}

const statusClasses: Record<string, string> = {
  active: 'status-active',
  idle: 'status-idle',
  stale: 'status-stale',
  unknown: 'status-unknown',
}

const statusLabels: Record<string, string> = {
  active: 'Active',
  idle: 'Idle',
  stale: 'Stale',
  unknown: 'Unknown',
}

export function StatusPill({ status, className = '' }: StatusPillProps) {
  const statusClass = statusClasses[status] || 'status-unknown'
  const label = statusLabels[status] || 'Unknown'

  return (
    <span className={`status-pill ${statusClass} ${className}`}>
      {label}
    </span>
  )
}