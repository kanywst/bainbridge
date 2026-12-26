# Bainbridge

運用の一部を AI エージェントに任せるチームのための、運用の手順。アラート・依頼・変更から始まり、サービスが戻ったことを確かめて終わる。

[English](README.md) | **日本語**

[![CI](https://github.com/kanywst/bainbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/kanywst/bainbridge/actions/workflows/ci.yml)

> 状態: v0.1 の提案。実際に運用したチームはまだない。文中の数値は出発点であり、検証結果ではない。

## どう動くか

あるチームは、異常なホストをロードバランサーから外す操作を、人間の承認後にエージェントに実行させている。3 か月が過ぎ、12 月 10 日を最後に、誰も手で行っていない。

```console
$ python3 bainbridge.py check examples/actions.toml --date 2027-03-15
...
FAIL action take-host-out: approve, allowed only propose
       last done by hand 95 days ago, limit 90
```

この日から、エージェントは提案だけを書き、ホストを外すのは人間になる。誰かがもう一度手で行えば、エージェントは再び実行できる。

承認があればエージェントが実行できる操作では、1 件の対応は次のように進む。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/case.ja.dark.svg">
  <img src="docs/case.ja.light.svg" width="520" alt="架空のケースの経過。エージェントが証拠を集めて提案し、Ben が承認し、エージェントが実行し、Ben が利用者に知らせる。">
</picture>

これは架空のケースで、[記録のファイル](examples/cases/2026-12-18-errors-web-2.md) (英語) もある。誰が何を行うかは、[操作のモード](METHOD.ja.md#エージェントに任せる範囲)で決まる。

## なぜ作るか

開発には、AI-DLC や仕様駆動開発など、エージェントと働くための手法がある。これらは「作りたいもの」から始まる。運用は「起きたこと」から始まる。運用向けに見つかったものの多くは、特定の会社の社内システムの説明か、特定の製品のマニュアルだった。AI-DLC には運用のフェーズがあるが、開発の終わりから始まる。[出典と比較](METHOD.ja.md#他との違い)。

## 4 つの規則

1. **信号には担当者と期限を付ける。** 期限内に誰も応答しなければ、自動で次の人に渡る。
2. **先に灯をつける。** サービスを戻してから原因を探す。
3. **エージェントが単独で実行できるのは、人間が最近手で行った作業だけ。** 練習が途切れたら、エージェントは提案だけに戻り、実行は人間が行う。
4. **助けを呼ぶ経路を試す。** 偽の信号を出し、人間が動くまでの時間を測る。

名前の由来は 3 である。操縦士や原子炉運転員は、練習が途切れると許可を失う。ここでは機械が失う。同じ規則はほかに見つからなかったが、[網羅的に調べたわけではない](METHOD.ja.md#他との違い)。

## はじめ方

Python 3.11 以降が必要。チェック用のスクリプトは 1 ファイルで、依存するものはない。

```sh
git clone https://github.com/kanywst/bainbridge
cd bainbridge
python3 bainbridge.py check examples/actions.toml --date 2026-12-26
```

各操作に今日どこまで許されるかを表示する。ファイルの設定がそれを超えていれば失敗する。ファイルの内容が事実かどうかは分からない。[それはレビューで確かめる](METHOD.ja.md#上げる条件と下げる条件)。

自分のチームでは次の順に進める。

1. **初日。** 運用リポジトリの直下に `bainbridge.py` と `templates/` をコピーし、[templates/actions.toml](templates/actions.toml) も直下にコピーする。ケースは `cases/`、runbook は `runbooks/` に置く。よく来る信号を 1 つと、それに対して行う操作を 2〜3 個書く。すべて `propose` にする。
2. **1〜4 週目。** エージェントに読み取り専用の権限を与える。1 件ごとに [templates/case.md](templates/case.md) を提案の欄まで書かせる。判断と実行は人間が行う。並行して、操作ごとに [templates/runbook.md](templates/runbook.md) から runbook を書き、誰かがそのとおりに手で実行する。
3. **4 週目。** 記録を見返す。提案が正しく、`bainbridge.py check` が許せば、その操作を `approve` に上げる。エージェントには、その操作の権限だけを渡す。
4. **その後。** [さらに厳しい条件](METHOD.ja.md#上げる条件と下げる条件)を満たした操作を `auto` に上げる。`check` は毎日実行する。誰もファイルを編集しなくても、練習の期限は切れるためである。GitHub Actions では [templates/check-daily.yml](templates/check-daily.yml) を使える。

エージェントの確認にかかる時間が、自分で作業する時間を超えたら、中止するか `propose` に戻す。

### エージェントに使わせる

Claude Code では、次のコマンドで [skill](skills/bainbridge/SKILL.md)、チェック用のスクリプト、テンプレートが入る。

```text
/plugin install bainbridge --marketplace kanywst/bainbridge
```

skill を読めるほかのエージェントでは、`skills/bainbridge` をそのエージェントが読む場所に、`bainbridge.py` と `templates/` をリポジトリの直下にコピーする。skill はエージェントに振る舞い方を伝えるだけである。実際に止めるのは、権限を渡さないことである。

## ファイルの一覧

テンプレート、例、skill は英語だけを用意している。

| ファイル | 内容 |
| --- | --- |
| [METHOD.ja.md](METHOD.ja.md) | 手順の本体。段階、モード、条件、訓練、役割 |
| [bainbridge.py](bainbridge.py) | チェック用のスクリプト |
| [templates/](templates/) | 操作の一覧、ケース、小さな信号の日誌、runbook、毎日のチェック |
| [examples/](examples/) | 架空の 4 人のチーム |
| [skills/bainbridge](skills/bainbridge/SKILL.md) | エージェントへの指示 |
| [CHANGELOG.md](CHANGELOG.md) | 規則、数値、ファイル形式の変更 |

試した場合は、途中でやめた場合も含めて[結果を知らせてほしい](https://github.com/kanywst/bainbridge/issues/new?template=field-report.yml)。日本語でもよい。貢献の方法は [CONTRIBUTING.md](CONTRIBUTING.md) にある。

## 名前の由来

Lisanne Bainbridge は、工場の設備を動かす人間を研究した心理学者。1983 年の論文 [Ironies of Automation](http://www.complexcognition.co.uk/2021/06/ironies-of-automation.html) で、設備が自動で動くようになった後、運転員に何が残るかを論じた。

> By taking away the easy parts of their task, automation can make the difficult parts of the human operator's task more difficult.
> (仕事の易しい部分を取り去ることで、自動化は運転員の仕事の難しい部分をさらに難しくしうる)

運転員は、異常が起きたときに限って交代を求められる。しかし日々の作業は機械が行うので、そのための技能は衰えていく。論文は、勤務ごとに短時間でも手で動かすか、シミュレーターで練習することを提案している。規則 3 は、この提案に期限を付けたものである。

本人はこのプロジェクトに関わっておらず、推薦もしていない。

## 1900 年の灯台

残りの 3 つの規則は、1 つの事故から読み取れる。Flannan Isles は、スコットランドのアウター・ヘブリディーズ諸島の西にある灯台。1900 年 12 月、3 人の灯台守が姿を消した。船着き場で道具を固定しているときに波にさらわれた、というのが最も有力な見方である。灯は 12 月 15 日から 25 日まで消えていた。

- **規則 1。** 最初の夜に、通りかかった船が気づいた。岸には灯を見張る係がいて、毎晩「見えない」と記録していた。もやで 4〜5 日続けて見えないこともあった。係は不安を感じ始めていたが、報告書には、いつ知らせるべきかの決まりは出てこない。報告書は、それを決めるよう勧めている。
- **規則 2。** 12 月 26 日に交代の船が無人の灯台を見つけると、まず建物の中を確かめ、残った人たちはその夜のうちに灯をつけた。島の残りの捜索は翌日に行った。
- **規則 4。** 事故の 8 日前、主任の灯台守は、信号を上げて「どれだけ早く岸から見つけられ、どれだけ早く対応されるか」を確かめてみたいと話していた。

出典: [Northern Lighthouse Board](https://www.nlb.org.uk/history/flannan-isles/) (1901 年 1 月 8 日付の監督官の報告書を含む)。船の報告がいつ届いたかは、同じ組織のページの間でも食い違う。[12 月 18 日](https://www.nlb.org.uk/lighthouses/flannan-islands/)とするページと、失踪が判明した後とするページがある。

## ライセンス

コードは [MIT](LICENSE)、文章は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
