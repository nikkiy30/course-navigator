from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class GraphNode(BaseModel):
    """GraphDB（Neo4j）に投影されるノード表現"""

    model_config = ConfigDict(extra="forbid")

    node_id: str = Field(..., description="グラフ内での一意識別子")
    labels: list[str] = Field(..., description="ノードラベル（例: ['Course'], ['CourseOffering']）")
    properties: dict[str, Any] = Field(default_factory=dict, description="ノードプロパティ")


class GraphRelationship(BaseModel):
    """GraphDB（Neo4j）に投影されるエッジ表現"""

    model_config = ConfigDict(extra="forbid")

    rel_id: str | None = Field(default=None, description="エッジの一意識別子")
    start_node_id: str = Field(..., description="接続元ノードID")
    end_node_id: str = Field(..., description="接続先ノードID")
    rel_type: str = Field(..., description="リレーション種別（例: 'INSTANCE_OF', 'COVERS'）")
    properties: dict[str, Any] = Field(
        default_factory=dict,
        description="エッジプロパティ（method, confidence, review_status, evidence_id 等）",
    )


class GraphProjection(BaseModel):
    """抽出データセットから GraphDB へ投影するための構造"""

    model_config = ConfigDict(extra="forbid")

    nodes: list[GraphNode] = Field(default_factory=list, description="投影対象ノード一覧")
    relationships: list[GraphRelationship] = Field(default_factory=list, description="投影対象リレーション一覧")
    cypher_queries: list[str] = Field(
        default_factory=list,
        description="冪等投入または検証用の Cypher クエリ例",
    )
