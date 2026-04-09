"""
Multi-Agent Pipeline Orchestrator
Executes the agent pipeline in sequence, updating task status at each step
and persisting graph data after completion.
"""

from __future__ import annotations

import logging
import hashlib
import sys
import traceback
from datetime import datetime

from app.models import TaskData, TaskStatus, GraphData, GraphNode, GraphEdge
from app.services.agents import extractor, profiler, recommender
from app.db.memory_store import get_graph_store

logger = logging.getLogger(__name__)


def _make_node_id(label: str, node_type: str) -> str:
    """Generate a deterministic node ID from label + type."""
    raw = f"{node_type}:{label}"
    return hashlib.md5(raw.encode()).hexdigest()[:10]


def _build_graph_from_results(
    extraction: dict,
    recommendation: dict,
) -> GraphData:
    """Convert agent results into GraphData for visualization and storage."""
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []
    seen_ids: set[str] = set()

    # Add entity nodes (games)
    for entity in extraction.get("entities", []):
        nid = _make_node_id(entity["name"], entity.get("type", "game"))
        if nid not in seen_ids:
            nodes.append(GraphNode(
                id=nid,
                label=entity["name"],
                type=entity.get("type", "game"),
                properties={"tags": entity.get("tags", [])},
            ))
            seen_ids.add(nid)

    # Add mechanic nodes
    for mech in extraction.get("mechanics", []):
        nid = _make_node_id(mech, "mechanic")
        if nid not in seen_ids:
            nodes.append(GraphNode(id=nid, label=mech, type="mechanic"))
            seen_ids.add(nid)

    # Add emotion nodes
    for emo in extraction.get("emotions", []):
        nid = _make_node_id(emo, "emotion")
        if nid not in seen_ids:
            nodes.append(GraphNode(id=nid, label=emo, type="emotion"))
            seen_ids.add(nid)

    # Link entities to their mechanics and emotions
    for entity in extraction.get("entities", []):
        eid = _make_node_id(entity["name"], entity.get("type", "game"))
        for tag in entity.get("tags", []):
            # Try matching to mechanic or emotion
            mid = _make_node_id(tag, "mechanic")
            emid = _make_node_id(tag, "emotion")
            if mid in seen_ids:
                edges.append(GraphEdge(source=eid, target=mid, relation="包含机制", weight=0.7))
            elif emid in seen_ids:
                edges.append(GraphEdge(source=eid, target=emid, relation="唤起情绪", weight=0.8))

    # Add recommendation nodes and edges
    for rec in recommendation.get("recommendations", []):
        nid = _make_node_id(rec["title"], "recommend")
        if nid not in seen_ids:
            nodes.append(GraphNode(
                id=nid,
                label=rec["title"],
                type="recommend",
                properties={
                    "media_type": rec.get("media_type", ""),
                    "reason": rec.get("reason", ""),
                    "vibe_match": rec.get("vibe_match", 0),
                },
            ))
            seen_ids.add(nid)

    # Add cross-reference edges from LLM
    for ge in recommendation.get("graph_edges", []):
        src_id = _make_node_id(ge["from"], "game")
        tgt_id = _make_node_id(ge["to"], "recommend")
        # Try multiple type combinations to find matching nodes
        for src_type in ["game", "emotion", "mechanic"]:
            candidate = _make_node_id(ge["from"], src_type)
            if candidate in seen_ids:
                src_id = candidate
                break
        for tgt_type in ["recommend", "game", "emotion"]:
            candidate = _make_node_id(ge["to"], tgt_type)
            if candidate in seen_ids:
                tgt_id = candidate
                break

        if src_id in seen_ids and tgt_id in seen_ids:
            edges.append(GraphEdge(
                source=src_id,
                target=tgt_id,
                relation=ge.get("relation", "关联"),
                weight=ge.get("weight", 0.5),
            ))

    return GraphData(nodes=nodes, edges=edges)


async def execute(task: TaskData) -> None:
    """
    Run the full agent pipeline, updating the task in-place at each step.
    This function is designed to be called from a BackgroundTask.
    """
    def _log(msg: str):
        """Double-write: logger + print(flush) to guarantee visibility."""
        logger.info(msg)
        print(msg, flush=True)

    try:
        # ── Stage 1: Extraction ──────────────────────────────────────
        task.status = TaskStatus.EXTRACTING_GRAPH
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Extracting...")

        extraction = await extractor.run(task.user_input)
        task.extraction = extraction
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Extraction done.")

        # ── Stage 2: Profiling ───────────────────────────────────────
        task.status = TaskStatus.PROFILING
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Profiling...")

        profile = await profiler.run(extraction)
        task.profile = profile
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Profiling done.")

        # ── Stage 3: Recommending ────────────────────────────────────
        task.status = TaskStatus.RECOMMENDING
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Recommending...")

        recommendations = await recommender.run(extraction, profile)
        task.recommendations = recommendations
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Recommending done.")

        # ── Build & persist graph ────────────────────────────────────
        graph_data = _build_graph_from_results(extraction, recommendations)
        task.graph_data = graph_data

        # Persist to the graph store (data sedimentation)
        store = get_graph_store()
        store.merge_graph(graph_data)
        _log(
            f"[Pipeline] Task {task.task_id}: Graph stored — "
            f"{len(graph_data.nodes)} nodes, {len(graph_data.edges)} edges"
        )

        # ── Done ─────────────────────────────────────────────────────
        task.status = TaskStatus.COMPLETED
        task.updated_at = datetime.utcnow()
        _log(f"[Pipeline] Task {task.task_id}: Completed!")

    except Exception as e:
        tb = traceback.format_exc()
        error_detail = f"{type(e).__name__}: {e}"
        print(f"\n{'='*60}", flush=True)
        print(f"[Pipeline] Task {task.task_id} FAILED!", flush=True)
        print(f"Error: {error_detail}", flush=True)
        print(f"Traceback:\n{tb}", flush=True)
        print(f"{'='*60}\n", flush=True)
        logger.exception(f"[Pipeline] Task {task.task_id} failed: {error_detail}")
        task.status = TaskStatus.FAILED
        task.error = error_detail
        task.updated_at = datetime.utcnow()
