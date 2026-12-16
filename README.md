# Enhanced Convention

AIエージェントへ文書を渡すだけで導入できる、技術スタックに依存しない開発慣習です。

## 使い方

[ENHANCED_CONVENTION.md](ENHANCED_CONVENTION.md)をAIエージェントに渡し、次のように依頼してください。

> この文書のEnhanced Conventionを、現在のプロジェクトに導入してください。

この1ファイルに導入手順とGit運用規約が入っています。添付するか、エージェントが読めるパス・URLを指定するだけで使えます。Pythonや専用ツール、Skillのインストールは不要です。

エージェントが既存の規約と設定を確認し、プロジェクトに合う形で規約を配置し、AGENTS.mdなどの入口から参照できるようにします。既存規約があれば内容を統合し、固有の設定を保ちます。

## 含まれる慣習

- ブランチ作成時にDescriptionへ目的・範囲・完了条件を記録する。
- 大きな目的を分割し、ブランチの長命化を避ける。
- 関連する実装・テスト・資料を論理単位として検証・コミットする。
- コミット、マージ、push、公開の権限と結果を区別する。
- 共有履歴を保護し、検証済み・未確認を分けて報告する。

## 以前の版からの更新

以前のPythonインストーラーで導入済みのプロジェクトでも、同じ文書を渡して更新を依頼できます。既存の `docs/enhanced-convention.md` やCONTRIBUTING.mdの固有設定を保って差分を適用し、参照を重複追加しません。旧Skillが配置済みなら、参照関係と固有変更を確認してから整理してください。

## 成り立ちと参考資料

漢字福笑いプロジェクトで整備したGit開発慣習を汎用化したものです。

- [Git branchのDescription](https://git-scm.com/docs/git-branch)
- [Pro Gitのコミット指針](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project)
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
