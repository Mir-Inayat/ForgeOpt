import React from 'react'
import type { BaySpec, BlastRadiusInfo, BlockPlacement } from '../types'

interface Props {
  bays: BaySpec[]
  blocks: BlockPlacement[]
  horizon: number
  currentTime: number
  selectedBlockId: number | null
  blastRadius?: BlastRadiusInfo | null
  onJumpTime: (t: number) => void
  onSelectBlock: (id: number) => void
}

export const GanttTimeline: React.FC<Props> = ({
  bays,
  blocks,
  horizon,
  currentTime,
  selectedBlockId,
  blastRadius,
  onJumpTime,
  onSelectBlock,
}) => {
  const maxT = Math.max(1, horizon)
  const affectedSet = new Set(blastRadius?.affected_ids ?? [])
  const seedSet = new Set(blastRadius?.seed_ids ?? [])

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4 space-y-3">
      <div className="flex items-center justify-between text-xs font-mono text-slate-400">
        <span>GANTT TIMELINE (click bar to inspect block)</span>
        <span>Horizon: t = 0 .. {maxT}</span>
      </div>
      <div className="space-y-3 max-h-[240px] overflow-y-auto pr-1">
        {bays.map((_, bayId) => {
          const bayBlocks = blocks
            .filter((b) => b.bay_id === bayId)
            .sort((a, b) => a.entry_time - b.entry_time || a.block_id - b.block_id)
          return (
            <div key={bayId} className="space-y-1">
              <div className="text-[11px] font-mono text-slate-500">
                Bay {bayId} ({bayBlocks.length} blocks)
              </div>
              <div className="relative h-14 rounded-lg bg-slate-900/90 border border-slate-800/80 overflow-hidden">
                {/* Playhead */}
                <div
                  className="absolute top-0 bottom-0 w-px bg-cyan-400 z-20 pointer-events-none"
                  style={{ left: `${(currentTime / maxT) * 100}%` }}
                />
                {bayBlocks.map((bl, idx) => {
                  const left = (bl.entry_time / maxT) * 100
                  const width = Math.max(1.2, ((bl.exit_time - bl.entry_time) / maxT) * 100)
                  const lane = idx % 4
                  const isSeed = seedSet.has(bl.block_id)
                  const isAffected = affectedSet.has(bl.block_id)
                  const isSelected = bl.block_id === selectedBlockId

                  let cls = 'bg-sky-500/60 border-sky-400/70'
                  if (isSeed) cls = 'bg-rose-500/75 border-rose-300'
                  else if (isAffected) cls = 'bg-amber-500/70 border-amber-300'
                  else if (blastRadius) cls = 'bg-slate-600/55 border-slate-500/60'
                  if (isSelected) cls += ' ring-2 ring-cyan-300 z-10'

                  return (
                    <button
                      key={bl.block_id}
                      onClick={() => {
                        onSelectBlock(bl.block_id)
                        onJumpTime(bl.entry_time)
                      }}
                      title={`B${bl.block_id} | t=${bl.entry_time}..${bl.exit_time} | due=${bl.due_date} | tard=${bl.tardiness}`}
                      className={`absolute h-2.5 rounded-[2px] border transition ${cls}`}
                      style={{
                        left: `${left}%`,
                        width: `${width}%`,
                        top: `${4 + lane * 12}px`,
                      }}
                    />
                  )
                })}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
