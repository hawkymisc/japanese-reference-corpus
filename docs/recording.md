# 録音と対応づけの手順

[README](../README.md) に戻る

## 収録のルール

- 読むのは各原稿の **本文だけ**。ID、見出し、読み、演技指示は読みません。括弧の演技タグを追加する必要もありません。
- 同じ話者・同じ機材位置・同じ部屋を基本にし、長文は20本ごとに休憩します（[長文原稿](../recording/3_longform.md) に4回分の区切りがあります）。
- 大声、強いささやき、笑い声、泣き声を長さを増やすために足さないでください。原稿にない相づちや言い直しも入れません。
- 自分の声を再現する場合は、自分が読んだ音声を対応させます。

## 手順

1. `templates/recording_manifest.template.csv` をリポジトリ直下に `recording_manifest.csv` としてコピーします（`.gitignore` 済み）。
2. IDごとに本文を読み、例えば `audio/JA061.wav` に保存します（`audio/` も `.gitignore` 済み）。WAVは保存名の例で、APIがWAVを必須としているわけではありません。
3. 次の列を記入します。

   | 列 | 記入内容 |
   |---|---|
   | `audio_path` | 実在するファイルの相対パス |
   | `duration_seconds` | 実測の秒数 |
   | `speaker_id`／`take` | 話者とテイク番号 |
   | `actual_transcript` | 実際の発話と一致する本文。原稿どおりなら `text` をコピー |
   | `recording_status` | 採用 `accepted`／不採用 `rejected` |
   | `qc_notes` | 不採用などの理由 |

4. 読み間違い・脱落があれば、原則としてそのIDを録り直します。言い換えを採用する場合は、発話に合わせて `actual_transcript` を修正します。
5. 聞き直して、語尾の切れ、雑音、反響、音割れ、話者や声色の混在がないか確認します。
6. 連続録音した場合は、IDごとに音声を切り分けてから登録します。テキストだけを分けても、音声との位置合わせは自動では完了しません。

## テンプレートの初期状態

`planned_audio_path` は予定名にすぎません。初期状態の `audio_path`、`actual_transcript`、`duration_seconds` は空欄、`recording_status` は `not_recorded` です。抑揚・感情用の列（`expression_family`、`pair_id` など）は [表現原稿の使い方](expression_guide.md#対応表の項目) を参照してください。
