# GitHubリポジトリの初回設定

この文書は、テンプレートから作成したプロジェクトを利用可能にするために、**プロジェクト管理者**が一度行う設定をまとめたものです。開発者個人の端末準備は[開発者セットアップ](developer-setup.md)、日々の実装・PR・AI Issueの利用は[開発ガイド](development-guide.md)を参照してください。

リポジトリ内の設定ファイルをコミットしただけでは、GitHubの管理画面で行う保護・権限・認証の設定は有効になりません。ここでは両者を明確に区別します。

## 1. プロジェクトとアクセスの準備

### GitHub Organizationとリポジトリ

1. チーム開発では、Organization配下にリポジトリを作成します。個人開発では個人アカウント配下でも利用できます。
2. 公開範囲（public / private / internal）は、ソースコード、Issue、Actionsログ、利用するSecretsの取り扱い方針に合わせて決めます。公開リポジトリでもSecretsの値は公開されませんが、workflowやログに秘密情報を出力しない運用が必要です。
3. テンプレートから作成した場合も、不要な履歴や設定を引き継いでいないかを確認します。
4. テンプレートの標準ブランチは`stg`です。`stg`を既定ブランチ、`prod`をリリース専用ブランチとして使用し、以下のブランチ構成と保護を有効化します。

### メンバー・Team・権限

- **個人開発**: リポジトリ所有者だけで運用できます。管理権限を他者へ安易に付与しません。
- **チーム開発**: Organizationで少なくとも開発者、Product Owner（PO）、リリース責任者を分けます。Teamを使う場合は、CODEOWNERSで参照できるvisible Teamにします。
- リポジトリ管理、Rulesetのbypassは必要最小限の担当者だけに付与します。通常の開発者には、PR作成・レビューに必要な権限を付与します。
- このテンプレートはprivate repositoryで、forkを許可しない運用を想定します。外部協力者にも必要な期間だけリポジトリ権限を付与し、PRは同一リポジトリのブランチから作成します。

## 2. ブランチとPR保護

### チーム開発のブランチ構成

チーム開発では次の構成を使用します。

```text
prod                    本番相当の安定ブランチ
└─ stg                  開発内容を統合・検証するブランチ
   └─ feature/<内容>    個別開発ブランチ
```

- 実装は`stg`から作成した`feature/<内容>`または`fix/<内容>`で行います。
- 日常の変更は`feature/*`または`fix/*`から`stg`へのPRで取り込みます。
- リリース可能なまとまりで`stg`から`prod`へのPRを作成します。
- `prod`と`stg`はGitHub上またはローカルGitで作成してリモートへpushします。`stg`を既定ブランチにします。

### リポジトリ内の設定ファイル

次のファイルは、チーム開発でGitHubへインポート・有効化するための**disabled状態のテンプレート**です。ファイルだけではGitHubの保護は有効になりません。

```text
.github/rulesets/stg.json
.github/rulesets/prod.json
.github/rulesets/prod-merge-actors.json
.github/CODEOWNERS.example
```

- `stg.json`: PR必須、作成者以外の開発者1人以上の承認、CI、会話解決、force push・削除の禁止。
- `prod.json`: PR必須、POのCODEOWNERS承認、CI、会話解決、force push・削除の禁止。
- `prod-merge-actors.json`: `prod`の更新者をリリース責任者に限定するための**Restrict updates**のみ。
- `CODEOWNERS.example`: POにレビューを要求するための雛形。実ファイル`.github/CODEOWNERS`はまだ存在しません。

`stg.json`と`prod.json`に**Restrict updates**を入れないことが重要です。品質ゲートと更新者制限を分離することで、リリース責任者に更新者制限だけを通過させても、PO承認やCIを回避させません。

### GitHub管理画面で有効化する設定

チーム開発へ移行するときは、以下を順に実施します。

1. `prod`と`stg`を作成する。この時点ではRulesetを有効化しない。
2. `.github/CODEOWNERS.example`を`.github/CODEOWNERS`へコピーし、`@YOUR_ORG/product-owners`をPOのvisible TeamまたはGitHubユーザーに置換する。
3. **CODEOWNERSを含むコミットを先に`prod`へ配置する。** `prod` RulesetでCODEOWNERS承認を要求する前に、対象ブランチ上にこのファイルが必要です。
4. `stg` / `prod`宛てのテストPRを作成し、必須チェックが表示・成功することを確認する。
5. GitHubの **Settings → Rules → Rulesets** で3つのJSONをインポートし、直後は`disabled`のままであることを確認する。
6. `prod-merge-actors.json`のbypass listにリリース責任者のユーザーまたはTeamを追加し、bypass modeを **For pull requests only** にする。直接pushを許す **Always allow** は選ばない。
7. `stg` Rulesetを有効化し、PR・他者承認・CI・会話解決を満たさない変更がマージできないことを確認する。
8. `prod.json`と`prod-merge-actors.json`を有効化し、PO以外の承認だけではマージできず、必要な品質ゲートを満たしたPRをリリース責任者がマージできることを確認する。

#### 必須ステータスチェック

Rulesetの必須チェックには、次のcheck contextを指定します。

| check context | 定義元 |
| --- | --- |
| `Lint / lint` | `.github/workflows/lint.yml` |
| `Dependency check / dependency-check` | `.github/workflows/dependency-check.yml` |
| `Test / test` | `.github/workflows/test.yml` |
| `Security check / security-check` | `.github/workflows/security-check.yml` |
| `Pull request policy / validate` | `.github/workflows/pull-request-policy.yml` |

品質ゲートはPRの作成・再オープン・更新時に個別workflowとして実行されます。Rulesetでは5件すべてを必須にします。詳しくは[CI品質ゲート](ci-quality-gates.md)を参照してください。PRポリシーは、`prod`宛てを同一リポジトリの`stg`からだけ、`stg`宛てを`feature/*`または`fix/*`からだけ許可します。

## 3. GitHub Actions、AI Issueワークフロー、Secrets

### GitHub Actionsの実行権限

GitHubの **Settings → Actions → General** で、リポジトリ方針に沿ってActionsを許可します。`ai-coding.yml`がドラフトPRを作成するには、**Workflow permissions**でGitHub Actionsによるプルリクエスト作成を許可します。

workflowは必要な権限をYAMLで明示していますが、リポジトリ設定でより強い制限を掛ける場合は、CIとAI Issueワークフローが必要とする権限と両立することをテストしてください。

### AI workflowの有効化

`ai-question.yml`と`ai-coding.yml`は、既定ブランチに存在すると利用できます。`ai-coding.yml`は対応するラベルをIssueへ付与したときに起動します。`ai-question.yml`は`ai-question`ラベルに加え、OWNER、MEMBER、COLLABORATORがIssueコメントで`@cline`を付けたときにも起動します。`ai-pr-coding.yml`は、同じ権限者がPRのConversationへ`@cline`を含む通常コメントを投稿したときに、そのPRブランチを修正します。

| 種別 | 名前 | 用途 | 必須性 |
| --- | --- | --- | --- |
| Repository secret | `OPENAI_API_KEY` | Cline CLIのOpenAI API認証 | AI Issueワークフローを使う場合は必須 |
| Repository variable | `CLINE_MODEL` | 使用するOpenAI APIモデルID。未設定時は`gpt-5.4` | 任意 |
| Repository secret | `AI_CODING_PR_TOKEN` | AI作成PRの後続CIを自動実行したい場合のPAT | 任意 |
| Repository variable | `CLINE_GITHUB_APP_ID` | PR修正用GitHub AppのApp ID | `ai-pr-coding.yml`を使う場合は必須 |
| Repository secret | `CLINE_GITHUB_APP_PRIVATE_KEY` | PR修正用GitHub Appの秘密鍵 | `ai-pr-coding.yml`を使う場合は必須 |

- `AI_CODING_PR_TOKEN`を使う場合は、`contents: write`と`pull-requests: write`だけを必要範囲として付与します。未設定時は`GITHUB_TOKEN`を使います。
- PR修正用GitHub Appは現在のリポジトリにだけインストールし、`Contents: Read and write`と`Pull requests: Read and write`を付与します。workflowは短期installation tokenを取得してPRブランチへpushするため、そのpushで独立したPR品質workflowが再実行されます。
- PR上の`@cline`は常に修正依頼です。対象はConversationの通常コメントだけで、Files changedの行コメントとPRレビューコメントは対象外です。Issue上の`@cline`は質問回答です。
- GitHub上で`ai-question`と`ai-coding`ラベルを作成します。
- OpenAI APIキーは利用上限を設定し、信頼できる担当者だけが`ai-coding`ラベルを付与できる運用にします。APIキーやPATをリポジトリへ保存しません。
- AI Issueワークフローの利用方法・制約は[開発ガイド](development-guide.md#issueからaiを利用する)を参照してください。

## 4. 開発者の追加・削除

### 追加時

- Organizationメンバーまたは外部協力者として招待し、必要なTeamと最小権限を割り当てる。
- チーム開発では、開発ガイド、PRレビュー責任、対象ブランチ、AI Issueラベルの利用権限を共有する。

### 削除・異動時

- Organization、Team、リポジトリ協力者、CODEOWNERS、Ruleset bypass listから対象者を外す。
- 個人に発行したPAT、APIキー、外部サービスのアカウント・トークンを失効またはローテーションする。
- 所有中のIssue、PR、レビュー待ち、リリース責任を別担当へ引き継ぐ。

## 設定完了チェックリスト

### 全プロジェクト共通

- [ ] リポジトリの所有者と公開範囲を決定した
- [ ] 管理者と通常開発者の権限を最小権限で設定した
- [ ] `stg`を既定ブランチ、`prod`をリリース専用ブランチとして確認した
- [ ] GitHub Actionsの実行方針とWorkflow permissionsを確認した
- [ ] AI Issueワークフローを使う場合、必要なラベルとSecrets / variablesを設定した
- [ ] APIキーやPATをリポジトリへ保存していない

### チーム開発へ移行する場合

- [ ] `prod`と`stg`を作成した
- [ ] `.github/CODEOWNERS`を`prod`へ配置した
- [ ] `stg` / `prod`宛てのテストPRで必須チェックの成功を確認した
- [ ] `stg`用Rulesetを有効化した
- [ ] `prod`用品質ゲートRulesetを有効化した
- [ ] `prod`用更新者制限Rulesetを有効化し、リリース責任者をPR限定bypassに設定した
- [ ] `stg`と`prod`への直接pushが拒否されることを確認した
- [ ] `feature/* → stg`、`stg → prod`のPR運用をチームで共有した
