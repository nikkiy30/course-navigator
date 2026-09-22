from datetime import datetime

import pytest
from pydantic import ValidationError

from ingestion.schemas import (
    Course,
    CourseOffering,
    CurriculumSlot,
    EvidenceBackedRelation,
    ExtractionMethod,
    GraphNode,
    GraphProjection,
    GraphRelationship,
    IngestionValidationCheck,
    LearningOutcome,
    MaterialExtractionBatch,
    PermissionStatus,
    RelationType,
    ReviewStatus,
    SourceDocument,
    SourceFragment,
    Topic,
)


def test_source_document_and_fragment_creation():
    doc = SourceDocument(
        document_id="doc-greenhouse-2030",
        title="2030年度 架空温室大学シラバス",
        source_url="https://example.ac.jp/syllabus/2030.pdf",
        document_type="syllabus",
        target_year=2030,
        permission_status=PermissionStatus.RESTRICTED,
        allowed_uses=["schema_test"],
    )
    assert doc.permission_status == PermissionStatus.RESTRICTED
    assert doc.allowed_uses == ["schema_test"]

    fragment = SourceFragment(
        fragment_id="frag-course-s01",
        document_id=doc.document_id,
        page_number=1,
        section_label="科目情報",
        excerpt="S01 観測ノート設計 2単位",
        content_hash="sha256-dummy-hash-12345",
    )
    assert fragment.document_id == "doc-greenhouse-2030"
    assert fragment.page_number == 1


def test_course_and_offering_separation():
    # Course: 科目そのもの
    course = Course(
        course_id="CRS-S01",
        course_number="S01",
        title="観測ノート設計",
        credits=2,
        evidence_fragment_id="frag-course-s01",
    )
    assert course.course_number == "S01"
    assert not course.is_placeholder

    # Offering: クラス開講情報（同名科目で複数開講）
    offering_a = CourseOffering(
        offering_id="OFF-2030-O01-A",
        course_id=course.course_id,
        offering_year=2030,
        term="前期",
        day_of_week="月曜",
        period=2,
        instructors=["山田 太郎"],
        evidence_fragment_id="frag-offering-o01-a",
    )
    offering_b = CourseOffering(
        offering_id="OFF-2030-O01-B",
        course_id=course.course_id,
        offering_year=2030,
        term="前期",
        day_of_week="木曜",
        period=3,
        instructors=["佐藤 次郎"],
        evidence_fragment_id="frag-offering-o01-b",
    )
    assert offering_a.course_id == offering_b.course_id == "CRS-S01"
    assert offering_a.day_of_week != offering_b.day_of_week


def test_curriculum_slot_separation():
    # 必修/選択区分は Offering ではなく CurriculumSlot に紐付く
    slot = CurriculumSlot(
        slot_id="SLOT-2030-AGRI-REQ-S01",
        admission_year=2030,
        faculty="農学部",
        department="生物資源学科",
        course_id="CRS-S01",
        curriculum_group="専門基礎科目",
        required_type="必修",
        target_year=1,
        target_term="前期",
        evidence_fragment_id="frag-slot-s01",
    )
    assert slot.required_type == "必修"
    assert slot.admission_year == 2030


def test_topic_and_learning_outcome_separation():
    topic = Topic(
        topic_id="topic-record-organization",
        name="記録の整理",
        aliases=["データ整理", "観測ログ管理"],
        cs2023_mapping="SDF-Algorithms",
    )
    assert "データ整理" in topic.aliases

    outcome = LearningOutcome(
        outcome_id="lo-s01-01",
        course_offering_id="OFF-2030-O01-A",
        description="観測データの欠損を検知し適切な補正手順を記録できる",
        bloom_level="Apply",
    )
    assert outcome.bloom_level == "Apply"


def test_evidence_backed_relation():
    relation = EvidenceBackedRelation(
        relation_id="rel-prereq-o02-s01",
        subject_type="CourseOffering",
        subject_id="OFF-2030-O02",
        relation_type=RelationType.FORMAL_PREREQUISITE,
        object_type="Course",
        object_id="CRS-S01",
        evidence_fragment_id="frag-prerequisite-o02-s01",
        method=ExtractionMethod.RULE_BASED,
        review_status=ReviewStatus.CANDIDATE,
        confidence=0.95,
        notes="シラバス履修条件欄より抽出",
    )
    assert relation.relation_type == RelationType.FORMAL_PREREQUISITE
    assert relation.confidence == 0.95


def test_material_extraction_batch_serialization():
    doc = SourceDocument(
        document_id="doc-test",
        title="テスト資料",
        document_type="syllabus",
    )
    course = Course(
        course_id="CRS-001",
        course_number="C001",
        title="テスト科目",
        credits=2,
    )
    batch = MaterialExtractionBatch(
        batch_id="batch-001",
        source_document=doc,
        courses=[course],
        graph_projection=GraphProjection(
            nodes=[
                GraphNode(
                    node_id="CRS-001",
                    labels=["Course"],
                    properties={"title": "テスト科目", "course_number": "C001"},
                )
            ],
            relationships=[
                GraphRelationship(
                    start_node_id="OFF-001",
                    end_node_id="CRS-001",
                    rel_type="INSTANCE_OF",
                )
            ],
            cypher_queries=[
                "MERGE (c:Course {course_id: 'CRS-001'}) SET c.title = 'テスト科目'"
            ],
        ),
        validation_checks=[
            IngestionValidationCheck(
                check_name="course_count_check",
                passed=True,
                message="1 course extracted successfully.",
            )
        ],
    )

    # JSON シリアライズ & デシリアライズ検証
    json_data = batch.model_dump_json()
    restored_batch = MaterialExtractionBatch.model_validate_json(json_data)
    assert restored_batch.batch_id == "batch-001"
    assert restored_batch.courses[0].title == "テスト科目"
    assert restored_batch.graph_projection is not None
    assert len(restored_batch.graph_projection.nodes) == 1


def test_extra_field_forbidden():
    # extra="forbid" により、定義外の未知のフィールドは弾かれる
    with pytest.raises(ValidationError):
        Course(
            course_id="CRS-002",
            course_number="C002",
            title="テスト科目2",
            unknown_property="forbidden",  # type: ignore[call-arg]
        )


def test_placeholder_course():
    # プレースホルダー科目（未登録前提講義）
    placeholder = Course(
        course_id="CRS-PLACEHOLDER-X99",
        course_number="X99",
        title="未登録講義X99",
        is_placeholder=True,
    )
    assert placeholder.is_placeholder
