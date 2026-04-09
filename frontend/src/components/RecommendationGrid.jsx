import { motion } from 'framer-motion'
import './RecommendationGrid.css'

const MEDIA_ICONS = {
  '游戏': '🎮',
  '电影': '🎬',
  '音乐': '🎵',
  '书籍': '📚',
  '动漫': '🎨',
}

export default function RecommendationGrid({ recommendations }) {
  if (!recommendations?.recommendations?.length) return null

  const items = recommendations.recommendations

  return (
    <motion.div
      className="rec-grid-wrapper card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.4 }}
    >
      <h3 className="rec-title">跨媒介推荐</h3>

      <div className="rec-grid">
        {items.map((rec, idx) => (
          <motion.div
            key={idx}
            className="rec-card"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: 0.1 * idx }}
          >
            <div className="rec-card-header">
              <span className="rec-media-icon">
                {MEDIA_ICONS[rec.media_type] || '📌'}
              </span>
              <span className="rec-media-type">{rec.media_type}</span>
              <span className="rec-vibe-match">{rec.vibe_match}%</span>
            </div>

            <h4 className="rec-card-title">{rec.title}</h4>
            <p className="rec-card-reason">{rec.reason}</p>

            {rec.emotions?.length > 0 && (
              <div className="rec-emotions">
                {rec.emotions.map((emo, i) => (
                  <span key={i} className="rec-emotion-tag">{emo}</span>
                ))}
              </div>
            )}

            <div className="vibe-bar">
              <motion.div
                className="vibe-fill"
                initial={{ width: 0 }}
                animate={{ width: `${rec.vibe_match}%` }}
                transition={{ duration: 0.8, delay: 0.2 * idx }}
              />
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  )
}
