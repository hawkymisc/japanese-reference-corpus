# ElevenLabsでの使い分け

[README](../README.md) に戻る

公式資料確認日：2026年11月7日

## Instant Voice Cloning（IVC）

- 公式推奨は **約1〜2分の良質な音声**。長く追加しても改善しない場合があるため、この原稿集を全部アップロードする必要はありません。
- まず [基本原稿 JA001〜JA012](../recording/1_core.md) を録音し、実測で約1〜2分になる、同じ話し方の良質な部分を選びます。
- 短すぎれば [発音補完](../recording/2_supplement.md) から追加し、長すぎれば選別します。

参考：[公式IVCガイド](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning)

## Professional Voice Cloning（PVC）

- 公式の最低目安は **30分**、より良い結果には **2〜3時間** に近い音声が推奨されています。
- 本セットでは、通常の語り口の116本（[基本](../recording/1_core.md)・[発音補完](../recording/2_supplement.md)・[長文](../recording/3_longform.md)、約45〜60分）を録音し、採用音声が30分以上あることを確認する運用を想定しています。
- 45〜60分は初回収録の設計であり、公式の最適量や品質保証ではありません。必要な追加量は [評価](evaluation.md) で判断します。
- 話し方の一貫性を重視する公式方針に合わせ、強い感情表現をすべて混ぜて通常音声の長さを稼ぐ使い方は想定していません。[抑揚・感情原稿](../recording/4_expression.md) は目的に合うものだけを別に扱います。

参考：[公式PVCガイド](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/professional-voice-cloning)

## テキストはAPIの必須入力ではない

`POST /v1/voices/add` は音声ファイルと名前等を受け取ります。このセットのテキスト対は、録音内容の管理・発音確認・評価・別の処理への再利用のためのものです。CSVやJSONLの列名を、そのままAPIパラメータとして送信しないでください。

参考：[公式IVC作成API](https://elevenlabs.io/docs/api-reference/voices/ivc/create)
