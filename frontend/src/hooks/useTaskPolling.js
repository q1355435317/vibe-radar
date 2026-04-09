import { useState, useEffect, useRef, useCallback } from 'react'
import { getTaskStatus } from '../api'

const TERMINAL_STATUSES = ['completed', 'failed']

export function useTaskPolling(taskId, intervalMs = 1500) {
  const [task, setTask] = useState(null)
  const [isPolling, setIsPolling] = useState(false)
  const timerRef = useRef(null)

  const stopPolling = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
    setIsPolling(false)
  }, [])

  useEffect(() => {
    if (!taskId) {
      stopPolling()
      return
    }

    setIsPolling(true)

    const poll = async () => {
      try {
        const data = await getTaskStatus(taskId)
        setTask(data)

        if (TERMINAL_STATUSES.includes(data.status)) {
          stopPolling()
        }
      } catch (err) {
        console.error('Polling error:', err)
        stopPolling()
      }
    }

    // Immediate first poll
    poll()

    timerRef.current = setInterval(poll, intervalMs)

    return () => stopPolling()
  }, [taskId, intervalMs, stopPolling])

  return { task, isPolling }
}
