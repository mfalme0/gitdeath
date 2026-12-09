// API client for ProjectHub
const API_BASE = '/api'

async function fetchJson<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(error.detail || `HTTP ${response.status}`)
  }

  if (response.status === 204) {
    return {} as T
  }

  return response.json()
}

// Projects
export interface Language {
  name: string
  lines: number
  percentage: number
}

export interface DailyCommit {
  date: string
  count: number
}

export interface Todo {
  id: number
  file: string
  line: number
  kind: string
  text: string
}

export interface Branch {
  name: string
  is_current: boolean
}

export interface ProjectListItem {
  id: number
  name: string
  path: string
  remote_url: string | null
  current_branch: string | null
  branches: string[]
  is_dirty: boolean
  ahead: number
  behind: number
  last_commit_sha: string | null
  last_commit_date: string | null
  last_commit_author: string | null
  last_commit_message: string | null
  commits_7d: number
  commits_30d: number
  commits_90d: number
  status: string
  readme_excerpt: string | null
  has_readme: boolean
  manifest_type: string | null
  manifest_data: string
  scanned_at: string | null
  languages: Language[]
  todo_count: number
}

export interface ProjectDetail extends ProjectListItem {
  daily_commits: DailyCommit[]
  todos: Todo[]
  branches_detail: Branch[]
  summary: string | null
}

export interface Stats {
  projects_tracked: number
  committed_this_week: number
  stale_count: number
  total_todos: number
}

export interface LanguageStats {
  name: string
  total_lines: number
  project_count: number
  percentage: number
}

export interface ScanStatus {
  is_running: boolean
  is_complete: boolean
  total_repos: number
  scanned_repos: number
  current_repo: string | null
  errors: string[]
}

export interface WatchedFolder {
  id: number
  path: string
  enabled: boolean
  added_at: string
}

export interface Config {
  host: string
  port: number
  folders: string[]
  scan_interval_minutes: number
  ignore_globs: string[]
  active_threshold_days: number
  idle_threshold_days: number
  ollama_url: string
  ollama_model: string
  editor_command: string
}

// Project API
export const projectsApi = {
  list: (params?: {
    status?: string
    language?: string
    q?: string
    limit?: number
    offset?: number
  }) => {
    const searchParams = new URLSearchParams()
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          searchParams.append(key, String(value))
        }
      })
    }
    return fetchJson<ProjectListItem[]>(`/projects?${searchParams.toString()}`)
  },

  get: (id: number) => fetchJson<ProjectDetail>(`/projects/${id}`),

  getLanguageStats: () => fetchJson<LanguageStats[]>('/projects/languages/stats'),
}

// Stats API
export const statsApi = {
  get: () => fetchJson<Stats>('/stats'),
  getByStatus: () => fetchJson<Record<string, number>>('/stats/by-status'),
}

// Scan API
export const scanApi = {
  trigger: () => fetchJson<{ message: string }>('/scan', { method: 'POST' }),
  status: () => fetchJson<ScanStatus>('/scan/status'),
  history: (limit = 10) => fetchJson<any[]>(`/scan/history?limit=${limit}`),
}

// Folders API
export const foldersApi = {
  list: () => fetchJson<WatchedFolder[]>('/folders'),
  add: (path: string) => fetchJson<WatchedFolder>('/folders', {
    method: 'POST',
    body: JSON.stringify({ path }),
  }),
  remove: (id: number) => fetchJson<void>(`/folders/${id}`, { method: 'DELETE' }),
}

// Config API
export const configApi = {
  get: () => fetchJson<Config>('/config'),
}

// Open in editor
export const openApi = {
  open: (projectId: number) => fetchJson<{ message: string }>(`/projects/${projectId}/open`, {
    method: 'POST',
  }),
}