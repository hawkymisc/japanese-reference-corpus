# 日本語参照音声用・録音原稿集

ElevenLabsなどのボイスクローン用に、**自分で読み上げて録音するためのオリジナル原稿**です。304本・本文合計30,415字。音声は含みません。

## まず何をすればいいか

| やりたいこと | 録音する原稿 | 目安 |
|---|---|---|
| IVC（手軽なクローン）を試す | [1. 基本原稿](recording/1_core.md) の12本 | 録音して良い部分を約1〜2分選ぶ |
| PVC（本格的なクローン）を作る | [1. 基本](recording/1_core.md)＋[2. 発音補完](recording/2_supplement.md)＋[3. 長文](recording/3_longform.md) の116本 | 約45〜60分。採用分が30分以上あるか確認 |
| 感情・抑揚も再現したい | [4. 抑揚・感情](recording/4_expression.md) から目的に合うもの | 通常音声とは分けて管理 |
| できた声を評価する | [5. 評価専用](recording/5_evaluation.md) の44本 | **参照音声には混ぜない** |

詳しくは [ElevenLabsでの使い分け](docs/elevenlabs.md) を参照してください。

## 録音のしかた（要点）

1. 台本の **`>` で始まる本文だけ** を読みます。ID・読み・演技指示は読みません。
2. 1つのIDを1つの音声ファイルにし、`audio/JA001.wav` のように保存します。
3. [`templates/recording_manifest.template.csv`](templates/recording_manifest.template.csv) を `recording_manifest.csv` にコピーし、録音結果を記入します。
4. 合成した声を [評価の手順](docs/evaluation.md) で採点し、足りないところを補います。

手順の詳細は [録音と対応づけ](docs/recording.md) にあります。

## フォルダ構成

```
recording/   録音台本（人が読むもの）
  1_core.md           基本 12本        JA001〜JA012
  2_supplement.md     発音補完 24本    JA013〜JA036
  3_longform.md       長文 80本        JA061〜JA140（4回に分けて収録）
  4_expression.md     抑揚・感情 144本  JA037〜JA052、JA141〜JA268
  5_evaluation.md     評価専用 44本    JA053〜JA060、JA269〜JA304
  core_read_aloud.txt 基本12本の本文だけ
docs/        説明
  elevenlabs.md       IVC／PVCでの使い分け
  recording.md        録音と対応表の記入手順
  evaluation.md       できた声が十分かを判断する手順
  expression_guide.md 抑揚・感情原稿の使い方
  design.md           原稿の設計・発音の観点・読みの扱い
templates/   記入用CSV（コピーして使う）
data/        機械処理用（corpus.jsonl、ID別本文 texts/JA001.txt〜JA304.txt）
reports/     検査結果（読み表記の出現、感情別の収録範囲）
source/      編集元のTSV
tools/       生成スクリプト
```

`recording/`、`data/`、`templates/`、`reports/` はすべて自動生成です。**直接編集せず**、`source/` のTSVを直してから再生成してください。

```sh
python3 tools/build_corpus.py
```

Python標準ライブラリだけで動きます。録音ファイル（`audio/`）や記入済みの `recording_manifest.csv`／`evaluation_scores.csv` は変更せず、音声生成APIも呼び出しません。

## 注意

- 発話時間は「毎分300〜400字で読む」という仮定による概算です。実測時間を優先してください。
- 304本あれば必ず十分という品質保証ではありません。[評価](docs/evaluation.md) で判断してください。
- IDが区分ごとに飛び飛びなのは、後から追加した項目に続きの番号を振ったためです（[設計](docs/design.md)）。
