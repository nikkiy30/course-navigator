from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class RelationType(str, Enum):
    """エンティティ間の関係種別"""

    INSTANCE_OF = "INSTANCE_OF"  # (:CourseOffering)-[:INSTANCE_OF]->(:Course)
    TAUGHT_BY = "TAUGHT_BY"  # (:CourseOffering)-[:TAUGHT_BY]->(:Instructor)
    PLACED_IN = "PLACED_IN"  # (:Course)-[:PLACED_IN]->(:CurriculumSlot)
    PART_OF = "PART_OF"  # (:CurriculumSlot)-[:PART_OF]->(:CurriculumGroup)
    COVERS = "COVERS"  # (:CourseOffering)-[:COVERS]->(:Topic)
    HAS_OUTCOME = "HAS_OUTCOME"  # (:CourseOffering)-[:HAS_OUTCOME]->(:LearningOutcome)
    FORMAL_PREREQUISITE = "FORMAL_PREREQUISITE"  # 正式な履修前提条件（履修不可となる強い制約）
    ASSUMES_KNOWLEDGE = "ASSUMES_KNOWLEDGE"  # 学習上の前提知識・トピック
    RECOMMENDED_BEFORE = "RECOMMENDED_BEFORE"  # 推奨履修順（望ましいが必須ではない）
    ADMIN_RELATED_TO = "ADMIN_RELATED_TO"  # 運営・同一系統による事務的関連
    MAPS_TO = "MAPS_TO"  # CS2023 基準オントロジーへの対応関係


class ExtractionMethod(str, Enum):
    """抽出の手法・経路"""

    RULE_BASED = "rule_based"  # 正規表現・ルールベース抽出
    LLM_EXTRACTED = "llm_extracted"  # LLM推論による抽出
    OFFICIAL_CATALOG = "official_catalog"  # 公式シラバス等の直接明記
    MANUAL = "manual"  # 人手による登録・修正


class ReviewStatus(str, Enum):
    """抽出関係の確認・承認状態"""

    CANDIDATE = "candidate"  # 抽出直後の未検証候補
    REVIEWED = "reviewed"  # 人または検証ルールによる確認済み
    APPROVED = "approved"  # 正式データとして承認
    REJECTED = "rejected"  # 誤抽出として却下


class EvidenceBackedRelation(BaseModel):
    """根拠・抽出手法・信頼度・確認状態を付帯したエンティティ間リレーション"""

    model_config = ConfigDict(extra="forbid")

    relation_id: str | None = Field(default=None, description="リレーションの一意識別子")
    subject_type: str = Field(..., description="始点ノード種別（Course, CourseOffering 等）")
    subject_id: str = Field(..., description="始点ノードの識別子")
    relation_type: RelationType = Field(..., description="関係種別")
    object_type: str = Field(..., description="終点ノード種別（Course, Topic, LearningOutcome 等）")
    object_id: str = Field(..., description="終点ノードの識別子")
    evidence_fragment_id: str | None = Field(
        default=None,
        description="関係の根拠となった SourceFragment の ID",
    )
    method: ExtractionMethod = Field(
        default=ExtractionMethod.RULE_BASED,
        description="抽出手法",
    )
    review_status: ReviewStatus = Field(
        default=ReviewStatus.CANDIDATE,
        description="確認・承認状態",
    )
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="抽出の信頼度スコア（0.0 〜 1.0）",
    )
    notes: str | None = Field(default=None, description="備考・抽出時の補足情報")
