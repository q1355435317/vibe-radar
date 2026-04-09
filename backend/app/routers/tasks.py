"""
Task Router — Submit and poll analysis tasks.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.models import (
    TaskData,
    TaskStatus,
    TaskSubmitRequest,
    TaskSubmitResponse,
    TaskStatusResponse,
)
from app.services import pipeline
from app.db.memory_store import get_graph_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/tasks", tags=["tasks"])

# ── In-memory task store ─────────────────────────────────────────────────────
_tasks: dict[str, TaskData] = {}


@router.post("", response_model=TaskSubmitResponse)
async def submit_task(req: TaskSubmitRequest):
    """
    Submit a new analysis task.
    Returns a task_id for polling. The pipeline runs in the background.
    """
    task = TaskData(user_input=req.user_input)
    _tasks[task.task_id] = task

    # Launch pipeline as a background coroutine
    asyncio.create_task(pipeline.execute(task))

    logger.info(f"[Router] Task submitted: {task.task_id}")
    return TaskSubmitResponse(task_id=task.task_id, status=task.status)


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """
    Poll the current status and partial results of a task.
    """
    task = _tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    return TaskStatusResponse(
        task_id=task.task_id,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at,
        extraction=task.extraction,
        profile=task.profile,
        recommendations=task.recommendations,
        graph_data=task.graph_data,
        error=task.error,
    )


@router.get("", response_model=list[TaskSubmitResponse])
async def list_tasks():
    """List all tasks (most recent first)."""
    tasks = sorted(_tasks.values(), key=lambda t: t.created_at, reverse=True)
    return [
        TaskSubmitResponse(task_id=t.task_id, status=t.status)
        for t in tasks[:50]
    ]


@router.get("/graph/full")
async def get_full_graph():
    """Return the full accumulated graph data across all tasks."""
    store = get_graph_store()
    return store.export_json()
