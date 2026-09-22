# Entity and Node Extraction Requirements Draft

## 目的

この文書は、Course Navigatorで今後議論する「シラバス等から何を抽出し、どのようにNeo4jのノード/リレーションへ変換するか」を整理するためのたたき台です。

現時点では確定仕様ではなく、次回以降の要件定義で検討するための方針メモとして扱います。

## 全体方針

このリポジトリが目指している構造は、大学シラバス、教科書目次、履修系統図、教員情報などからエンティティを抽出し、それをNeo4j上のノードとリレーションとして保存し、GraphRAGによる根拠つき履修推薦に使うものです。

現在のプロトタイプは、実データ抽出やNeo4j検索の完成版ではありません。固定のサンプル科目データを使って、推薦入力、APIレスポンス、推薦理由、前提不足表示などの体験を先に検証している段階です。

## 用語整理

### エンティティ

エンティティは、元データから抽出される「意味のある対象」です。

例:

- 科目
- 開講
- 教員
- 概念
- 前提知識
- 教科書
- シラバス断片
- 学部
- 学科
- 科目区分
- 曜日時限
- 評価方法

エンティティは、必ずしもすべてがNeo4jの独立ノードになるとは限りません。属性として保持するもの、PostgreSQLで管理するもの、Neo4jノードにするものを分けて設計します。

### ノード

ノードは、抽出したエンティティをNeo4j上に保存するときのグラフ上の実体です。

例:

```cypher
(:Course {code: "GMS205", title: "データベースとメディア"})
(:CourseOffering {year: 2026, term: "秋", schedule: "火2"})
(:Instructor {name: "田中 美咲"})
(:Concept {name: "データベース"})
(:TextChunk {id: "...", section: "授業概要"})
```

### リレーション

リレーションは、ノード間の意味的な関係です。

例:

```cypher
(:CourseOffering)-[:INSTANCE_OF]->(:Course)
(:CourseOffering)-[:TAUGHT_BY]->(:Instructor)
(:Course)-[:COVERS]->(:Concept)
(:Course)-[:REQUIRES]->(:Concept)
(:Course)-[:USES_TEXTBOOK]->(:Textbook)
(:TextChunk)-[:DESCRIBES]->(:Course)
(:Course)-[:RECOMMENDED_AFTER]->(:Course)
```

## 想定するデータ処理の流れ

1. 元データを収集する

   対象はシラバス本文、授業概要、到達目標、授業計画、評価方法、教科書、参考書、履修系統図、教員プロフィール、学部/学科/科目区分、曜日時限、学期、単位数など。

2. エンティティを抽出する

   科目名、開講情報、担当教員、前提科目、前提知識、扱う概念、教材、評価方法などを抽出する。

3. 正規化する

   表記揺れや同義語を統合する。例: `AI` と `人工知能`、`DB` と `データベース`。

4. Neo4jにノード/リレーションとして保存する

   科目、教員、概念、教材、シラバス断片などをノード化し、前提関係、担当関係、概念関係、教材関係をリレーションとして張る。

5. TextChunkを作る

   シラバス本文や教科書目次は、根拠表示できる粒度で `TextChunk` に分割する。各 `TextChunk` にはembeddingを持たせ、Neo4jのvector indexで検索できるようにする。

6. GraphRAG検索を行う

   ユーザー入力をembedding化し、近い `TextChunk`、`Course`、`Concept` を検索する。ヒットしたノードからCypherで周辺関係を展開する。

7. 推薦APIで返す

   候補科目、スコア、推薦理由、関連概念、前提不足、根拠TextChunk、根拠ノード、グラフ展開結果を構造化して返す。

## CourseとCourseOfferingの分離

現時点の仮説では、`Course` と `CourseOffering` は分けます。

### Course

年度や曜日時限に依存しない科目そのものを表します。

例:

- データベースとメディア
- データサイエンス入門
- メディア法基礎

主に扱う情報:

- 科目コード
- 科目名
- 概要
- 到達目標
- 扱う概念
- 前提知識
- 関連科目
- 教科書/参考書

### CourseOffering

特定年度/学期に実際に開講される授業を表します。

例:

- 2026年度 秋 火2 データベースとメディア

主に扱う情報:

- 年度
- 学期
- 曜日
- 時限
- 担当教員
- 教室
- 開講状態
- 単位数

推薦や知識関係は主に `Course` を使い、履修可能性や時間割制約は `CourseOffering` を使う方針です。

## PostgreSQLとNeo4jの役割

### Neo4j

授業と知識の関係、GraphRAG検索、vector indexを扱います。

候補ノード:

- `Course`
- `CourseOffering`
- `Instructor`
- `Department`
- `Concept`
- `Textbook`
- `TextChunk`
- `CurriculumCategory`

候補リレーション:

- `(:CourseOffering)-[:INSTANCE_OF]->(:Course)`
- `(:CourseOffering)-[:TAUGHT_BY]->(:Instructor)`
- `(:Course)-[:COVERS]->(:Concept)`
- `(:Course)-[:REQUIRES]->(:Concept)`
- `(:Course)-[:RECOMMENDED_AFTER]->(:Course)`
- `(:Course)-[:USES_TEXTBOOK]->(:Textbook)`
- `(:TextChunk)-[:DESCRIBES]->(:Course)`
- `(:Course)-[:BELONGS_TO]->(:Department)`

### PostgreSQL

ユーザーや操作履歴など、表形式で整合性を守りたいアプリケーションデータを扱います。

候補テーブル:

- `app_users`
- `student_profiles`
- `completed_courses`
- `saved_course_candidates`
- `recommendation_sessions`
- `recommendation_feedback`

## プレースホルダー方針

前の検証では、新しいシラバス登録時に未登録の前提講義コードが出た場合、PostgreSQLとNeo4jの両方にプレースホルダーのレコード/ノードを作成する方針が試されています。

この考え方は今後の要件にも組み込みます。

例:

```text
GMS330 推薦システム実習 requires GMS205
```

この関係が抽出された時点で `GMS205` の詳細データが未取得でも、`GMS205` の仮 `Course` ノードを作成し、`RECOMMENDED_AFTER` や `REQUIRES` に相当する関係を壊さず保存します。

検討が必要な点:

- どのエンティティにプレースホルダーを許可するか
- プレースホルダーであることを示すフラグをどう持つか
- 後から正式データが取得されたときにどう統合するか
- PostgreSQLとNeo4jの対応キーをどう管理するか

## 推薦APIで返したい構造

最初からLLMの自然文回答を完成させるより、まずは根拠つき候補を構造化して返すAPIを優先します。

候補レスポンス項目:

- 推薦科目
- 開講情報
- スコア
- 推薦理由
- 関連概念
- 前提不足
- 参照したシラバス断片
- 参照した根拠ノード
- グラフ展開結果
- GraphRAGで使った検索経路

## 次に議論すること

次回以降、以下を要件として具体化します。

1. 抽出するエンティティ一覧
2. 各エンティティの必須/任意フィールド
3. Neo4jノードにするもの
4. PostgreSQLに保存するもの
5. Neo4jとPostgreSQLの対応キー
6. プレースホルダーを許可するエンティティ
7. TextChunkの分割単位
8. embeddingを持たせる対象
9. 推薦理由に使う根拠ノード/根拠テキストの返し方
10. 実データ投入時の最小スコープ
