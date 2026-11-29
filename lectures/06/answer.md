# 第6回 解答

確認日：2026年11月30日。wamikan/lecture-ai-engineering-2026 の lec06 ブランチで実施。
実行環境：GitHub Codespaces、Python 3.12.16、uv.lock の固定依存関係。
モデル：gemini-3.5-flash-lite。以下は実モデルと実際のMCPサーバーから取得したトレース。

## 演習

### STEP 1：ツールの一覧

- 直接登録のエージェント：save_learning_log, search_glossary, get_lecture_summary, search_materials, make_quiz
- MCP経由（宿題の追加後）：glossary_search_glossary, glossary_get_lecture_summary, glossary_make_quiz, fetch_fetch, aws_aws___read_documentation, aws_aws___search_documentation, aws_aws___list_regions, aws_aws___get_regional_availability, aws_aws___retrieve_skill
- 用語集サーバーは search_glossary に加え、宿題で get_lecture_summary と make_quiz を公開した。
- 直接登録でもMCP経由でも、モデルにはツール名・説明文・引数のスキーマが渡る。MCP経由ではサーバー名の接頭辞が付く。
- glossary と fetch はコマンドで起動し、aws は外部のURLへ接続した。

### STEP 2：実行トレース

~~~~text
[tool call]   glossary_search_glossary({'query': '3レベル'})
[tool return] glossary_search_glossary -> [{"term": "宿題の3レベル", "lecture": 1, "definition": "AIE2026の宿題の構成。「基礎（講義内容の確認）」「実装（自分でコードを書く）」「発展（調査や試行）」の3段階があり、どれか1つに取り組…
[usage] 入力 5,765 tokens / 出力 168 tokens / モデル応答 2 回
~~~~

### STEP 3：実行トレース

~~~~text
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
[tool return] fetch_fetch -> Contents of https://modelcontextprotocol.io/:
> ## Documentation Index
> Fetch the complete documentation index at: http…
[usage] 入力 6,652 tokens / 出力 115 tokens / モデル応答 2 回
~~~~

### STEP 4：実行トレース

~~~~text
[tool call]   aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング', 'topics': ['general']})
[tool return] aws_aws___search_documentation -> {'content': {'result': [{'rank_order': 1, 'title': 'Why do I get a 200 response with "InternalError" or "SlowDown" for c…
[tool call]   aws_aws___search_documentation({'search_phrase': 'What is S3 Versioning', 'topics': ['general']})
[tool return] aws_aws___search_documentation -> {'content': {'result': [{'rank_order': 1, 'title': 'Amazon S3 FAQs', 'context': '#### What is Versioning?\n\nVersioning …
[usage] 入力 11,696 tokens / 出力 138 tokens / モデル応答 3 回
~~~~

### 気づき・疑問

MCPではサーバーが関数を実行して結果を返す。クライアントが公開ツールの名前・説明・引数を取得するため、エージェントのコードを変えずにツールを追加できた。STEP2・3では2回、STEP4では3回のモデル応答があり、ツール結果を読んで回答する過程を確認した。

fetchは公式MCPリポジトリのサーバーを2026.11.11に固定し、--no-readability-jsを指定した。非公開IPへのアクセス制限とrobots.txtの尊重は既定のままにした。AWS Knowledgeには質問やツール引数が送られるため、公開情報だけを渡した。
参照：
- https://github.com/modelcontextprotocol/servers/tree/main/src/fetch
- https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server

## 宿題

- 取り組んだレベル：実装（基礎の get_lecture_summary 公開も実施）
- やったこと：第3回の make_quiz を app/mcp_server.py で公開した。用語のない回では例外を送出せず、指定可能な回をデータから取得して案内文を return するよう改善した。エージェント本体の app/mcp_agent.py は変更していない。
- 正常系：第2回のクイズを要求し、問題と答えが返ることを確認した。
- 範囲外：第99回の要求で指定可能な回が案内され、モデルも別の回を選ぶよう回答した。第5回の用語がないため、単純な1〜6の範囲チェックではなく、用語集に存在する回を案内した。
- 気づき：return の案内文は [tool return] としてモデルに届き、利用者向けの説明に使われた。範囲外入力を通常の結果として扱うと、サーバーを落とさず次の操作を案内できる。

### 正常系の実モデルトレース

~~~~text
[tool call]   glossary_make_quiz({'lecture': 2})
[tool return] glossary_make_quiz -> {"question": "「ランク（LoRAのr）」の意味は？", "answer": "LoRAで使う低ランク行列の大きさを決めるハイパーパラメータ。大きいほど表現力が上がるが、学習するパラメータとメモリも増える。"}…
[usage] 入力 5,696 tokens / 出力 145 tokens / モデル応答 2 回
~~~~

### 範囲外の実モデルトレース

~~~~text
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回の用語は見つかりませんでした。指定できる回は第1回、第2回、第3回、第4回、第6回です。この中から別の回を指定してください。…
[usage] 入力 5,689 tokens / 出力 77 tokens / モデル応答 2 回
~~~~

### 自動テスト

正常な第2回の問題と答えが用語集に対応することを検証した。第0回・第-1回・第99回では、実際のMCP通信とFunctionModelを使い、案内文がモデルの次の呼び出しにツール結果として渡ることを検証した。FunctionModelのテストと、上記の実モデルによるトレースを区別して確認した。

~~~~text
.........................                                                [100%]
25 passed in 7.43s
~~~~
