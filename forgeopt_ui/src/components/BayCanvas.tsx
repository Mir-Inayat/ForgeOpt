import React, { useEffect, useRef } from 'react'
import type { BaySpec, BlastRadiusInfo, BlockPlacement, DisruptionEvent } from '../types'

interface Props {
  bays: BaySpec[]
  blocks: BlockPlacement[]
  currentTime: number
  selectedBlockId: number | null
  blastRadius?: BlastRadiusInfo | null
  event?: DisruptionEvent | null
  onSelectBlock: (id: number | null) => void
}

export const BayCanvas: React.FC<Props> = ({
  bays,
  blocks,
  currentTime,
  selectedBlockId,
  blastRadius,
  event,
  onSelectBlock,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const hitRegions = useRef<{ id: number; bayIdx: number; minX: number; minY: number; maxX: number; maxY: number }[]>([])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = Math.max(1, Math.floor(rect.width * dpr))
    canvas.height = Math.max(1, Math.floor(rect.height * dpr))
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

    const W = rect.width
    const H = rect.height
    ctx.clearRect(0, 0, W, H)

    const affectedSet = new Set(blastRadius?.affected_ids ?? [])
    const seedSet = new Set(blastRadius?.seed_ids ?? [])

    const nBays = Math.max(1, bays.length)
    const gap = 18
    const padX = 16
    const padY = 26
    const baySlotW = (W - padX * 2 - gap * (nBays - 1)) / nBays
    const baySlotH = H - padY - 16

    hitRegions.current = []

    bays.forEach((bay, bIdx) => {
      const ox = padX + bIdx * (baySlotW + gap)
      const oy = padY
      const scale = Math.min(baySlotW / bay.width, baySlotH / bay.height)
      const drawW = bay.width * scale
      const drawH = bay.height * scale
      const dx = ox + (baySlotW - drawW) / 2
      const dy = oy + (baySlotH - drawH) / 2

      // Bay header
      ctx.fillStyle = '#94a3b8'
      ctx.font = '600 11px "JetBrains Mono", monospace'
      ctx.fillText(`BAY ${bIdx}  (${bay.width} × ${bay.height})`, dx, dy - 8)

      // Bay background
      ctx.fillStyle = '#0f172a'
      ctx.fillRect(dx, dy, drawW, drawH)

      // Subtle grid
      ctx.strokeStyle = 'rgba(148,163,184,0.08)'
      ctx.lineWidth = 1
      const step = bay.width > 60 ? 10 : 5
      for (let gx = 0; gx <= bay.width; gx += step) {
        ctx.beginPath()
        ctx.moveTo(dx + gx * scale, dy)
        ctx.lineTo(dx + gx * scale, dy + drawH)
        ctx.stroke()
      }
      for (let gy = 0; gy <= bay.height; gy += step) {
        ctx.beginPath()
        ctx.moveTo(dx, dy + gy * scale)
        ctx.lineTo(dx + drawW, dy + gy * scale)
        ctx.stroke()
      }

      // Disruption overlay (outage or spatial throttling active at currentTime)
      if (event) {
        const s = event.start_time ?? 0
        const e = event.end_time ?? 0
        if (event.event_type === 'RESOURCE_OUTAGE' && event.bay_id === bIdx && currentTime >= s && currentTime < e) {
          ctx.fillStyle = 'rgba(244, 63, 94, 0.22)'
          ctx.fillRect(dx, dy, drawW, drawH)
          ctx.strokeStyle = '#f43f5e'
          ctx.setLineDash([6, 4])
          ctx.lineWidth = 2
          ctx.strokeRect(dx, dy, drawW, drawH)
          ctx.setLineDash([])
        } else if (event.event_type === 'SPATIAL_THROTTLING' && event.bay_id === bIdx && currentTime >= s && currentTime < e) {
          const rx = dx + (event.x1 ?? 0) * scale
          const ry = dy + (event.y1 ?? 0) * scale
          const rw = ((event.x2 ?? bay.width * 0.5) - (event.x1 ?? 0)) * scale
          const rh = ((event.y2 ?? bay.height * 0.5) - (event.y1 ?? 0)) * scale
          ctx.fillStyle = 'rgba(244, 63, 94, 0.22)'
          ctx.fillRect(rx, ry, rw, rh)
          ctx.strokeStyle = '#f43f5e'
          ctx.setLineDash([5, 4])
          ctx.lineWidth = 2
          ctx.strokeRect(rx, ry, rw, rh)
          ctx.setLineDash([])
        }
      }

      // Active blocks in this bay at currentTime
      const active = blocks.filter(
        (bl) => bl.bay_id === bIdx && bl.entry_time <= currentTime && currentTime < bl.exit_time
      )

      active.forEach((bl) => {
        const isSelected = bl.block_id === selectedBlockId
        const isSeed = seedSet.has(bl.block_id)
        const isAffected = affectedSet.has(bl.block_id)

        let fill = 'rgba(56, 189, 248, 0.28)'
        let stroke = '#38bdf8'
        if (isSeed) {
          fill = 'rgba(244, 63, 94, 0.42)'
          stroke = '#fb7185'
        } else if (isAffected) {
          fill = 'rgba(245, 158, 11, 0.35)'
          stroke = '#fbbf24'
        } else if (blastRadius) {
          fill = 'rgba(71, 85, 105, 0.32)'
          stroke = '#64748b'
        }
        if (isSelected) {
          stroke = '#22d3ee'
        }

        let bMinX = Infinity,
          bMinY = Infinity,
          bMaxX = -Infinity,
          bMaxY = -Infinity

        bl.polygons.forEach((poly, li) => {
          if (!poly || poly.length < 3) return
          ctx.beginPath()
          poly.forEach(([px, py], idx) => {
            const cx = dx + px * scale
            const cy = dy + py * scale
            bMinX = Math.min(bMinX, cx)
            bMinY = Math.min(bMinY, cy)
            bMaxX = Math.max(bMaxX, cx)
            bMaxY = Math.max(bMaxY, cy)
            if (idx === 0) ctx.moveTo(cx, cy)
            else ctx.lineTo(cx, cy)
          })
          ctx.closePath()
          ctx.fillStyle = li === 0 ? fill : fill.replace(/0\.\d+\)/, '0.16)')
          ctx.fill()
          ctx.strokeStyle = stroke
          ctx.lineWidth = isSelected ? 2.5 : 1.25
          ctx.stroke()
        })

        if (bMinX < Infinity) {
          hitRegions.current.push({
            id: bl.block_id,
            bayIdx: bIdx,
            minX: bMinX,
            minY: bMinY,
            maxX: bMaxX,
            maxY: bMaxY,
          })
          ctx.fillStyle = '#f8fafc'
          ctx.font = '600 10px "JetBrains Mono", monospace'
          ctx.textAlign = 'center'
          ctx.textBaseline = 'middle'
          ctx.fillText(`B${bl.block_id}`, (bMinX + bMaxX) / 2, (bMinY + bMaxY) / 2)
          ctx.textAlign = 'left'
          ctx.textBaseline = 'alphabetic'
        }
      })

      // Bay border
      ctx.strokeStyle = '#334155'
      ctx.lineWidth = 1.5
      ctx.strokeRect(dx, dy, drawW, drawH)
    })
  }, [bays, blocks, currentTime, selectedBlockId, blastRadius, event])

  const handleClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    const hit = [...hitRegions.current]
      .reverse()
      .find((r) => x >= r.minX && x <= r.maxX && y >= r.minY && y <= r.maxY)
    onSelectBlock(hit ? hit.id : null)
  }

  return (
    <div className="relative h-[300px] w-full rounded-xl border border-slate-800 bg-slate-950/60 overflow-hidden">
      <canvas ref={canvasRef} onClick={handleClick} className="h-full w-full cursor-pointer" />
      <div className="absolute bottom-2 right-3 flex items-center gap-3 text-[10px] font-mono text-slate-400">
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-sm bg-rose-500/80" /> Seed / Zone
        </span>
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-sm bg-amber-400/80" /> Blast Radius
        </span>
        <span className="flex items-center gap-1">
          <span className="h-2 w-2 rounded-sm bg-slate-500/80" /> Frozen
        </span>
      </div>
    </div>
  )
}
