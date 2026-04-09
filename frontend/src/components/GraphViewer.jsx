import { useRef, useCallback, useEffect, useState } from 'react'
import ForceGraph2D from 'react-force-graph-2d'
import { motion } from 'framer-motion'
import './GraphViewer.css'

const TYPE_COLORS = {
  game: '#4a9eff',
  mechanic: '#51cf66',
  emotion: '#ff6b6b',
  recommend: '#ffd43b',
}

const TYPE_SIZES = {
  game: 8,
  mechanic: 6,
  emotion: 7,
  recommend: 7,
}

export default function GraphViewer({ graphData }) {
  const graphRef = useRef()
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 })
  const containerRef = useRef()

  // Convert graphData to force-graph format
  const data = {
    nodes: (graphData?.nodes || []).map((n) => ({
      id: n.id,
      label: n.label,
      type: n.type,
      color: TYPE_COLORS[n.type] || '#888',
      val: TYPE_SIZES[n.type] || 5,
      ...n.properties,
    })),
    links: (graphData?.edges || []).map((e) => ({
      source: e.source,
      target: e.target,
      label: e.relation,
      weight: e.weight || 0.5,
    })),
  }

  // Auto-resize
  useEffect(() => {
    if (!containerRef.current) return
    const observer = new ResizeObserver(([entry]) => {
      setDimensions({
        width: entry.contentRect.width,
        height: Math.max(entry.contentRect.height, 450),
      })
    })
    observer.observe(containerRef.current)
    return () => observer.disconnect()
  }, [])

  // Zoom to fit after data loads
  useEffect(() => {
    if (graphRef.current && data.nodes.length > 0) {
      setTimeout(() => graphRef.current.zoomToFit(400, 40), 500)
    }
  }, [data.nodes.length])

  const paintNode = useCallback((node, ctx, globalScale) => {
    const size = node.val || 5
    const fontSize = Math.max(10 / globalScale, 3)

    // Glow effect
    ctx.shadowColor = node.color
    ctx.shadowBlur = 8

    // Circle
    ctx.beginPath()
    ctx.arc(node.x, node.y, size, 0, 2 * Math.PI)
    ctx.fillStyle = node.color
    ctx.fill()

    // Reset shadow
    ctx.shadowBlur = 0

    // Label
    if (globalScale > 0.6) {
      ctx.font = `${fontSize}px Inter, sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'top'
      ctx.fillStyle = '#e8e8f0'
      ctx.fillText(node.label, node.x, node.y + size + 3)
    }
  }, [])

  const paintLink = useCallback((link, ctx) => {
    const weight = link.weight || 0.5
    ctx.strokeStyle = `rgba(108, 92, 231, ${0.2 + weight * 0.4})`
    ctx.lineWidth = 0.5 + weight * 2

    ctx.beginPath()
    ctx.moveTo(link.source.x, link.source.y)
    ctx.lineTo(link.target.x, link.target.y)
    ctx.stroke()
  }, [])

  if (!graphData || data.nodes.length === 0) return null

  return (
    <motion.div
      className="graph-viewer card"
      ref={containerRef}
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6 }}
    >
      <div className="graph-header">
        <h3>审美图谱</h3>
        <div className="graph-legend">
          {Object.entries(TYPE_COLORS).map(([type, color]) => (
            <span key={type} className="legend-item">
              <span className="legend-dot" style={{ background: color }} />
              {type === 'game' ? '游戏' : type === 'mechanic' ? '机制' : type === 'emotion' ? '情绪' : '推荐'}
            </span>
          ))}
        </div>
      </div>

      <div className="graph-container">
        <ForceGraph2D
          ref={graphRef}
          graphData={data}
          width={dimensions.width - 50}
          height={dimensions.height - 80}
          backgroundColor="transparent"
          nodeCanvasObject={paintNode}
          linkCanvasObject={paintLink}
          nodePointerAreaPaint={(node, color, ctx) => {
            ctx.beginPath()
            ctx.arc(node.x, node.y, (node.val || 5) + 4, 0, 2 * Math.PI)
            ctx.fillStyle = color
            ctx.fill()
          }}
          d3AlphaDecay={0.02}
          d3VelocityDecay={0.3}
          cooldownTicks={100}
          enableNodeDrag={true}
          enableZoomInteraction={true}
        />
      </div>
    </motion.div>
  )
}
