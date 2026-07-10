import { Outlet } from 'react-router-dom'

export function AppShell() {
  return (
    <div className="min-h-svh bg-background">
      <header className="border-b border-border">
        <div className="mx-auto flex h-14 max-w-5xl items-center px-6">
          <span className="font-display text-lg font-semibold tracking-tight">
            CareerPilot <span className="text-primary">AI</span>
          </span>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-6 py-10">
        <Outlet />
      </main>
    </div>
  )
}
