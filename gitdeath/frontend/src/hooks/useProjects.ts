// Custom hooks for ProjectHub
import { useState, useEffect, useCallback } from 'react'
import { projectsApi, statsApi, scanApi, foldersApi, configApi, openApi } from '../api'
import type { ProjectListItem, ProjectDetail, Stats, LanguageStats, ScanStatus, WatchedFolder, Config } from '../api'

// Projects hook
export function useProjects(filters?: {
  status?: string
  language?: string
  q?: string
}) {
  const [projects, setProjects] = useState<ProjectListItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [totalCount, setTotalCount] = useState(0)

  const fetchProjects = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await projectsApi.list(filters)
      setProjects(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch projects')
    } finally {
      setLoading(false)
    }
  }, [filters?.status, filters?.language, filters?.q])

  useEffect(() => {
    fetchProjects()
  }, [fetchProjects])

  return { projects, loading, error, refetch: fetchProjects, totalCount }
}

// Project detail hook
export function useProject(id: number | null) {
  const [project, setProject] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchProject = useCallback(async () => {
    if (!id) return
    setLoading(true)
    setError(null)
    try {
      const data = await projectsApi.get(id)
      setProject(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch project')
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => {
    fetchProject()
  }, [fetchProject])

  return { project, loading, error, refetch: fetchProject }
}

// Stats hook
export function useStats() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchStats = useCallback(async () => {
    setLoading(true)
    try {
      const data = await statsApi.get()
      setStats(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch stats')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchStats()
  }, [fetchStats])

  return { stats, loading, error, refetch: fetchStats }
}

// Language stats hook
export function useLanguageStats() {
  const [stats, setStats] = useState<LanguageStats[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchStats = useCallback(async () => {
    setLoading(true)
    try {
      const data = await projectsApi.getLanguageStats()
      setStats(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch language stats')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchStats()
  }, [fetchStats])

  return { stats, loading, error, refetch: fetchStats }
}

// Scan status hook
export function useScanStatus(pollInterval = 2000) {
  const [status, setStatus] = useState<ScanStatus>({
    is_running: false,
    is_complete: false,
    total_repos: 0,
    scanned_repos: 0,
    current_repo: null,
    errors: [],
  })
  const [polling, setPolling] = useState(false)

  const fetchStatus = useCallback(async () => {
    try {
      const data = await scanApi.status()
      setStatus(data)
      return data.is_running
    } catch {
      return false
    }
  }, [])

  useEffect(() => {
    let interval: ReturnType<typeof setInterval>

    const startPolling = async () => {
      const isRunning = await fetchStatus()
      if (isRunning) {
        setPolling(true)
        interval = setInterval(async () => {
          const running = await fetchStatus()
          if (!running) {
            clearInterval(interval)
            setPolling(false)
          }
        }, pollInterval)
      }
    }

    startPolling()

    return () => {
      if (interval) clearInterval(interval)
    }
  }, [fetchStatus, pollInterval])

  const triggerScan = useCallback(async () => {
    await scanApi.trigger()
    setPolling(true)
    // Force immediate status check
    await fetchStatus()
  }, [fetchStatus])

  return { status, polling, triggerScan, refresh: fetchStatus }
}

// Folders hook
export function useFolders() {
  const [folders, setFolders] = useState<WatchedFolder[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchFolders = useCallback(async () => {
    setLoading(true)
    try {
      const data = await foldersApi.list()
      setFolders(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch folders')
    } finally {
      setLoading(false)
    }
  }, [])

  const addFolder = useCallback(async (path: string) => {
    try {
      const newFolder = await foldersApi.add(path)
      setFolders(prev => [...prev, newFolder])
      return newFolder
    } catch (e) {
      throw new Error(e instanceof Error ? e.message : 'Failed to add folder')
    }
  }, [])

  const removeFolder = useCallback(async (id: number) => {
    try {
      await foldersApi.remove(id)
      setFolders(prev => prev.filter(f => f.id !== id))
    } catch (e) {
      throw new Error(e instanceof Error ? e.message : 'Failed to remove folder')
    }
  }, [])

  useEffect(() => {
    fetchFolders()
  }, [fetchFolders])

  return { folders, loading, error, addFolder, removeFolder, refetch: fetchFolders }
}

// Config hook
export function useConfig() {
  const [config, setConfig] = useState<Config | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchConfig = useCallback(async () => {
    setLoading(true)
    try {
      const data = await configApi.get()
      setConfig(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch config')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchConfig()
  }, [fetchConfig])

  return { config, loading, error, refetch: fetchConfig }
}

// Open in editor hook
export function useOpenInEditor() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const open = useCallback(async (projectId: number) => {
    setLoading(true)
    setError(null)
    try {
      await openApi.open(projectId)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to open in editor')
    } finally {
      setLoading(false)
    }
  }, [])

  return { open, loading, error }
}