# 第7回 解答

## 演習

- 実施日：2026-12-06。配布AWSアカウントとStudentロールの一致を確認。リージョンはus-east-1。個人情報と画面URLは掲載しない。
- ローカル環境：Terraform 1.17.2（公式SHA256照合済み）、固定providerによる`init`・`fmt -check`・`validate`成功、React/Viteの`npm run build`成功。
- state用S3：公開禁止4項目、AES256暗号化、バージョニング、HTTPS必須を設定し、読み取りでも検証した。
- STEP 3 のplan：`Plan: 36 to add, 0 to change, 0 to destroy.`。保存した計画の全managed resourceがcreateだけであること、本人メール1件とアカウント制限を確認。
- STEP 3 のLambdaブロック（IDとメールは伏せた）：

```text
# aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 のapply：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- `cloudfront_distribution_id`：`E1C0AHEBNZ1DRB`。
- STEP 5 の未認証API：`curl`によるPOSTでHTTP 401、本文`{"message":"Unauthorized"}`を確認。
- 本人が招待メールから初回パスワードを設定してログインできたと報告。Cognitoの`Enabled=true`・`UserStatus=CONFIRMED`も読み取り確認。
- 認証後画面のセッションをエージェントが取得できなかったため、回答比較はAWS CLI/SDKからLambdaを直接呼んだ。これはログイン済みブラウザ→API Gateway→Lambdaの通し試験ではない。この境界の通し確認は未完了。
- Lambda経由のBedrock回答：15:36:41 JST開始。Nova Lite、入力14・出力383トークン、`end_turn`、HTTP 200、Duration 3784.57ms、Init Duration 317.65ms。
- 実測ログ（初回512トークン版。質問・回答はテスト用の一般的内容のみ）：

```text
Using model: us.amazon.nova-lite-v1:0
Bedrock response: {"output": {"message": {"content": [{"text": "Terraformの`plan`と`apply`は、インフラストラクチャを管理する際によく使用されるコマンドです。以下にその違いを3点で説明します：\n\n### 1. **目的**\n- **plan**: Terraformがインフラストラクチャをどのように変更するかをシミュレートし、変更内容を表示するだけのものです。\n- **apply**: 実際の変更をインフラストラクチャに適用します。\n\n### 2. **実行結果**\n- **plan**: 実行すると、変更内容を表示します。表示される内容には、追加・変更・削除されるリソースが含まれます。ただし、実際の変更は行われません。\n- **apply**: 実行すると、表示された変更内容を実行し、インフラストラクチャを更新します。\n\n### 3. **ユーザーインタラクション**\n- **plan**: ユーザーが変更内容を確認し、問題がないことを確認してから、`apply`コマンドを実行するかどうかを決定します。\n- **apply**: 自動的に変更を適用しますが、ユーザーは`apply`コマンドを実行する前に`plan`コマンドで変更内容を確認することが推奨されます。\n\n以下は、それぞれのコマンドを実際に実行する例です：\n\n#### plan コマンド例\n```sh\nterraform plan\n```\nこのコマンドは変更内容を表示しますが、変更は適用されません。\n\n#### apply コマンド例\n```sh\nterraform apply\n```\nこのコマンドは、表示された変更内容を実行してインフラストラクチャを更新します。実行前にユーザーの確認を求めることもできます。\n\n上記の違いを理解することで、Terraformの変更を安全かつ効果的に管理することができます。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 383, "totalTokens": 397, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
REPORT RequestId: 9659a50b-2bb4-4ae1-81b0-c752d98d9c9d	Duration: 3784.57 ms	Billed Duration: 4103 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 317.65 ms
```

### 気づき・疑問

Terraformでは、保存したplanを確認してから適用することで、実行する変更を事前に把握できた。また、未認証APIの401確認とLambda単体の動作確認では検証する範囲が異なる。個別の確認だけで全体が動くと判断せず、認証済み画面から回答までの通し確認も必要だと気づいた。

## 宿題

- 取り組んだレベル：実装。変更・再デプロイ・同一質問での前後比較を実施。切り戻しまで実施。認証済みブラウザでの回答の通し確認は上記のとおり未完了。
- 構成：CloudFrontが画面を配信し、S3に画面を保存。Cognitoで利用者を認証し、API Gatewayの`POST /chat`がトークンを検証してLambdaを呼ぶ。LambdaがBedrockのNova Liteを呼び、CloudWatch Logsへモデル・usage・実行時間を記録。Terraform stateは別のS3へ保存。
- 公開範囲：CloudFrontの画面はURLを知る人が開けるが、S3直接アクセスはOACとバケットポリシーで制限。Cognitoの自己サインアップは無効。本人メール1件のみ利用者を作成。POSTは未認証401、OPTIONSはプリフライト用に認証不要。CORS自体は認証を代替しない。
- AI利用：Codexで教材調査、コード差分、モックテスト、Terraform計画の解析、承認後のapply・Lambda呼出し、ログ整理、計算、記録下書きを実施。初回パスワード変更とブラウザのログインは本人が実施。外部変更・モデルへの質問送信は本人の個別承認後に実行。

### 気づき・疑問

生成上限を下げると出力トークン数は減ったが、HTTP 200でも回答が途中で切れることが分かった。成功判定には終了理由と回答内容の確認も必要である。適切な上限を決めるには、長さの異なる複数の質問で回答完了率を比較したい。また、速度の比較にはコールドスタートと通常実行を分け、試行回数を増やす必要がある。

### 月額試算

- 利用量の仮定：100人×10回/日×20日=20,000回/月。単発・履歴なしの同じ質問が続くと仮定。実測1回を使う例示であり、本番の平均ではない。
- [AWS公式us-east-1料金データ](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json)を2026-12-06取得（公開日時：2026-12-04T18:40:17Z）。Nova Lite On-demand、入力$0.00006/1,000 tokens、出力$0.00024/1,000 tokens。キャッシュ・バッチ・無料枠の割引は使わない。
- 初回512版：20,000×(14×0.00006/1,000＋383×0.00024/1,000)=**$1.8552/月**。
- 変更256版：20,000×(14×0.00006/1,000＋256×0.00024/1,000)=**$1.2456/月**。ただし回答未完了なので同等の品質では比較できない。
- 以上はBedrock推論のみ。Lambda・API Gateway・CloudFront・S3・CloudWatch Logs・Cognito等は別料金で、アプリ全体の月額ではない。共有Bedrockへのフォールバックを利用する場合、課金先が異なる可能性もある。無料枠・クレジット・税は含めていない。会話履歴が増えると入力トークン数も増える。

### 実装の記録

- 変更：`simplechat/lambda/index.py`の`inferenceConfig.maxTokens`だけ512→256。出力の最大量を抑える目的。モデル・temperature=0.7・topP=0.9・IAM権限・認証は変更しない。
- モックテスト：256版で`test_generation_limit.py`の2テストが成功。送信上限と会話履歴・返却応答を確認。不正JSON・空文字・4001文字の入力は400となりモデルを呼ばない。
- 更新plan：`Plan: 0 to add, 1 to change, 0 to destroy.`。Lambdaの`source_code_hash`更新だけ。保存済みplanのSHA256を承認対象と照合して適用。
- 更新apply：`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`。
- 変更前・変更後・切り戻し後で同じ質問「Terraformのplanとapplyの違いを3点で説明してください。」、履歴なし、各1回（合計3回）。SDK再試行は無効。結果の本文とメタデータは[results/comparison.json](results/comparison.json)に保存。

|項目|変更前512|変更後256|
|---|---|---|
|実行開始（JST）|15:36:41|15:37:42|
|HTTP status|200|200|
|入力tokens|14|14|
|出力tokens|383|256|
|stopReason|end_turn|max_tokens|
|Duration|3784.57ms|3390.39ms|
|Init Duration|317.65ms|358.74ms|
|内容|3点と例を回答して完了|2点目の説明途中で切断|

- 評価：出力は約33.2%減ったが、回答品質を損なった。HTTP 200だけで正常と判断せず、`stopReason=max_tokens`と回答末尾も確認した。各1回かつ両方コールドスタートで、temperatureも0ではないため、応答時間や品質の一般的な改善効果は断定しない。
- 戻し方：maxTokensを512へ戻し、Lambdaコード1件だけの更新planを保存して承認後にapplyする。`Plan: 0 to add, 1 to change, 0 to destroy.`の切り戻しplanを保存し、本人承認後に適用。`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`。コードハッシュが変更前と同じ値に戻ったことを確認。16:05:10 JSTに同じ質問を1回送信し、HTTP 200・入力14/出力365 tokens・`end_turn`、Duration 4099.79ms、Init Duration 325.14ms。3点の説明が最後まで出力され、512で正常完了することを確認した。
- 256版のテストとコードは`f5f1fe4`に保存済み。現ローカルのテスト期待値は切り戻し先の512へ戻し、同じ2テストに成功。

### 発展1・発展2

未実施。実装比較の結果と観測範囲を優先して記録した。

### 切り戻し後の検証

- 元の512トークン版に復帰し、回答完了を実測。HTTP成功だけでなく終了理由と内容も確認した。
- 切り戻し後の`terraform plan -detailed-exitcode`は`No changes. Your infrastructure matches the configuration.`、終了コード0。AWS実物とコードに差分がないことを確認。

## 片付け

- 状況：未実施。AWSリソースは稼働中。切り戻し・通し確認・提出前レビュー後、本人の承認を得て片付ける予定。具体的な削除日時は未確定。Codespaces停止ではAWSリソースは消えない。
- `terraform destroy`：未実行。state用バケット削除も未実行。削除は別途承認を得て行う。
