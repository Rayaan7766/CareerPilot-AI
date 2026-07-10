import { useQuery } from '@tanstack/react-query'

import { apiClient } from '@/lib/api-client'

interface ReadinessResponse {
  status: 'ok' | 'degraded'
  checks: Record<string, string>
}

async function fetchReadiness(): Promise<ReadinessResponse> {
  const { data } = await apiClient.get<ReadinessResponse>('/health/ready')
  return data
}

/** Polls the backend readiness probe — used on the Milestone 1 status page
 * to prove the full stack (frontend -> API -> Postgres/Redis) is wired up
 * end to end. Later milestones will have real data to fetch instead. */
export function useHealthCheck() {
  return useQuery({
    queryKey: ['health', 'ready'],
    queryFn: fetchReadiness,
    refetchInterval: 15_000,
  })
}
