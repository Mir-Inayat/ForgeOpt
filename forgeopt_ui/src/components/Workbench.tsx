import React, { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Loader2, Pause, Play, RefreshCw, Zap } from 'lucide-react'
import { api, POLICY_META } from '../api'
import type {
  CompareResponse,
  DisruptionEvent,
  InstanceSummary,
  PlanResponse,
} from '../types'
import { BayCanvas } from './BayCanvas'
import { GanttTimeline } from './GanttTimeline'

interface Props {
  instances: InstanceSummary[]
}

export const Workbench: React.FC<Props> = ({ instances }) => {
  const [selectedInstance, setSelectedInstance] = useState<string>(instances[0]?.id ?? 'prob_1')
  const [basePlan, setBasePlan] = useState<PlanResponse | null>(null)
  const [activePlan, setActivePlan] = useState<PlanResponse | null>(null)
  const [compareResult, setCompareResult] = useState<CompareResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [repairing, setRepairing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [currentTime, setCurrentTime] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [selectedBlockId, setSelectedBlockId] = useState<number | null>(null)

  // Disruption form
  const [eventType, setEventType] = useState<DisruptionEvent['event_type']>('TEMPORAL_SHIFT')
  const [delayDays, setDelayDays] = useState(6)
  const [bayId, setBayId] = useState(0)
  const [startTime, setStartTime] = useState(0)
  const [endTime, setEndTime] = useState(16)
  const [policy, setPolicy] = useState<'naive_local_shift' | 'warm_start_alns' | 'cold_restart'>(
    'warm_start_alns'
  )

  const loadInstance = async (instId: string, useSaved = true) => {
    setLoading(true)
    setError(null)
    setCompareResult(null)
    setSelectedBlockId(null)
    try {
      const plan = await api.createPlan(instId, useSaved, 8)
      setBasePlan(plan)
      setActivePlan(plan)
      setCurrentTime(0)
    } catch (e: any) {
      setError(e.message || 'Failed to load plan')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (instances.length > 0 && !basePlan) {
      loadInstance(selectedInstance, true)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [instances])

  useEffect(() => {
    if (!playing || !activePlan) return
    const id = window.setInterval(() => {
      setCurrentTime((t) => {
        if (t >= activePlan.horizon) {
          setPlaying(false)
          return 0
        }
        return t + 1
      })
    }, 350)
    return () => window.clearInterval(id)
  }, [playing, activePlan])

  const buildEvent = (): DisruptionEvent => {
    if (eventType === 'TEMPORAL_SHIFT') {
      return { event_type: 'TEMPORAL_SHIFT', block_ids: [0, 1, 2, 3, 4], delay_days: delayDays }
    }
    if (eventType === 'RESOURCE_OUTAGE') {
      return { event_type: 'RESOURCE_OUTAGE', bay_id: bayId, start_time: startTime, end_time: endTime }
    }
    if (eventType === 'SPATIAL_THROTTLING') {
      const bay = basePlan?.bays[bayId]
      return {
        event_type: 'SPATIAL_THROTTLING',
        bay_id: bayId,
        start_time: startTime,
        end_time: endTime,
        x1: 0,
        y1: 0,
        x2: bay ? Math.round(bay.width * 0.5) : 25,
        y2: bay ? bay.height : 18,
      }
    }
    return {
      event_type: 'DYNAMIC_INJECTION',
      bay_id: bayId,
      width: 6,
      height: 6,
      release_time: startTime,
      processing_time: 5,
      due_date: startTime + 7,
    }
  }

  const handleRunSingle = async () => {
    if (!basePlan) return
    setRepairing(true)
    setError(null)
    setCompareResult(null)
    try {
      const repaired = await api.injectDisruption(basePlan.plan_id, buildEvent(), policy, 25, 8)
      setActivePlan(repaired)
      setCurrentTime(startTime)
    } catch (e: any) {
      setError(e.message || 'Repair failed')
    } finally {
      setRepairing(false)
    }
  }

  const handleCompareAll = async () => {
    if (!basePlan) return
    setRepairing(true)
    setError(null)
    try {
      const cmp = await api.comparePolicies(basePlan.plan_id, buildEvent(), 25, 6)
      setCompareResult(cmp)
      setActivePlan(cmp.policies.warm_start_alns)
      setCurrentTime(startTime)
    } catch (e: any) {
      setError(e.message || 'Comparison failed')
    } finally {
      setRepairing(false)
    }
  }

  const selectedBlock = activePlan?.blocks.find((b) => b.block_id === selectedBlockId) ?? null

  return (
    <div className="mx-auto max-w-7xl px-6 py-8 space-y-6">
      {/* Top Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="flex flex-wrap items-center gap-3">
          <label className="text-xs font-mono text-slate-400">INSTANCE</label>
          <select
            value={selectedInstance}
            onChange={(e) => {
              setSelectedInstance(e.target.value)
              loadInstance(e.target.value, true)
            }}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-sm font-mono text-white focus:border-cyan-500 focus:outline-none"
          >
            {instances.map((inst) => (
              <option key={inst.id} value={inst.id}>
                {inst.id} ({inst.n_bays} bays, {inst.n_blocks} blocks)
              </option>
            ))}
          </select>
          <button
            onClick={() => loadInstance(selectedInstance, true)}
            disabled={loading}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800/80 px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-slate-500 disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
            Reset Baseline
          </button>
        </div>

        {activePlan && (
          <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 ${
                activePlan.feasible
                  ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                  : 'bg-rose-500/15 text-rose-300 border border-rose-500/30'
              }`}
            >
              {activePlan.feasible ? (
                <CheckCircle2 className="h-3.5 w-3.5" />
              ) : (
                <AlertTriangle className="h-3.5 w-3.5" />
              )}
              Stage {activePlan.stage} {activePlan.feasible ? 'FEASIBLE' : 'INVALID'}
            </span>
            <span className="text-slate-300">
              obj: <strong className="text-white">{Math.round(activePlan.objective ?? 0).toLocaleString()}</strong>
            </span>
            <span className="text-slate-400">
              tardiness: <strong className="text-slate-200">{activePlan.obj1 ?? 0}</strong>
            </span>
            <span className="text-slate-400">
              policy:{' '}
              <strong style={{ color: POLICY_META[activePlan.policy]?.color ?? '#94a3b8' }}>
                {POLICY_META[activePlan.policy]?.label ?? activePlan.policy}
              </strong>
            </span>
          </div>
        )}
      </div>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-300">
          {error}
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Digital Twin Canvas + Scrubber + Gantt */}
        <div className="lg:col-span-8 space-y-4">
          {activePlan ? (
            <>
              <BayCanvas
                bays={activePlan.bays}
                blocks={activePlan.blocks}
                currentTime={currentTime}
                selectedBlockId={selectedBlockId}
                blastRadius={activePlan.blast_radius}
                event={activePlan.event}
                onSelectBlock={setSelectedBlockId}
              />

              {/* Time scrubber */}
              <div className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-900/60 px-4 py-2.5">
                <button
                  onClick={() => setPlaying((p) => !p)}
                  className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-500/15 text-cyan-300 hover:bg-cyan-500/25"
                >
                  {playing ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
                </button>
                <span className="text-xs font-mono text-slate-300 w-16">t = {currentTime}d</span>
                <input
                  type="range"
                  min={0}
                  max={Math.max(1, activePlan.horizon)}
                  value={currentTime}
                  onChange={(e) => setCurrentTime(Number(e.target.value))}
                  className="flex-1 accent-cyan-400"
                />
                <span className="text-xs font-mono text-slate-500">{activePlan.horizon}d</span>
              </div>

              <GanttTimeline
                bays={activePlan.bays}
                blocks={activePlan.blocks}
                horizon={activePlan.horizon}
                currentTime={currentTime}
                selectedBlockId={selectedBlockId}
                blastRadius={activePlan.blast_radius}
                onJumpTime={setCurrentTime}
                onSelectBlock={setSelectedBlockId}
              />

              {selectedBlock && (
                <div className="rounded-xl border border-cyan-500/30 bg-slate-900/70 p-3 flex flex-wrap items-center gap-4 text-xs font-mono text-slate-300">
                  <span className="text-cyan-300 font-semibold">Block #{selectedBlock.block_id}</span>
                  <span>Bay {selectedBlock.bay_id}</span>
                  <span>
                    pos ({selectedBlock.x}, {selectedBlock.y}) orient {selectedBlock.orient_idx}
                  </span>
                  <span>
                    t = {selectedBlock.entry_time} → {selectedBlock.exit_time}
                  </span>
                  <span>due {selectedBlock.due_date}</span>
                  <span className={selectedBlock.tardiness > 0 ? 'text-amber-300' : 'text-emerald-300'}>
                    tardiness {selectedBlock.tardiness}d
                  </span>
                </div>
              )}
            </>
          ) : (
            <div className="flex h-[320px] items-center justify-center rounded-xl border border-slate-800 bg-slate-900/40 text-sm text-slate-400">
              <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Loading instance…
            </div>
          )}
        </div>

        {/* Right: Disruption Injection & Policy Panel */}
        <div className="lg:col-span-4 space-y-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Zap className="h-4 w-4 text-amber-400" />
              Inject Live Disruption
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-mono text-slate-400">EVENT TYPE</label>
              <select
                value={eventType}
                onChange={(e) => setEventType(e.target.value as DisruptionEvent['event_type'])}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-mono text-white"
              >
                <option value="TEMPORAL_SHIFT">TEMPORAL_SHIFT (Upstream delay)</option>
                <option value="SPATIAL_THROTTLING">SPATIAL_THROTTLING (Bay zone restriction)</option>
                <option value="RESOURCE_OUTAGE">RESOURCE_OUTAGE (Full bay crane outage)</option>
                <option value="DYNAMIC_INJECTION">DYNAMIC_INJECTION (Rush block arrival)</option>
              </select>
            </div>

            {eventType === 'TEMPORAL_SHIFT' ? (
              <div className="space-y-1.5">
                <label className="text-xs font-mono text-slate-400">DELAY (DAYS on blocks 0–4)</label>
                <input
                  type="number"
                  min={1}
                  max={25}
                  value={delayDays}
                  onChange={(e) => setDelayDays(Number(e.target.value))}
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-mono text-white"
                />
              </div>
            ) : (
              <div className="grid grid-cols-3 gap-2">
                <div>
                  <label className="text-[10px] font-mono text-slate-400">BAY</label>
                  <input
                    type="number"
                    min={0}
                    max={Math.max(0, (basePlan?.bays.length ?? 1) - 1)}
                    value={bayId}
                    onChange={(e) => setBayId(Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1.5 text-xs font-mono text-white"
                  />
                </div>
                <div>
                  <label className="text-[10px] font-mono text-slate-400">START</label>
                  <input
                    type="number"
                    min={0}
                    value={startTime}
                    onChange={(e) => setStartTime(Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1.5 text-xs font-mono text-white"
                  />
                </div>
                <div>
                  <label className="text-[10px] font-mono text-slate-400">END</label>
                  <input
                    type="number"
                    min={startTime + 1}
                    value={endTime}
                    onChange={(e) => setEndTime(Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1.5 text-xs font-mono text-white"
                  />
                </div>
              </div>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-mono text-slate-400">SINGLE REPAIR POLICY</label>
              <select
                value={policy}
                onChange={(e) => setPolicy(e.target.value as any)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-mono text-white"
              >
                <option value="warm_start_alns">Warm-Start ALNS (blast radius)</option>
                <option value="naive_local_shift">Naive Local Shift (0% spatial churn)</option>
                <option value="cold_restart">Cold Restart (full OGC re-solve)</option>
              </select>
            </div>

            <div className="space-y-2 pt-1">
              <button
                onClick={handleRunSingle}
                disabled={repairing || !basePlan}
                className="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-cyan-500 px-4 py-2.5 text-xs font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50 transition"
              >
                {repairing ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Zap className="h-3.5 w-3.5" />}
                Run Selected Policy
              </button>
              <button
                onClick={handleCompareAll}
                disabled={repairing || !basePlan}
                className="w-full rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20 disabled:opacity-50 transition"
              >
                Compare All 3 Policies Live
              </button>
            </div>
          </div>

          {/* Active Repair Metrics */}
          {activePlan?.blast_radius && (
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-2 text-xs font-mono">
              <div className="text-slate-400">LAST REPAIR TELEMETRY</div>
              <div className="grid grid-cols-2 gap-2">
                <div className="rounded-lg bg-slate-950/70 p-2.5">
                  <div className="text-[10px] text-slate-500">LATENCY</div>
                  <div className="text-sm font-bold text-white">
                    {(activePlan.latency_ms / 1000).toFixed(2)}s
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 p-2.5">
                  <div className="text-[10px] text-slate-500">SPATIAL CHURN</div>
                  <div className="text-sm font-bold text-white">
                    {activePlan.churn?.spatial_churn_pct ?? 0}%
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 p-2.5">
                  <div className="text-[10px] text-slate-500">BLAST RADIUS</div>
                  <div className="text-sm font-bold text-amber-300">
                    {activePlan.blast_radius.affected_ids.length} blocks
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 p-2.5">
                  <div className="text-[10px] text-slate-500">FROZEN</div>
                  <div className="text-sm font-bold text-slate-300">
                    {activePlan.blast_radius.frozen_ids.length} blocks
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Live 3-Policy Comparison Table */}
      {compareResult && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-white">
              Live 3-Policy Comparison ({compareResult.event.event_type})
            </h3>
            <span className="text-xs font-mono text-slate-400">
              Click a row to inspect its schedule in the Canvas & Gantt
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="border-b border-slate-800 text-slate-400">
                <tr>
                  <th className="py-2 pr-4">Policy</th>
                  <th className="py-2 px-3 text-right">Latency</th>
                  <th className="py-2 px-3 text-right">Spatial Churn</th>
                  <th className="py-2 px-3 text-right">Tardiness (obj1)</th>
                  <th className="py-2 px-3 text-right">Objective</th>
                  <th className="py-2 pl-3 text-right">Validator</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {(['naive_local_shift', 'warm_start_alns', 'cold_restart'] as const).map((pol) => {
                  const p = compareResult.policies[pol]
                  const isActive = activePlan?.plan_id === p.plan_id
                  return (
                    <tr
                      key={pol}
                      onClick={() => setActivePlan(p)}
                      className={`cursor-pointer transition hover:bg-slate-800/50 ${
                        isActive ? 'bg-cyan-500/10' : ''
                      }`}
                    >
                      <td className="py-2.5 pr-4 font-semibold text-white">
                        <span
                          className="mr-2 inline-block h-2 w-2 rounded-full"
                          style={{ backgroundColor: POLICY_META[pol].color }}
                        />
                        {POLICY_META[pol].label}
                      </td>
                      <td className="py-2.5 px-3 text-right">{(p.latency_ms / 1000).toFixed(2)}s</td>
                      <td className="py-2.5 px-3 text-right">{p.churn?.spatial_churn_pct ?? 0}%</td>
                      <td className="py-2.5 px-3 text-right">{p.obj1 ?? 0}</td>
                      <td className="py-2.5 px-3 text-right">{Math.round(p.objective ?? 0).toLocaleString()}</td>
                      <td className="py-2.5 pl-3 text-right">
                        <span className={p.feasible ? 'text-emerald-300' : 'text-rose-300'}>
                          Stage {p.stage} {p.feasible ? 'PASS' : 'FAIL'}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
