// LanguageChips component
import type { Language, LanguageStats } from '../api'

type LanguageChipData = Language | LanguageStats

interface LanguageChipsProps {
  languages: LanguageChipData[]
  max?: number
}

export function LanguageChips({ languages, max = 5 }: LanguageChipsProps) {
  const displayLangs = languages.slice(0, max)
  const remaining = languages.length - max

  return (
    <div className="flex flex-wrap gap-2">
      {displayLangs.map(lang => (
        <span key={lang.name} className="chip" title={`${lang.percentage}% (${'lines' in lang ? lang.lines : lang.total_lines} lines)`}>
          {lang.name}
        </span>
      ))}
      {remaining > 0 && (
        <span className="chip text-muted">+{remaining} more</span>
      )}
    </div>
  )
}