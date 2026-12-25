import React, { useEffect, useState } from 'react'
import { Box, BarChart3, Github, Layers } from 'lucide-react'
import { api } from './api'
import type { BenchmarkPayload, HiddenTestResult, InstanceSummary } from './types'
import { LandingPage } from './components/LandingPage'
import { Workbench } from './components/Workbench'
import { BenchmarkView } from './components/BenchmarkView'

type Tab = 'overview' | 'workbench' | 'benchmarks'

export default function App() {
  const [tab, setTab] = useState<Tab>('overview')
  const [instances, setInstances] = useState<InstanceSummary[]>([])
  const [benchmark, setBenchmark] = useState<BenchmarkPayload | null>(null)
  const [hiddenResults, setHiddenResults] = useState<HiddenTestResult[]>([])

  useEffect(() => {
    api.listInstances().then((r) => setInstances(r.instances)).catch(() => {})
    api.getBenchmarks().then(setBenchmark).catch(() => {})
    api.getHiddenTestResults().then((r) => setHiddenResults(r.results)).catch(() => {})
  }, [])

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#090d14]/85 backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-6">
          <button
            onClick={() => setTab('overview')}
            className="flex items-center gap-2.5 text-left"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-cyan-400">
              <Box className="h-4 w-4" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-white">ForgeOpt</div>
              <div className="text-[10px] font-mono text-slate-400 -mt-0.5">OGC 2026 Solver</div>
            </div>
          </button>

          <nav className="flex items-center gap-1 rounded-lg border border-slate-800 bg-slate-900/70 p-1">
            {(
              [
                { id: 'overview', label: 'Overview', icon: null },
                { id: 'workbench', label: 'Digital Twin', icon: Layers },
                { id: 'benchmarks', label: 'Benchmarks', icon: BarChart3 },
              ] as const
            ).map((item) => {
              const Icon = item.icon
              return (
                <button
                  key={item.id}
                  onClick={() => setTab(item.id)}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    tab === item.id
                      ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30'
                      : 'text-slate-400 hover:text-slate-200 border border-transparent'
                  }`}
                >
                  {Icon && <Icon className="h-3.5 w-3.5" />}
                  {item.label}
                </button>
              )
            })}
          </nav>

          <a
            href="https://github.com/Mir-Inayat/ForgeOpt"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 px-3 py-1.5 text-xs font-mono text-slate-300 hover:border-slate-600 hover:text-white transition"
          >
            <Github className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">GitHub</span>
          </a>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1">
        {tab === 'overview' && (
          <LandingPage
            benchmark={benchmark}
            hiddenResults={hiddenResults}
            onOpenWorkbench={() => setTab('workbench')}
            onOpenBenchmarks={() => setTab('benchmarks')}
          />
        )}
        {tab === 'workbench' && <Workbench instances={instances} />}
        {tab === 'benchmarks' && (
          <BenchmarkView benchmark={benchmark} hiddenResults={hiddenResults} />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 py-6 text-center text-xs font-mono text-slate-500">
        ForgeOpt · Spatial-Temporal Optimization & Reactive Replanning · Validated with official OGC 2026{' '}
        <code className="text-slate-400">check_feasibility</code>
      </footer>
    </div>
  )
}
