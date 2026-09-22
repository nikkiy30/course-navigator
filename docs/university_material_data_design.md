# University Material Data Design

## 目的

この文書は、Course Navigator で大学のカリキュラムマップやシラバスを RDB / GraphDB で利用できるデータに変換するための設計指針をまとめる。

担当範囲は、資料から科目、開講クラス、カリキュラム上の位置付け、授業内容、到達目標、履修条件、科目間や知識との関係を、根拠付きでデータ化する部分である。自然言語の質問解釈、検索ルーティング、推薦順位付け、LLM による回答生成はこの文書の対象外とする。

## 資料利用の前提

対象 PDF は公開されているが、プロダクトでの利用、外部 AI への入力、再配布、抽出本文や画像の保存について包括的な許諾は未確認である。公開されていることを再利用許可とは解釈しない。

許諾範囲を確認するまでは、以下に限定する。

- 既存リポジトリの調査
- 共有済みの項目構成に基づく DB / 取り込み処理の設計
- 原文や図を複製しない、架空データでの検証案の作成

以下は保留する。

- PDF 原本の取得、保存、解析
- 抽出本文や画像のリポジトリ追加
- 抽出本文や画像の公開成果物への掲載
- PDF 内容の外部 AI / embedding API への送信
- 実資料由来のレコード例を成果物として固定すること

実データへ差し替える前に、資料ごとに `permission_status`、許可された用途、確認日、確認者、出典 URL、版、取得日時を記録できるようにする。

## 既存実装・アーキテクチャとの接続

本設計は、プロジェクトの基本設計（`docs/architecture.md`）および ADR に準拠する。

- 全体アーキテクチャ: `docs/architecture.md`（第2層カリキュラムマップ、第3層シラバスの具体化）
- データパイプライン: `ingestion/`（ADR-0008 に基づく独立データ収集・抽出基盤）
- Polyglot Persistence: PostgreSQL（出典・正本管理）と Neo4j（多層グラフ・Vector探索）の役割分担（ADR-0002）

既存の設計方針である `Course` と `CourseOffering` を分ける設計は維持する。この方針は、同名科目の複数クラス、年度差、担当者差、時間割差、対象学生差を扱うために不可欠である。

## 基本方針

- `Course` と `CourseOffering` を分ける。
- `admission_year` と `offering_year` を分ける。
- 必修 / 選択区分は Course 共通属性にせず、入学年度、学部、コース、科目群、配当時期に紐付ける。
- 同名科目でもクラスごとの内容が異なる可能性があるため、本文、到達目標、評価方法はまず `CourseOffering` に紐付ける。
- 資料に明記された事実、抽出時の解釈、人の確認済み、推定関係を区別する。
- 記載がない項目を「条件なし」「関係なし」と断定しない。
- 時間軸上で先に配置されているだけの情報を、正式な履修前提条件に変換しない。
- 「テーマを扱う」と「その技能の習得を到達目標にしている」を分ける。
- 異なる入学年度向け資料を、同じ学生に適用できる情報として無条件に結合しない。

## RDB の役割

RDB は確認済み情報、出典、取り込み状態、許諾状態の管理元とする。GraphDB に投入する関係も、可能な限り RDB 上の共通 ID と根拠レコードを起点に再生成できるようにする。

主な候補テーブル:

- `source_documents`
  - 資料 URL、資料種別、版、対象年度、取得日時、許諾状態、許可用途、確認者、確認日時を管理する。
- `source_fragments`
  - ページ、節、表、図、座標範囲など、根拠位置を管理する。許諾確認までは原文保存を避け、必要に応じてハッシュや構造的位置だけを保持する。
- `courses`
  - 年度や時間割に依存しない科目そのものを管理する。名称だけで同一判断せず、科目番号や適用範囲を併用する。
- `course_offerings`
  - 開講年度、時間割コード、学期、クォーター、曜日時限、担当者、対象学生など、実際の開講単位を管理する。
- `curriculum_slots`
  - 入学年度、学部、コース、科目群、配当年次、配当時期、必修 / 選択区分を管理する。
- `topics`
  - テーマ、知識、技能などの正規化名を管理する。
- `learning_outcomes`
  - 到達目標を管理する。テーマと区別する。
- `evidence_backed_relations`
  - 科目、開講クラス、カリキュラム位置付け、Topic、到達目標、前提などの関係を、根拠、抽出方法、確認状態、信頼度付きで管理する。

## GraphDB の役割

GraphDB は検索 / 推薦担当者が辿りたい関係を表現する投影先とする。Graph に手入力して RDB と食い違う状態は避ける。

主なノード候補:

- `Course`
- `CourseOffering`
- `Instructor`
- `Department`
- `CurriculumSlot`
- `CurriculumGroup`
- `Topic`
- `LearningOutcome`
- `SourceDocument`
- `SourceFragment`

主な関係候補:

- `(:CourseOffering)-[:INSTANCE_OF]->(:Course)`
- `(:CourseOffering)-[:TAUGHT_BY]->(:Instructor)`
- `(:Course)-[:PLACED_IN]->(:CurriculumSlot)`
- `(:CurriculumSlot)-[:PART_OF]->(:CurriculumGroup)`
- `(:CourseOffering)-[:COVERS]->(:Topic)`
- `(:CourseOffering)-[:HAS_OUTCOME]->(:LearningOutcome)`
- `(:CourseOffering)-[:HAS_SOURCE]->(:SourceDocument)`
- `(:SourceFragment)-[:EVIDENCES]->(:CourseOffering)`
- `(:SourceFragment)-[:EVIDENCES]->(:Topic)`
- `(:SourceFragment)-[:EVIDENCES]->(:LearningOutcome)`

正式な履修条件、学習上の前提、運営者による関連付けは別の関係として扱う。

- `FORMAL_PREREQUISITE`
- `ASSUMES_KNOWLEDGE`
- `RECOMMENDED_BEFORE`
- `ADMIN_RELATED_TO`

推定関係を追加する場合は、relation type だけで意味を背負わせず、`source_fragment_id`、`method`、`confidence`、`review_status` を持たせる。

## 元資料とデータ構造の対応

| 元資料の要素 | RDB | Graph |
| --- | --- | --- |
| 科目番号、科目名 | `courses` | `(:Course)` |
| 時間割コード、担当者、開講年度、曜日時限、対象学生 | `course_offerings` | `(:CourseOffering)-[:INSTANCE_OF]->(:Course)` |
| 入学年度、コース、科目群、配当年次、クォーター、必修 / 選択 | `curriculum_slots` | `(:Course)-[:PLACED_IN]->(:CurriculumSlot)` |
| シラバス本文、到達目標、授業計画、評価方法 | `source_fragments`, `learning_outcomes` | `(:SourceFragment)-[:EVIDENCES]->(...)` |
| 授業で扱うテーマ | `topics`, `evidence_backed_relations` | `(:CourseOffering)-[:COVERS]->(:Topic)` |
| 技能習得を示す到達目標 | `learning_outcomes` | `(:CourseOffering)-[:HAS_OUTCOME]->(:LearningOutcome)` |
| 正式履修条件 | `evidence_backed_relations` | `FORMAL_PREREQUISITE` |
| 学習上の前提 | `evidence_backed_relations` | `ASSUMES_KNOWLEDGE` |

## 取り込み処理

最終的な処理は以下の段階に分ける。

1. 資料登録
   - URL、資料種別、対象年度、取得日時、許諾状態を登録する。
2. 取得可否確認
   - 許諾状況に応じて、取得、解析、保存、外部 AI 利用、再配布の可否を判断する。
3. 抽出
   - PDF 解析や OCR を使う場合も、抽出結果は候補として扱う。
4. 正規化
   - 科目番号、時間割コード、年度、学期、クォーター、担当者、対象学生、科目群、Topic 名を正規化する。
5. 照合
   - 名称だけではなく、科目番号、時間割コード、対象年度、入学年度、コースを使って照合する。
6. 人の確認
   - 図表の凡例、色、囲み、座標、正式条件かどうか、同名科目の差異を確認する。
7. 登録
   - RDB に確認状態付きで登録し、GraphDB へ idempotent に反映する。
8. 検証
   - 共通 ID と Cypher で取得経路を確認する。

## 検索担当者へ渡すもの

検索 / 推薦側には、自然言語解釈ではなく以下の構造を渡せる状態を目指す。

- `course_id`
- `course_number`
- `offering_id`
- `timetable_code`
- `admission_year`
- `offering_year`
- `curriculum_slot_id`
- `topic_id`
- `learning_outcome_id`
- `source_document_id`
- `source_fragment_id`
- relation の `method`, `confidence`, `review_status`

取得例:

```cypher
MATCH (o:CourseOffering)-[:COVERS]->(t:Topic {topic_id: $topic_id})
RETURN o.offering_id, o.timetable_code, o.title
ORDER BY o.offering_year, o.timetable_code;
```

```cypher
MATCH (o:CourseOffering {offering_id: $offering_id})-[:HAS_OUTCOME]->(lo:LearningOutcome)
OPTIONAL MATCH (f:SourceFragment)-[:EVIDENCES]->(lo)
RETURN o.offering_id, collect({outcome: lo.name, evidence: f.source_fragment_id}) AS outcomes;
```

```cypher
MATCH (slot:CurriculumSlot {admission_year: $admission_year, course_track: $course_track})
MATCH (c:Course)-[:PLACED_IN]->(slot)
OPTIONAL MATCH (c)<-[:INSTANCE_OF]-(o:CourseOffering {offering_year: $offering_year})
RETURN slot, c.course_id, c.name, collect(o.offering_id) AS offerings;
```

## 最小実装案

最初は実資料を使わず、架空データで以下を検証する。

- カリキュラムマップ相当の科目群 1 件
- 科目 2 - 3 件
- 開講クラス 2 件
- Topic 3 - 5 件
- LearningOutcome 2 - 3 件
- SourceDocument / SourceFragment のダミー根拠
- RDB から GraphDB へ重複なく再投入できる seed 処理
- Topic から開講クラス、開講クラスから根拠、カリキュラム位置付けから科目を辿る Cypher

両資料で科目や適用範囲が対応しない場合は、無理に結び付けず、それぞれ独立した取り込み例として扱う。

## 人の確認が必要な箇所

- PDF の利用、外部 AI 入力、再配布、抽出本文保存の許諾範囲
- カリキュラムマップの色、凡例、囲み、座標の解釈
- 科目番号と時間割コードによる同一性判断
- 同名科目の複数クラスで内容が同じか異なるか
- 「扱うテーマ」と「到達目標」の区別
- 正式履修条件、学習上の前提、配置順、運営者による関連付けの区別
- 異なる入学年度向け資料を同じ学生に適用してよいか

## 未確認事項

この文書では対象 PDF を取得・解析していない。資料の正確なページ数、本文、図表、凡例、座標、記述内容は未確認であり、共有済み情報として扱う。

実データ化へ進む前に、資料利用条件と出典記録方式を確認し、許諾された範囲だけで抽出・保存・Graph 反映を行う。
