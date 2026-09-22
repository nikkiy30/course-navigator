from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class PermissionStatus(str, Enum):
    """資料の利用許諾状態（著作権・外部AI利用制限の管理）"""

    UNCONFIRMED = "unconfirmed"  # 未確認（原本本文の保存や外部AI送信は禁止）
    PERMITTED = "permitted"  # 許諾済み
    RESTRICTED = "restricted"  # 用途制限あり（学内・研究利用のみ等）
    DENIED = "denied"  # 不許可


class SourceDocument(BaseModel):
    """取り込み元資料の正本・メタデータ管理モデル"""

    model_config = ConfigDict(extra="forbid")

    document_id: str = Field(..., description="資料の一意識別子（例: doc-greenhouse-2030）")
    title: str = Field(..., description="資料のタイトル・名称")
    source_url: str | None = Field(default=None, description="資料の取得元URL")
    document_type: str = Field(..., description="資料種別（syllabus, curriculum_map, catalog 等）")
    target_year: int | None = Field(default=None, description="資料が対象とする年度")
    version: str | None = Field(default=None, description="資料の版・改訂情報")
    acquired_at: datetime | None = Field(default=None, description="資料の取得日時")
    permission_status: PermissionStatus = Field(
        default=PermissionStatus.UNCONFIRMED,
        description="利用許諾状態",
    )
    allowed_uses: list[str] = Field(
        default_factory=list,
        description="許可された用途一覧（例: ['schema_test', 'graph_construction']）",
    )
    verified_by: str | None = Field(default=None, description="許諾確認者")
    verified_at: datetime | None = Field(default=None, description="許諾確認日時")


class SourceFragment(BaseModel):
    """抽出エンティティや関係の根拠（Evidence）となる資料内の断片位置モデル"""

    model_config = ConfigDict(extra="forbid")

    fragment_id: str = Field(..., description="根拠断片の一意識別子（例: frag-s01-title）")
    document_id: str = Field(..., description="紐付く SourceDocument の ID")
    page_number: int | None = Field(default=None, description="ページ番号（1-indexed）")
    section_label: str = Field(..., description="節・項目ラベル（例: '科目情報', '開講クラス', '履修条件'）")
    selector: str | None = Field(default=None, description="位置特定用セレクタ（座標, 表番号, XPath等）")
    excerpt: str | None = Field(
        default=None,
        description="根拠となったテキスト抜粋（許諾未確認時は最小限または空とする）",
    )
    content_hash: str | None = Field(
        default=None,
        description="許諾確認前に原文を直接保存しないための断片ハッシュ値（SHA-256等）",
    )
