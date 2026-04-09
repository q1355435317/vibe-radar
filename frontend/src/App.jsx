import { useState, useEffect } from 'react'
import { AnimatePresence } from 'framer-motion'
import InputPanel from './components/InputPanel'
import StatusTracker from './components/StatusTracker'
import GraphViewer from './components/GraphViewer'
import ProfileCard from './components/ProfileCard'
import RecommendationGrid from './components/RecommendationGrid'
import { useTaskPolling } from './hooks/useTaskPolling'
import { submitTask, getDomainConfig } from './api'
import './App.css'

export default function App() {
  const [taskId, setTaskId] = useState(null)
  const [domainConfig, setDomainConfig] = useState(null)
  const [error, setError] = useState(null)

  const { task, isPolling } = useTaskPolling(taskId)

  // Load domain config on mount
  useEffect(() => {
    getDomainConfig()
      .then(setDomainConfig)
      .catch(() => {
        // Backend might not be ready yet
        setDomainConfig({
          name: 'Vibe-Radar',
          input_placeholder: '请描述你喜欢的游戏，以及它们让你感受到了什么...',
          polling_interval_ms: 1500,
        })
      })
  }, [])

  const handleSubmit = async (userInput) => {
    setError(null)
    try {
      const result = await submitTask(userInput)
      setTaskId(result.task_id)
    } catch (err) {
      setError('提交失败，请确认后端服务已启动')
      console.error(err)
    }
  }

  const isCompleted = task?.status === 'completed'

  return (
    <div className="app">
      <div className="app-container">
        <InputPanel
          onSubmit={handleSubmit}
          isLoading={isPolling}
          placeholder={domainConfig?.input_placeholder}
        />

        {error && <div className="error-banner">{error}</div>}

        <AnimatePresence>
          {task && <StatusTracker status={task.status} error={task.error} />}
        </AnimatePresence>

        <AnimatePresence>
          {isCompleted && task.graph_data && (
            <GraphViewer graphData={task.graph_data} />
          )}
        </AnimatePresence>

        <AnimatePresence>
          {isCompleted && task.profile && (
            <ProfileCard profile={task.profile} />
          )}
        </AnimatePresence>

        <AnimatePresence>
          {isCompleted && task.recommendations && (
            <RecommendationGrid recommendations={task.recommendations} />
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
