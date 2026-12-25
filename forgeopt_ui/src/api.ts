import type {
  BenchmarkPayload,
  CompareResponse,
  DisruptionEvent,
  HiddenTestResult,
  InstanceSummary,
  PlanResponse,
} from './types'

async function jsonFetch<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`${res.status}: ${text || res.statusText}`)
  }
  return res.json() as Promise<T>
}

export const api = {
  listInstances: () => jsonFetch<{ instances: InstanceSummary[] }>('/api/v1/instances'),

  createPlan: (instance_id: string, use_saved_solution = true, time_limit_s = 10) =>
    jsonFetch<PlanResponse>('/api/v1/plans', {
      method: 'POST',
      body: JSON.stringify({ instance_id, use_saved_solution, time_limit_s }),
    }),

  injectDisruption: (
    planId: string,
    event: DisruptionEvent,
    policy: 'naive_local_shift' | 'warm_start_alns' | 'cold_restart',
    alns_iterations = 30,
    cold_timelimit_s = 8
  ) =>
    jsonFetch<PlanResponse>(`/api/v1/plans/${planId}/disruptions`, {
      method: 'POST',
      body: JSON.stringify({ ...event, policy, alns_iterations, cold_timelimit_s }),
    }),

  comparePolicies: (
    planId: string,
    event: DisruptionEvent,
    alns_iterations = 25,
    cold_timelimit_s = 6
  ) =>
    jsonFetch<CompareResponse>(`/api/v1/plans/${planId}/compare`, {
      method: 'POST',
      body: JSON.stringify({ ...event, alns_iterations, cold_timelimit_s }),
    }),

  getBenchmarks: () => jsonFetch<BenchmarkPayload>('/api/v1/benchmarks'),

  getHiddenTestResults: () =>
    jsonFetch<{ results: HiddenTestResult[] }>('/api/v1/hidden-test-results'),
}

export const POLICY_META: Record<string, { label: string; color: string; desc: string }> = {
  naive_local_shift: {
    label: 'Naive Local Shift',
    color: '#94a3b8',
    desc: 'Preserves coordinates; pushes affected blocks forward in time.',
  },
  warm_start_alns: {
    label: 'Warm-Start ALNS',
    color: '#22d3ee',
    desc: 'Freezes unaffected blocks outside blast radius; SA destroy-and-repair.',
  },
  cold_restart: {
    label: 'Cold Restart',
    color: '#f59e0b',
    desc: 'Full re-solve from scratch via ogc2026/baseline/myalgorithm.py.',
  },
  saved_ogc_solution: {
    label: 'Saved OGC Solution',
    color: '#10b981',
    desc: 'Verified baseline schedule loaded from solutions/.',
  },
  ogc_batch_solver: {
    label: 'OGC Batch Solver',
    color: '#10b981',
    desc: 'Solved live via ogc2026/baseline/myalgorithm.py.',
  },
}
