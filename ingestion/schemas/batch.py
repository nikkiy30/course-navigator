from pydantic import BaseModel, ConfigDict, Field

from ingestion.schemas.course import Course, CourseOffering, CurriculumSlot
from ingestion.schemas.graph import GraphProjection
from ingestion.schemas.relation import EvidenceBackedRelation
from ingestion.schemas.semantic import LearningOutcome, Topic
from ingestion.schemas.source import SourceDocument, SourceFragment


class IngestionValidationCheck(BaseModel):
    """取り込みデータの検証結果"""

    model_config = ConfigDict(extra="forbid")

    check_name: str = Field(..., description="検証項目名")
    passed: bool = Field(..., description="検証合否")
    message: str = Field(..., description="詳細メッセージまたはエラー内容")


class MaterialExtractionBatch(BaseModel):
    """教材データ取り込み（シラバス・カリキュラムマップ等）の抽出結果集約コンテナ"""

    model_config = ConfigDict(extra="forbid")

    batch_id: str = Field(..., description="バッチ実行識別子")
    source_document: SourceDocument = Field(..., description="元資料情報")
    source_fragments: list[SourceFragment] = Field(
        default_factory=list,
        description="抽出根拠断片一覧",
    )
    courses: list[Course] = Field(
        default_factory=list,
        description="抽出された科目一覧",
    )
    course_offerings: list[CourseOffering] = Field(
        default_factory=list,
        description="抽出された開講クラス一覧",
    )
    curriculum_slots: list[CurriculumSlot] = Field(
        default_factory=list,
        description="カリキュラム配置一覧",
    )
    topics: list[Topic] = Field(
        default_factory=list,
        description="抽出されたトピック・概念一覧",
    )
    learning_outcomes: list[LearningOutcome] = Field(
        default_factory=list,
        description="抽出された到達目標一覧",
    )
    relations: list[EvidenceBackedRelation] = Field(
        default_factory=list,
        description="根拠付きリレーション一覧",
    )
    graph_projection: GraphProjection | None = Field(
        default=None,
        description="GraphDB 投影データ",
    )
    validation_checks: list[IngestionValidationCheck] = Field(
        default_factory=list,
        description="バリデーション結果",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="抽出時の警告・留意点一覧",
    )
