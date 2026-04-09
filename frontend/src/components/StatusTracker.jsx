import { motion } from 'framer-motion'
import './StatusTracker.css'

const STAGES = [
  { key: 'pending', label: '等待中', icon: '⏳' },
  { key: 'extracting_graph', label: '提取实体', icon: '🔍' },
  { key: 'profiling', label: '心理侧写', icon: '🧠' },
  { key: 'recommending', label: '生成推荐', icon: '✨' },
  { key: 'completed', label: '完成', icon: '🎯' },
]

function getStageIndex(status) {
  const idx = STAGES.findIndex((s) => s.key === status)
  return idx >= 0 ? idx : 0
}

export default function StatusTracker({ status, error }) {
  const currentIdx = getStageIndex(status)
  const isFailed = status === 'failed'

  return (
    <motion.div
      className="status-tracker card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <h3 className="tracker-title">分析进度</h3>

      {isFailed ? (
        <div className="tracker-error">
          <div>分析失败</div>
          {error && <div className="tracker-error-detail">{error}</div>}
        </div>
      ) : (
        <div className="stages">
          {STAGES.map((stage, idx) => {
            const isActive = idx === currentIdx
            const isDone = idx < currentIdx
            return (
              <div
                key={stage.key}
                className={`stage ${isDone ? 'done' : ''} ${isActive ? 'active' : ''}`}
              >
                <div className="stage-icon">
                  {isDone ? '✓' : stage.icon}
                </div>
                <span className="stage-label">{stage.label}</span>
                {idx < STAGES.length - 1 && (
                  <div className={`stage-connector ${isDone ? 'done' : ''}`} />
                )}
              </div>
            )
          })}
        </div>
      )}

      {status !== 'completed' && !isFailed && (
        <div className="pulse-bar">
          <motion.div
            className="pulse-fill"
            animate={{ width: `${((currentIdx + 1) / STAGES.length) * 100}%` }}
            transition={{ duration: 0.6 }}
          />
        </div>
      )}
    </motion.div>
  )
}
