import { Route, Routes } from 'react-router-dom'

import { AppShell } from '@/components/layout/AppShell'
import { StatusPage } from '@/pages/StatusPage'

function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<StatusPage />} />
      </Route>
    </Routes>
  )
}

export default App
