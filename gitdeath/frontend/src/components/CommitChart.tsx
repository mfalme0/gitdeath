// CommitChart component - inline SVG bar chart
import type { DailyCommit } from '../api'

interface CommitChartProps {
  data: DailyCommit[]
  height?: number
}

export function CommitChart({ data, height = 160 }: CommitChartProps) {
  if (!data.length) {
    return (
      <div className="empty-state" style={{ height }}>
        <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
        </svg>
        <p>No commit data</p>
      </div>
    )
  }

  // Get last 84 days (12 weeks)
  const chartData = data.slice(-84)
  const maxCount = Math.max(...chartData.map(d => d.count), 1)
  const barWidth = Math.max(2, Math.floor(100 / chartData.length) - 1)
  const gap = 1

  // Group by week for tooltip
  const getWeekLabel = (dateStr: string) => {
    const date = new Date(dateStr + 'T00:00:00')
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  }

  return (
    <div className="commit-chart" style={{ height }} role="img" aria-label="Commit activity over 12 weeks">
      <svg width="100%" height="100%" style={{ display: 'block' }}>
        <defs>
          <linearGradient id="chart-gradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#0F766E" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#0F766E" stopOpacity="0.3" />
          </linearGradient>
        </defs>
        <g className="chart-bars">
          {chartData.map((day, index) => {
            const barHeight = (day.count / maxCount) * (height - 20)
            const x = index * (barWidth + gap)
            const y = height - barHeight - 10

            return (
              <g key={day.date}>
                <rect
                  className="commit-chart-bar"
                  x={x}
                  y={y}
                  width={barWidth}
                  height={Math.max(0, barHeight)}
                  fill="url(#chart-gradient)"
                  rx={1}
                  ry={1}
                />
                <title>{getWeekLabel(day.date)}: {day.count} commit{day.count !== 1 ? 's' : ''}</title>
              </g>
            )
          })}
        </g>
        {/* X-axis labels - show every 7th day (weekly) */}
        <g className="chart-labels" fontSize="10" fill="var(--color-text-muted)">
          {chartData.filter((_, i) => i % 7 === 0).map((day, weekIndex) => {
            const x = weekIndex * 7 * (barWidth + gap) + barWidth / 2
            return (
              <text
                key={day.date}
                x={x}
                y={height - 2}
                textAnchor="middle"
                dominantBaseline="hanging"
              >
                {getWeekLabel(day.date).split(' ')[0]}
              </text>
            )
          })}
        </g>
      </svg>
    </div>
  )
}