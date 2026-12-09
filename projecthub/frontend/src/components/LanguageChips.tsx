// LanguageChips component
import type { Language } from '../api'

interface LanguageChipsProps {
  languages: Language[]
  max?: number
}

export function LanguageChips({ languages, max = 5 }: LanguageChipsProps) {
  const displayLangs = languages.slice(0, max)
  const remaining = languages.length - max

  return (
    <div className="flex flex-wrap gap-2">
      {displayLangs.map(lang => (
        <span key={lang.name} className="chip" title={`${lang.percentage}% (${lang.lines} lines)`}>
          {lang.name}
        </span>
      ))}
      {remaining > 0 && (
        <span className="chip text-muted">+{remaining} more</span>
      )}
    </div>
  )
}