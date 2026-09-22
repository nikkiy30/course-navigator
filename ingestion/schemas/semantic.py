from pydantic import BaseModel, ConfigDict, Field


class Topic(BaseModel):
    """授業で扱うテーマ・概念・知識要素（オントロジー・知識体系への接続単位）"""

    model_config = ConfigDict(extra="forbid")

    topic_id: str = Field(..., description="トピックの一意識別子（例: topic-record-organization）")
    name: str = Field(..., description="トピック・概念の正規化名称（例: 記録の整理, リレーショナルモデル）")
    description: str | None = Field(default=None, description="トピックの概要説明")
    aliases: list[str] = Field(default_factory=list, description="表記揺れ・別名リスト")
    cs2023_mapping: str | None = Field(
        default=None,
        description="CS2023 Knowledge Unit / Topic へのマッピング候補ID（例: 'SDF-Algorithms'）",
    )
    evidence_fragment_id: str | None = Field(
        default=None,
        description="トピック抽出の根拠となった SourceFragment の ID",
    )


class LearningOutcome(BaseModel):
    """授業を通じて修得・達成すべき到達目標・技能（テーマと分離して管理）"""

    model_config = ConfigDict(extra="forbid")

    outcome_id: str = Field(..., description="到達目標の一意識別子（例: lo-s01-01）")
    course_offering_id: str = Field(..., description="紐付く CourseOffering の ID")
    description: str = Field(..., description="到達目標の記述（例: 観測データの欠損を検知し補正手順を記述できる）")
    bloom_level: str | None = Field(
        default=None,
        description="ブルームのタキソノミー水準（Remember, Understand, Apply, Analyze, Evaluate, Create）",
    )
    evidence_fragment_id: str | None = Field(
        default=None,
        description="到達目標抽出の根拠となった SourceFragment の ID",
    )
