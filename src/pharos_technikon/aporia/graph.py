from __future__ import annotations

from collections import deque
from typing import Any

from pydantic import Field

from ..models import FrozenModel
from .enums import NodeType, RelationType


class CausalNode(FrozenModel):
    node_id: str
    node_type: NodeType
    label: str
    properties: dict[str, Any] = Field(default_factory=dict)


class CausalEdge(FrozenModel):
    source_id: str
    target_id: str
    relation: RelationType
    evidence_ref: str | None = None


class CausalRepairGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, CausalNode] = {}
        self.edges: list[CausalEdge] = []

    def add_node(self, node: CausalNode) -> None:
        self.nodes[node.node_id] = node

    def add_edge(self, edge: CausalEdge) -> None:
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            raise ValueError(f"edge references non-existent node: {edge}")
        self.edges.append(edge)

    def find_shortest_repair_path(self, start_error_id: str) -> list[CausalNode]:
        if start_error_id not in self.nodes:
            return []

        adj: dict[str, list[tuple[str, RelationType]]] = {nid: [] for nid in self.nodes}
        for edge in self.edges:
            adj[edge.source_id].append((edge.target_id, edge.relation))

        queue: deque[tuple[str, list[str]]] = deque([(start_error_id, [start_error_id])])
        visited = {start_error_id}

        while queue:
            curr_id, path = queue.popleft()
            curr_node = self.nodes[curr_id]
            if curr_node.node_type == NodeType.RESOLUTION or (
                curr_node.node_type == NodeType.OUTCOME
                and curr_node.properties.get("status") == "SUCCESS"
            ):
                return [self.nodes[nid] for nid in path]

            for next_id, _relation in adj.get(curr_id, []):
                if next_id not in visited:
                    visited.add(next_id)
                    queue.append((next_id, [*path, next_id]))

        return []
