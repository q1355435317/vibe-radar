"""
Pydantic data models for the Vibe-Radar system.
Defines Task states, request/response schemas, and graph structures.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ── Task State Machine ───────────────────────────────────────────────────────

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    EXTRACTING_GRAPH = "extracting_graph"
    PROFILING = "profiling"
    RECOMMENDING = "recommending"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskData(BaseModel):
    """Internal task record stored in the task store."""
    task_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    status: TaskStatus = TaskStatus.PENDING
    user_input: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Results populated by each pipeline stage
    extraction: dict[str, Any] | None = None
    profile: dict[str, Any] | None = None
    recommendations: dict[str, Any] | None = None
    graph_data: GraphData | None = None

    error: str | None = None


# ── API Schemas ──────────────────────────────────────────────────────────────

class TaskSubmitRequest(BaseModel):
    user_input: str = Field(..., min_length=1, description="用户的自然语言偏好描述")


class TaskSubmitResponse(BaseModel):
    task_id: str
    status: TaskStatus


class TaskStatusResponse(BaseModel):
    task_id: str
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    extraction: dict[str, Any] | None = None
    profile: dict[str, Any] | None = None
    recommendations: dict[str, Any] | None = None
    graph_data: GraphData | None = None
    error: str | None = None


# ── Graph Data Structures ────────────────────────────────────────────────────

class GraphNode(BaseModel):
    id: str
    label: str
    type: str  # game, mechanic, emotion, recommend
    properties: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    source: str  # node id
    target: str  # node id
    relation: str
    weight: float = 1.0


class GraphData(BaseModel):
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)
