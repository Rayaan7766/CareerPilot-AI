import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import App from '@/App'
import { QueryProvider } from '@/providers/QueryProvider'

vi.mock('@/lib/api-client', () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: { status: 'ok', checks: { database: 'ok', redis: 'ok' } },
    }),
  },
}))

function renderApp() {
  return render(
    <BrowserRouter>
      <QueryProvider>
        <App />
      </QueryProvider>
    </BrowserRouter>,
  )
}

describe('App', () => {
  it('renders the Milestone 1 status page', () => {
    renderApp()

    expect(
      screen.getByRole('heading', { name: /milestone 1 — project foundation/i }),
    ).toBeInTheDocument()
  })

  it('reflects the (mocked) readiness check once it resolves', async () => {
    renderApp()

    // API process, database, and redis all read "ok" once the (mocked)
    // query resolves.
    const okBadges = await screen.findAllByText('ok')
    expect(okBadges).toHaveLength(3)
  })
})
