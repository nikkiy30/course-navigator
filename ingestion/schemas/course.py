from pydantic import BaseModel, ConfigDict, Field


class Course(BaseModel):
    """年度や開講枠に依存しない科目そのものの定義"""

    model_config = ConfigDict(extra="forbid")

    course_id: str = Field(..., description="科目の一意識別子（例: CRS-GMS205, CRS-S01）")
    course_number: str = Field(..., description="科目コード・科目番号（例: GMS205, S01）")
    title: str = Field(..., description="科目名称（例: データベースとメディア, 観測ノート設計）")
    title_en: str | None = Field(default=None, description="英語科目名称")
    department: str | None = Field(default=None, description="主管学部・学科・コース")
    credits: int | float = Field(default=2, description="単位数")
    description: str | None = Field(default=None, description="科目の全体概要")
    is_placeholder: bool = Field(
        default=False,
        description="未登録の前提科目等として仮作成されたプレースホルダーかどうか",
    )
    evidence_fragment_id: str | None = Field(
        default=None,
        description="科目情報抽出の根拠となった SourceFragment の ID",
    )


class CourseOffering(BaseModel):
    """特定年度・学期に開講される具体的な授業クラスの定義"""

    model_config = ConfigDict(extra="forbid")

    offering_id: str = Field(..., description="開講クラスの一意識別子（例: OFF-2030-O01-A）")
    course_id: str = Field(..., description="紐付く Course の ID")
    offering_year: int = Field(..., description="開講年度（例: 2026, 2030）")
    timetable_code: str | None = Field(default=None, description="時間割コード・講義コード")
    term: str = Field(..., description="開講期（例: 前期, 後期, 通年, Spring, Fall）")
    quarter: int | None = Field(default=None, description="クォーター区分（1, 2, 3, 4）")
    day_of_week: str | None = Field(default=None, description="開講曜日（月, 火, 水, 木, 金, 土）")
    period: int | None = Field(default=None, description="開講時限（1〜7限）")
    instructors: list[str] = Field(default_factory=list, description="担当教員名一覧")
    target_students: str | None = Field(default=None, description="対象学生・受講要件（例: 2年生以上）")
    syllabus_text: str | None = Field(default=None, description="クラス固有のシラバス本文・授業計画")
    evaluation_method: str | None = Field(default=None, description="評価方法の記述")
    evidence_fragment_id: str | None = Field(
        default=None,
        description="開講情報抽出の根拠となった SourceFragment の ID",
    )


class CurriculumSlot(BaseModel):
    """入学年度・カリキュラム体系における科目の配当・要件枠"""

    model_config = ConfigDict(extra="forbid")

    slot_id: str = Field(..., description="カリキュラム枠の一意識別子（例: SLOT-2025-CS-REQ-S01）")
    admission_year: int = Field(..., description="適用対象の入学年度（例: 2025）")
    faculty: str = Field(..., description="学部名")
    department: str = Field(..., description="学科・コース名")
    course_id: str = Field(..., description="配置対象の Course ID")
    curriculum_group: str = Field(..., description="科目群・区分（例: 専門基礎科目, コア科目）")
    required_type: str = Field(..., description="履修区分（必修, 選択必修, 選択, 自由）")
    target_year: int = Field(..., description="配当年次（1, 2, 3, 4）")
    target_term: str | None = Field(default=None, description="配当期（例: 1年春学期）")
    evidence_fragment_id: str | None = Field(
        default=None,
        description="カリキュラム配置の根拠となった SourceFragment の ID",
    )
