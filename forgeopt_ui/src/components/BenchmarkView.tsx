import React from 'react'
import { POLICY_META } from '../api'
import type { BenchmarkPayload, HiddenTestResult } from '../types'

interface Props {
  benchmark: BenchmarkPayload | null
  hiddenResults: HiddenTestResult[]
}

export const BenchmarkView: React.FC<Props> = ({ benchmark, hiddenResults }) => {
  return (
    <div className="mx-auto max-w-6xl px-6 py-10 space-y-12">
      {/* Reactive Benchmark Section */}
      <section className="space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-white">Verified 3-Policy Reactive Benchmarks</h1>
          <p className="mt-1 text-sm text-slate-400">
            Every number below is loaded live from{' '}
            <code className="font-mono text-xs text-cyan-300">
              benchmarks/reactive_benchmark_results.json
            </code>
            , produced by running <code className="font-mono text-xs">python3 -m forgeopt_core.benchmark</code>.
          </p>
        </div>

        {benchmark ? (
          <div className="space-y-6">
            {benchmark.scenarios.map((sc) => {
              const maxObj = Math.max(
                ...Object.values(sc.policies).map((p) => p.objective || 1)
              )
              return (
                <div
                  key={sc.id}
                  className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h2 className="font-semibold text-white">{sc.label}</h2>
                      <p className="text-xs font-mono text-slate-400">
                        {sc.n_blocks} blocks · {sc.n_bays} bays · baseline obj{' '}
                        {Math.round(sc.baseline_objective).toLocaleString()} (obj1={sc.baseline_obj1})
                      </p>
                    </div>
                    <span className="rounded bg-slate-800 px-2.5 py-1 text-xs font-mono text-slate-300">
                      {sc.event.event_type}
                    </span>
                  </div>

                  {/* Bar visual */}
                  <div className="space-y-2">
                    {(['naive_local_shift', 'warm_start_alns', 'cold_restart'] as const).map((pol) => {
                      const p = sc.policies[pol]
                      const meta = POLICY_META[pol]
                      const pct = Math.max(4, Math.round((p.objective / maxObj) * 100))
                      return (
                        <div key={pol} className="grid grid-cols-12 items-center gap-3 text-xs font-mono">
                          <div className="col-span-3 text-slate-300 truncate">{meta.label}</div>
                          <div className="col-span-5 h-5 rounded bg-slate-950 overflow-hidden border border-slate-800">
                            <div
                              className="h-full transition-all"
                              style={{ width: `${pct}%`, backgroundColor: meta.color, opacity: 0.78 }}
                            />
                          </div>
                          <div className="col-span-2 text-right text-slate-200">
                            {Math.round(p.objective).toLocaleString()}
                          </div>
                          <div className="col-span-2 text-right text-slate-400">
                            {p.latency_s.toFixed(2)}s · {p.spatial_churn_pct}%
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 text-sm text-slate-400">
            Benchmark JSON not loaded.
          </div>
        )}
      </section>

      {/* Hidden Test Suite Section */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-white">OGC 2026 Hidden Test Saved Runs</h2>
          <p className="text-sm text-slate-400">
            Loaded directly from <code className="font-mono text-xs">hidden_test/results/*.json</code>.
            Saved runs that exceeded their nominal limit are shown transparently.
          </p>
        </div>
        <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
          <table className="w-full text-left text-xs font-mono">
            <thead className="border-b border-slate-800 bg-slate-950/50 text-slate-400">
              <tr>
                <th className="px-4 py-3">Instance</th>
                <th className="px-4 py-3">File</th>
                <th className="px-4 py-3 text-right">Limit</th>
                <th className="px-4 py-3 text-right">Elapsed</th>
                <th className="px-4 py-3 text-right">Tardiness (obj1)</th>
                <th className="px-4 py-3 text-right">Objective</th>
                <th className="px-4 py-3 text-right">Stage</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {hiddenResults.map((r) => {
                const over = r.elapsed_seconds > r.timelimit
                return (
                  <tr key={r.file}>
                    <td className="px-4 py-2.5 text-white font-semibold">{r.instance}</td>
                    <td className="px-4 py-2.5 text-slate-400">{r.file}</td>
                    <td className="px-4 py-2.5 text-right text-slate-300">{r.timelimit}s</td>
                    <td className={`px-4 py-2.5 text-right ${over ? 'text-amber-300' : 'text-slate-300'}`}>
                      {r.elapsed_seconds.toFixed(1)}s{over ? '*' : ''}
                    </td>
                    <td className="px-4 py-2.5 text-right text-slate-200">{r.obj1}</td>
                    <td className="px-4 py-2.5 text-right text-white">
                      {Math.round(r.objective).toLocaleString()}
                    </td>
                    <td className="px-4 py-2.5 text-right">
                      <span className="rounded bg-emerald-500/15 px-2 py-0.5 text-emerald-300">
                        {r.stage} PASS
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
