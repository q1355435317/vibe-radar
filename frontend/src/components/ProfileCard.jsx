import { useRef, useEffect } from 'react'
import { motion } from 'framer-motion'
import './ProfileCard.css'

function drawRadar(canvas, radarData) {
  if (!canvas || !radarData) return
  const ctx = canvas.getContext('2d')
  const w = canvas.width
  const h = canvas.height
  const cx = w / 2
  const cy = h / 2
  const radius = Math.min(cx, cy) - 40

  ctx.clearRect(0, 0, w, h)

  const labels = Object.keys(radarData)
  const values = Object.values(radarData)
  const n = labels.length
  if (n === 0) return

  const angleStep = (2 * Math.PI) / n
  const startAngle = -Math.PI / 2

  // Draw grid rings
  for (let ring = 1; ring <= 4; ring++) {
    const r = (radius * ring) / 4
    ctx.beginPath()
    for (let i = 0; i <= n; i++) {
      const angle = startAngle + i * angleStep
      const x = cx + r * Math.cos(angle)
      const y = cy + r * Math.sin(angle)
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)
    }
    ctx.strokeStyle = 'rgba(136, 136, 160, 0.2)'
    ctx.lineWidth = 1
    ctx.stroke()
  }

  // Draw axes
  for (let i = 0; i < n; i++) {
    const angle = startAngle + i * angleStep
    ctx.beginPath()
    ctx.moveTo(cx, cy)
    ctx.lineTo(cx + radius * Math.cos(angle), cy + radius * Math.sin(angle))
    ctx.strokeStyle = 'rgba(136, 136, 160, 0.15)'
    ctx.stroke()
  }

  // Draw data polygon
  ctx.beginPath()
  for (let i = 0; i <= n; i++) {
    const idx = i % n
    const angle = startAngle + idx * angleStep
    const val = (values[idx] || 0) / 100
    const x = cx + radius * val * Math.cos(angle)
    const y = cy + radius * val * Math.sin(angle)
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)
  }
  ctx.fillStyle = 'rgba(108, 92, 231, 0.25)'
  ctx.fill()
  ctx.strokeStyle = '#6c5ce7'
  ctx.lineWidth = 2
  ctx.stroke()

  // Draw data points
  for (let i = 0; i < n; i++) {
    const angle = startAngle + i * angleStep
    const val = (values[i] || 0) / 100
    const x = cx + radius * val * Math.cos(angle)
    const y = cy + radius * val * Math.sin(angle)

    ctx.beginPath()
    ctx.arc(x, y, 4, 0, 2 * Math.PI)
    ctx.fillStyle = '#6c5ce7'
    ctx.fill()
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 1.5
    ctx.stroke()
  }

  // Draw labels
  ctx.font = '12px Inter, sans-serif'
  ctx.fillStyle = '#e8e8f0'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'

  for (let i = 0; i < n; i++) {
    const angle = startAngle + i * angleStep
    const labelR = radius + 24
    const x = cx + labelR * Math.cos(angle)
    const y = cy + labelR * Math.sin(angle)

    ctx.fillText(`${labels[i]}`, x, y - 8)
    ctx.fillStyle = '#8888a0'
    ctx.font = '10px Inter, sans-serif'
    ctx.fillText(`${values[i]}`, x, y + 8)
    ctx.fillStyle = '#e8e8f0'
    ctx.font = '12px Inter, sans-serif'
  }
}

export default function ProfileCard({ profile }) {
  const canvasRef = useRef()

  useEffect(() => {
    if (profile?.radar) {
      drawRadar(canvasRef.current, profile.radar)
    }
  }, [profile])

  if (!profile) return null

  return (
    <motion.div
      className="profile-card card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
    >
      <div className="profile-header">
        <h3>审美侧写</h3>
        {profile.archetype && (
          <span className="archetype-badge">{profile.archetype}</span>
        )}
      </div>

      <div className="profile-body">
        <div className="radar-section">
          <canvas
            ref={canvasRef}
            width={320}
            height={320}
            className="radar-canvas"
          />
        </div>

        <div className="profile-text-section">
          {profile.profile && (
            <p className="profile-text">{profile.profile}</p>
          )}

          {profile.aesthetic_dna?.length > 0 && (
            <div className="dna-tags">
              <span className="dna-label">审美 DNA:</span>
              {profile.aesthetic_dna.map((dna, i) => (
                <span key={i} className="dna-tag">{dna}</span>
              ))}
            </div>
          )}
        </div>
      </div>
    </motion.div>
  )
}
