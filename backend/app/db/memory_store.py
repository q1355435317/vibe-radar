"""
In-Memory Graph Store — Dict-based implementation of GraphRepository.
Suitable for development and single-instance deployments.
Can be replaced with KuzuDB or Neo4j by swapping config.database.backend.
"""

from __future__ import annotations

import json
from collections import defaultdict
from typing import Any

from app.models import GraphData, GraphNode, GraphEdge
from app.db.repository import GraphRepository


class MemoryGraphStore(GraphRepository):
    """Thread-safe (GIL-protected) in-memory graph storage."""

    def __init__(self) -> None:
        self._nodes: dict[str, GraphNode] = {}
        self._edges: list[GraphEdge] = []
        self._adjacency: dict[str, set[str]] = defaultdict(set)

    def add_node(self, node: GraphNode) -> None:
        self._nodes[node.id] = node

    def add_edge(self, edge: GraphEdge) -> None:
        self._edges.append(edge)
        self._adjacency[edge.source].add(edge.target)
        self._adjacency[edge.target].add(edge.source)

    def get_node(self, node_id: str) -> GraphNode | None:
        return self._nodes.get(node_id)

    def query_neighbors(self, node_id: str, depth: int = 1) -> GraphData:
        visited: set[str] = set()
        frontier = {node_id}

        for _ in range(depth):
            next_frontier: set[str] = set()
            for nid in frontier:
                if nid in visited:
                    continue
                visited.add(nid)
                next_frontier.update(self._adjacency.get(nid, set()))
            frontier = next_frontier - visited

        visited.update(frontier)

        nodes = [n for nid, n in self._nodes.items() if nid in visited]
        edges = [
            e for e in self._edges
            if e.source in visited and e.target in visited
        ]
        return GraphData(nodes=nodes, edges=edges)

    def get_full_graph(self) -> GraphData:
        return GraphData(
            nodes=list(self._nodes.values()),
            edges=list(self._edges),
        )

    def merge_graph(self, data: GraphData) -> None:
        for node in data.nodes:
            self._nodes[node.id] = node
        for edge in data.edges:
            # Avoid duplicate edges
            existing = any(
                e.source == edge.source and e.target == edge.target and e.relation == edge.relation
                for e in self._edges
            )
            if not existing:
                self.add_edge(edge)

    def export_json(self) -> dict[str, Any]:
        graph = self.get_full_graph()
        return json.loads(graph.model_dump_json())


# ── Singleton factory ────────────────────────────────────────────────────────

_store_instance: MemoryGraphStore | None = None


def get_graph_store() -> MemoryGraphStore:
    """Return the singleton graph store instance."""
    global _store_instance
    if _store_instance is None:
        _store_instance = MemoryGraphStore()
    return _store_instance
