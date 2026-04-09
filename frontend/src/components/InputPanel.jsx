import { useState } from 'react'
import { motion } from 'framer-motion'
import './InputPanel.css'

export default function InputPanel({ onSubmit, isLoading, placeholder }) {
  const [text, setText] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (text.trim() && !isLoading) {
      onSubmit(text.trim())
    }
  }

  return (
    <motion.div
      className="input-panel card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <h2 className="input-title">Vibe-Radar</h2>
      <p className="input-subtitle">描述你的审美偏好，解锁跨媒介审美图谱</p>

      <form onSubmit={handleSubmit}>
        <textarea
          className="input-textarea"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={placeholder || '请描述你喜欢的游戏，以及它们让你感受到了什么...'}
          rows={5}
          disabled={isLoading}
        />
        <button
          type="submit"
          className="submit-btn"
          disabled={!text.trim() || isLoading}
        >
          {isLoading ? '分析中...' : '开始审美图谱分析'}
        </button>
      </form>
    </motion.div>
  )
}
