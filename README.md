# ios-ai-usage

iPhoneのホーム画面にCodex（ChatGPT）とClaudeの残量をまとめて表示するウィジェットです。

![プレビュー](preview.png)

> 非公式プロジェクトです。OpenAIおよびAnthropicとは一切関係ありません。

## 作ったきっかけ

最初はOpenAIもAnthropicもスマホのホーム画面で利用状況を見る方法がなかったので、自分で作りました。
リポジトリに上げようとした頃には両社とも独自の表示機能を出していましたが、デザインがバラバラで並べると統一感がありませんでした。
そこでスクリプトを少し整理して、ここに置いておくことにしました。

表示内容：5時間 / 週間枠の残量（%）とリセットまでのカウントダウン、次回請求日（Claudeは推定値）。UIは日本語です。

## 使い方

必要なもの：Linuxサーバー（systemd、`curl`、`python3`）、ドメイン、iPhoneの[Scriptable](https://scriptable.app)。

**1. サーバー**

```bash
git clone https://github.com/kisukri/ios-ai-usage.git && cd ios-ai-usage
./install.sh          # 定期実行を登録（出力される url path は秘密のパスです）
./login.sh codex      # 案内に従ってブラウザでログイン
./login.sh claude     # /login を入力し、完了したら /exit
```

**2. HTTPS**（Caddyの例）

```
usage.example.com {
    reverse_proxy 127.0.0.1:8787
}
```

**3. iPhone**

Scriptableで新規スクリプトを作成して `widget.js` を貼り付け、1行目を `https://usage.example.com/<url path>/usage.json` に書き換えてから、ホーム画面にMediumサイズのScriptableウィジェットを追加します。
スクリプトを実行して「背景を壁紙に合わせる」を選ぶと、背景を壁紙になじませることができます（現在はiPhone 16 Proのみ対応）。

**Claudeのログインは約30日で期限が切れます**。ウィジェットに案内が出たら `./login.sh claude` を実行してください。

## 仕組み

サーバーが10分ごとにCodex / Claude Codeのログイン情報から利用状況を取得し、割合と時刻だけのJSONを生成します。iPhoneはそのJSONを読み込んで表示しています。

## 注意事項

- 公式に公開されていないAPIを使用しているため、予告なく使えなくなる可能性があります。
- サーバー上にログイントークンが保存されるため、サーバーの管理にはご注意ください。`data/` と `config.json` はコミットしないでください。
- OpenAI、ChatGPT、Codex、Anthropic、Claudeは各社の商標です。`widget.js` に含まれるOpenAIおよびClaudeのロゴは各サービスの識別のみを目的としており、MITライセンスの対象外です。

アンインストール：`./uninstall.sh`

## License

[MIT](LICENSE)（ロゴを除く）
