"""
Graph Repository — Abstract interface for graph data persistence.
Implements the Repository Pattern so backends can be swapped via config.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.models import GraphData, GraphNode, GraphEdge


class GraphRepository(ABC):
    """Abstract base class for all graph storage backends."""

    @abstractmethod
    def add_node(self, node: GraphNode) -> None: ...

    @abstractmethod
    def add_edge(self, edge: GraphEdge) -> None: ...

    @abstractmethod
    def get_node(self, node_id: str) -> GraphNode | None: ...

    @abstractmethod
    def query_neighbors(self, node_id: str, depth: int = 1) -> GraphData: ...

    @abstractmethod
    def get_full_graph(self) -> GraphData: ...

    @abstractmethod
    def merge_graph(self, data: GraphData) -> None:
        """Merge new nodes/edges into the existing graph (upsert semantics)."""
        ...

    @abstractmethod
    def export_json(self) -> dict[str, Any]: ...
