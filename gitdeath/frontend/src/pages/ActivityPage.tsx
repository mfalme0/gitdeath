// Activity page
import { useLanguageStats } from '../hooks/useProjects'
import { LanguageChips } from '../components'

export function ActivityPage() {
  const { stats, loading, error } = useLanguageStats()

  return (
    <div>
      <header className="page-header">
        <h1 className="page-title">Activity</h1>
        <p className="text-muted">Language breakdown across all projects</p>
      </header>

      {loading ? (
        <div className="flex justify-center py-12">
          <span className="loading-spinner" aria-hidden="true" />
        </div>
      ) : error ? (
        <div className="card p-6 text-center text-red-600">
          <p>Error: {error}</p>
        </div>
      ) : stats.length === 0 ? (
        <div className="empty-state">
          <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
            <polyline points="4 7 4 4 20 4 20 7" />
            <line x1="9" y1="20" x2="15" y2="20" />
            <line x1="12" y1="4" x2="12" y2="20" />
          </svg>
          <h2 className="text-xl font-semibold mb-2">No language data</h2>
          <p className="text-muted">Scan some repositories to see language statistics.</p>
        </div>
      ) : (
        <section className="card p-6" aria-labelledby="languages-heading">
          <h2 id="languages-heading" className="detail-section-title mb-4">Languages by Lines of Code</h2>
          <LanguageChips languages={stats} max={20} />
          
          <div className="mt-6 overflow-auto">
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 'var(--text-sm)' }}>
              <thead>
                <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--color-border)' }}>
                  <th style={{ padding: 'var(--space-3)', fontWeight: 600 }}>Language</th>
                  <th style={{ padding: 'var(--space-3)', fontWeight: 600, textAlign: 'right' }}>Lines</th>
                  <th style={{ padding: 'var(--space-3)', fontWeight: 600, textAlign: 'right' }}>Projects</th>
                  <th style={{ padding: 'var(--space-3)', fontWeight: 600, textAlign: 'right' }}>Percentage</th>
                </tr>
              </thead>
              <tbody>
                {stats.map((lang, i) => (
                  <tr key={lang.name} style={{ borderBottom: i < stats.length - 1 ? '1px solid var(--color-border)' : 'none' }}>
                    <td style={{ padding: 'var(--space-3)' }}>
                      <span className="chip">{lang.name}</span>
                    </td>
                    <td style={{ padding: 'var(--space-3)', textAlign: 'right', fontFamily: 'monospace' }}>
                      {lang.total_lines.toLocaleString()}
                    </td>
                    <td style={{ padding: 'var(--space-3)', textAlign: 'right' }}>
                      {lang.project_count}
                    </td>
                    <td style={{ padding: 'var(--space-3)', textAlign: 'right' }}>
                      {lang.percentage}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}