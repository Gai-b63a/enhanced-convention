# Enhanced Convention

技術スタックに依存しない、インストール可能な開発慣習。最初のパッケージは、目的を明確にした短命なブランチ、検証可能なコミット、共有履歴の保護を中心とするGit運用です。

## プロジェクトへインストール

必要環境はPython 3.9以上です。アプリ本体の言語やビルドツールに依存せず、Pythonは導入時だけ使用します。外部Pythonパッケージは不要です。

このリポジトリのルートから、導入先を指定して実行します。パスに空白がある場合は引用符で囲みます。

```sh
python scripts/install.py --project "/path/to/project" --dry-run
python scripts/install.py --project "/path/to/project"
```

Windowsの例：

```powershell
python scripts/install.py --project 'E:/GitHub/Another Project'
```

配置されるもの：

| 配置先                                | 役割                                       |
| ------------------------------------- | ------------------------------------------ |
| `docs/enhanced-convention.md`         | プロジェクトで採用・調整する規約の正本     |
| `.agents/skills/enhanced-convention/` | AIが適用するSkillと元のテンプレート        |
| `AGENTS.md`                           | 規約への参照ブロックを追加。既存本文は保持 |

インストール後、規約の「プロジェクト設定」を埋め、既存のCONTRIBUTING.mdとの正本・参照関係を整理します。既存の明示的な方針が優先されます。インストーラーは既存のCONTRIBUTING.mdを書き換えません。

同じ内容への再実行は変更を加えません。導入先ファイルが編集済み、または管理ブロックが変更済みなら、書き込みを始める前に停止します。更新時は差分を確認し、プロジェクト固有の設定を保って手動統合してください。導入はコミット、push、リモート設定変更を自動実行しません。

Skillは `$enhanced-convention` と指定して呼び出せます。Skillの再読み込み方法や認識する配置先は使用するAIツールに従ってください。別の配置を必要とするツールでは [Skillフォルダ](skills/enhanced-convention) をそのツールのスキル格納先へコピーできます。Skillを認識しないツールでも規約文書を直接参照できます。

## 含まれる慣習

- ブランチ作成時、変更前にDescriptionへ目的・範囲・完了条件を記録する。
- 一度にレビュー・検証・統合できない大きな目的を分割し、長命化を避ける。
- 関連する実装・テスト・資料を一つの論理単位で扱う。
- 意図した差分だけを検証・コミットし、変更理由を残す。
- コミット、統合、push、公開を区別し、承認範囲に従う。
- 共有履歴を保護し、実施済みと未検証を区別して報告する。

詳細は [規約テンプレート](skills/enhanced-convention/assets/convention.md) と [Skill](skills/enhanced-convention/SKILL.md) にあります。

## 取り外し

導入先の差分を確認し、`AGENTS.md`の `enhanced-convention:start` から `enhanced-convention:end` までのブロックと、上表の導入ファイルを取り除きます。採用後に追加した固有の規則や他ファイルからの参照は先に保全・整理してください。

## パッケージの検証

```sh
python scripts/test_install.py
```

一時ディレクトリで新規導入、既存文書の保持、dry-run、再実行、競合時の無変更を検証します。プロジェクトへの導入と、そこで規約が実際に守られることは別なので、採用後は小さな開発作業で運用も確認してください。

## 成り立ち

漢字福笑いプロジェクトで整備した汎用Git規約を独立させたものです。ゲーム固有の技術、パス、ポート、過去のブランチ名は含めていません。特定のリポジトリやAI製品への依存を追加せず、プロジェクト別の設定で適合させます。

参考：[Git branchのDescription](https://git-scm.com/docs/git-branch)、[Pro Gitのコミット指針](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project)、[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)。
