export interface BaySpec {
  width: number
  height: number
}

export interface InstanceSummary {
  id: string
  source: string
  n_bays: number
  n_blocks: number
  has_saved_solution: boolean
}

export interface BlockPlacement {
  block_id: number
  bay_id: number
  x: number
  y: number
  orient_idx: number
  entry_time: number
  exit_time: number
  release_time: number
  due_date: number
  processing_time: number
  tardiness: number
  polygons: (number[][] | null)[]
}

export interface ChurnMetrics {
  total_blocks: number
  moved_spatial_blocks: number
  moved_any_blocks: number
  spatial_churn_pct: number
  schedule_churn_pct: number
  avg_time_shift: number
}

export interface BlastRadiusInfo {
  event_type: string
  seed_ids: number[]
  affected_ids: number[]
  frozen_ids: number[]
  hops: number[][]
}

export interface ConvergencePoint {
  iter: number
  objective: number | null
  best_objective: number | null
  elapsed_ms: number
}

export interface DisruptionEvent {
  event_type: 'TEMPORAL_SHIFT' | 'RESOURCE_OUTAGE' | 'SPATIAL_THROTTLING' | 'DYNAMIC_INJECTION'
  block_ids?: number[]
  delay_days?: number
  bay_id?: number
  start_time?: number
  end_time?: number
  x1?: number
  y1?: number
  x2?: number
  y2?: number
  width?: number
  height?: number
  release_time?: number
  processing_time?: number
  due_date?: number
}

export interface PlanResponse {
  plan_id: string
  instance_id: string
  policy: string
  parent_plan_id?: string | null
  bays: BaySpec[]
  weights: Record<string, number>
  horizon: number
  feasible: boolean
  stage: number
  violations: string[]
  objective: number | null
  obj1: number | null
  obj2: number | null
  obj3: number | null
  latency_ms: number
  churn?: ChurnMetrics | null
  blast_radius?: BlastRadiusInfo | null
  event?: DisruptionEvent | null
  convergence: ConvergencePoint[]
  blocks: BlockPlacement[]
}

export interface CompareResponse {
  base_plan_id: string
  event: DisruptionEvent
  policies: Record<'naive_local_shift' | 'warm_start_alns' | 'cold_restart', PlanResponse>
}

export interface BenchmarkSummaryRow {
  avg_latency_s: number
  avg_spatial_churn_pct: number
  avg_schedule_churn_pct: number
  avg_objective: number
  avg_obj1_tardiness: number
  feasibility_pass_rate: number
  runs_passed: number
  runs_total: number
}

export interface BenchmarkScenarioPolicy {
  latency_ms: number
  latency_s: number
  feasible: boolean
  stage: number
  objective: number
  obj1: number
  obj2: number
  obj3: number
  spatial_churn_pct: number
  schedule_churn_pct: number
  moved_spatial_blocks: number
  moved_any_blocks: number
  avg_time_shift: number
  blast_radius_size: number
  frozen_size: number
  convergence: ConvergencePoint[]
}

export interface BenchmarkScenario {
  id: string
  instance: string
  label: string
  event: DisruptionEvent
  n_blocks: number
  n_bays: number
  baseline_objective: number
  baseline_obj1: number
  policies: Record<string, BenchmarkScenarioPolicy>
}

export interface BenchmarkPayload {
  generated_at_utc: string
  config: {
    alns_iterations: number
    cold_restart_timelimit_s: number
    seed: number
  }
  summary: Record<string, BenchmarkSummaryRow>
  scenarios: BenchmarkScenario[]
}

export interface HiddenTestResult {
  file: string
  instance: string
  timelimit: number
  seed: number
  feasible: boolean
  stage: number
  objective: number
  obj1: number
  obj2: number
  obj3: number
  elapsed_seconds: number
}
