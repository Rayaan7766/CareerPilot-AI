import { CheckCircle2, CircleDashed, XCircle } from 'lucide-react'

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { useHealthCheck } from '@/hooks/useHealthCheck'

function CheckRow({ label, status }: { label: string; status: string | undefined }) {
  const isOk = status === 'ok'
  const Icon = status === undefined ? CircleDashed : isOk ? CheckCircle2 : XCircle

  return (
    <div className="flex items-center justify-between border-b border-border py-3 last:border-b-0">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span
        className={
          'flex items-center gap-1.5 font-mono text-sm ' +
          (status === undefined
            ? 'text-muted-foreground'
            : isOk
              ? 'text-chart-1'
              : 'text-destructive')
        }
      >
        <Icon className="size-4" />
        {status ?? 'checking…'}
      </span>
    </div>
  )
}

export function StatusPage() {
  const { data, isPending, isError } = useHealthCheck()

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-semibold tracking-tight">
          Milestone 1 — Project Foundation
        </h1>
        <p className="mt-1 text-muted-foreground">
          Scaffolding checkpoint: this page confirms the frontend can reach the API, and the
          API can reach Postgres and Redis.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>System status</CardTitle>
          <CardDescription>
            Live readiness check, polled from{' '}
            <code className="rounded bg-muted px-1 py-0.5">GET /api/v1/health/ready</code>
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isError ? (
            <p className="py-3 text-sm text-destructive">
              Could not reach the API. Is the backend running (`make up` / `uv run uvicorn
              app.main:app --reload`)?
            </p>
          ) : (
            <>
              <CheckRow label="API process" status={isPending ? undefined : 'ok'} />
              <CheckRow label="Database (Postgres)" status={data?.checks.database} />
              <CheckRow label="Cache (Redis)" status={data?.checks.redis} />
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
