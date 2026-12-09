// Main App component
import { Routes, Route } from 'react-router-dom'
import { Sidebar } from './components/Sidebar'
import { ProjectsPage, ProjectDetailPage, NeedsAttentionPage, WatchedFoldersPage, SettingsPage, ActivityPage } from './pages'

function App() {
  return (
    <div className="app-layout">
      <Sidebar />
      <main className="main-content" role="main">
        <Routes>
          <Route path="/" element={<ProjectsPage />} />
          <Route path="/activity" element={<ActivityPage />} />
          <Route path="/attention" element={<NeedsAttentionPage />} />
          <Route path="/folders" element={<WatchedFoldersPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/projects/:id" element={<ProjectDetailPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App