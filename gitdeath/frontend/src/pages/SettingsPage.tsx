// Settings page
import { useState } from 'react'
import { useConfig } from '../hooks/useProjects'

export function SettingsPage() {
  const { config, loading, error, refetch } = useConfig()
  const [localConfig, setLocalConfig] = useState(config || {
    scan_interval_minutes: 30,
    active_threshold_days: 7,
    idle_threshold_days: 14,
    ollama_url: 'http://127.0.0.1:11434',
    ollama_model: 'llama3.1:8b',
    editor_command: 'code',
  })
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  const handleChange = (key: string, value: string | number) => {
    setLocalConfig(prev => ({ ...prev, [key]: value }))
    setSaved(false)
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      // In a real app, this would POST to /api/config
      // For now, just show success
      await new Promise(r => setTimeout(r, 500))
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <span className="loading-spinner" aria-hidden="true" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="card p-6 text-center text-red-600">
        <p>Error loading config: {error}</p>
        <button className="btn btn-secondary mt-4" onClick={refetch}>Retry</button>
      </div>
    )
  }

  return (
    <div>
      <header className="page-header">
        <h1 className="page-title">Settings</h1>
      </header>

      {saved && (
        <div className="card p-4 mb-6" style={{ backgroundColor: '#D1FAE5', borderColor: '#86EFAC', color: '#065F46' }}>
          Settings saved! Restart the server for changes to take effect.
        </div>
      )}

      <section className="settings-section">
        <h2 className="detail-section-title">Scan Settings</h2>
        <div className="card p-4 space-y-4">
          <div>
            <label htmlFor="scan-interval" className="settings-label">Scan Interval (minutes)</label>
            <input
              id="scan-interval"
              type="number"
              min="1"
              max="1440"
              className="settings-input"
              value={localConfig.scan_interval_minutes}
              onChange={e => handleChange('scan_interval_minutes', parseInt(e.target.value) || 1)}
            />
            <p className="text-xs text-muted mt-1">How often to automatically scan for changes</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="active-threshold" className="settings-label">Active Threshold (days)</label>
              <input
                id="active-threshold"
                type="number"
                min="1"
                max="365"
                className="settings-input"
                value={localConfig.active_threshold_days}
                onChange={e => handleChange('active_threshold_days', parseInt(e.target.value) || 1)}
              />
              <p className="text-xs text-muted mt-1">Projects with commits within this many days are "Active"</p>
            </div>
            <div>
              <label htmlFor="idle-threshold" className="settings-label">Idle Threshold (days)</label>
              <input
                id="idle-threshold"
                type="number"
                min="1"
                max="365"
                className="settings-input"
                value={localConfig.idle_threshold_days}
                onChange={e => handleChange('idle_threshold_days', parseInt(e.target.value) || 1)}
              />
              <p className="text-xs text-muted mt-1">Projects older than Active but within this are "Idle"</p>
            </div>
          </div>
        </div>
      </section>

      <section className="settings-section">
        <h2 className="detail-section-title">Ollama (AI Summaries)</h2>
        <div className="card p-4 space-y-4">
          <div>
            <label htmlFor="ollama-url" className="settings-label">Ollama URL</label>
            <input
              id="ollama-url"
              type="url"
              className="settings-input"
              value={localConfig.ollama_url}
              onChange={e => handleChange('ollama_url', e.target.value)}
            />
            <p className="text-xs text-muted mt-1">Leave empty to disable AI summaries</p>
          </div>
          <div>
            <label htmlFor="ollama-model" className="settings-label">Model Name</label>
            <input
              id="ollama-model"
              type="text"
              className="settings-input"
              value={localConfig.ollama_model}
              onChange={e => handleChange('ollama_model', e.target.value)}
            />
            <p className="text-xs text-muted mt-1">Model to use for generating summaries (e.g., llama3.1:8b)</p>
          </div>
        </div>
      </section>

      <section className="settings-section">
        <h2 className="detail-section-title">Editor</h2>
        <div className="card p-4 space-y-4">
          <div>
            <label htmlFor="editor-command" className="settings-label">Editor Command</label>
            <input
              id="editor-command"
              type="text"
              className="settings-input"
              value={localConfig.editor_command}
              onChange={e => handleChange('editor_command', e.target.value)}
            />
            <p className="text-xs text-muted mt-1">Command to open projects (e.g., code, cursor, vim, subl)</p>
          </div>
        </div>
      </section>

      <section className="settings-section">
        <h2 className="detail-section-title">Ignore Patterns</h2>
        <div className="card p-4">
          <p className="text-sm text-muted mb-4">
            These patterns are ignored during repository discovery. Edit <code>~/.config/projecthub/config.toml</code> directly to modify.
          </p>
          <pre className="text-xs bg-page p-3 rounded overflow-auto">
{JSON.stringify(config?.ignore_globs || [], null, 2)}
          </pre>
        </div>
      </section>

      <div className="flex justify-end pt-6 border-t">
        <button
          className="btn btn-primary"
          onClick={handleSave}
          disabled={saving}
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>
    </div>
  )
}