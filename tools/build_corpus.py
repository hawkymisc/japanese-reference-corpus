"""原稿TSVから録音原稿・対応表・文字列カバレッジを再生成する。外部依存なし。"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = {
    'core': '基本原稿：最初に録音',
    'supplement': '発音補完：必要な項目を選択',
    'longform': '長文原稿：通常の語り口で収録',
    'expression': '抑揚・感情：目的の話し方を選択',
    'evaluation': '評価原稿：参照には含めない',
}
SMALL = set('ゃゅょぁぃぅぇぉ')
PUNCT = set('、。？！・')


def kana_tokens(reading):
    tokens = []
    for c in reading:
        if c in PUNCT:
            continue
        if c in SMALL and tokens:
            tokens[-1] += c
        else:
            tokens.append(c)
    return tokens

def minutes(subset):
    chars = sum(len(r['text']) for r in subset)
    return f"{len(subset)}本・{chars:,}字・約{chars / 400:.0f}〜{chars / 300:.0f}分"


def item_block(r, partners):
    """1原稿を、本文が一目で分かる形のMarkdownにする。"""
    title = r['focus'].split('・')[0] if r['set'] == 'longform' else r['focus']
    block = [f"### {r['id']}　{title}", '', f"> {r['text']}", '']
    if r['reading']:
        block.append(f"- 読み：{r['reading']}")
    elif r['reading_notes']:
        block.append(f"- 読みの注意：{r['reading_notes']}")
    if r['set'] in ('expression', 'evaluation'):
        cond = []
        if r['intensity'] not in ('未指定', '対比', '推移'):
            cond.append(f"強度 {r['intensity']}")
        if r['scenario']:
            cond.append(r['scenario'])
        if r['pair_id']:
            cond.append(f"同文対比 → {partners[r['id']]}（この原稿は「{r['variant']}」）")
        if cond:
            block.append('- 条件：' + '／'.join(cond))
    if r['set'] != 'longform':  # 長文は全項目共通の指示なので、ファイル冒頭に一度だけ書く
        block.append(f"- 演技：{r['direction']}")
    block.append('')
    return block


def section(title, subset, partners, note=None):
    out = [f'## {title}', '']
    if note:
        out += [note, '']
    for r in subset:
        out += item_block(r, partners)
    return out


def by_category(heading_level, subset, partners):
    out = []
    for cat in dict.fromkeys(r['category'] for r in subset):
        out += [f"{heading_level} {cat}", '']
        for r in subset:
            if r['category'] == cat:
                out += item_block(r, partners)
    return out


def write_recording_scripts(rows, long_rows, stats):
    """人が読む録音台本を recording/ に区分ごとに書き出す。"""
    out_dir = ROOT / 'recording'
    out_dir.mkdir(exist_ok=True)
    pair_members = defaultdict(list)
    for r in rows:
        if r['pair_id']:
            pair_members[r['pair_id']].append(r['id'])
    partners = {i: next(j for j in ids if j != i) for ids in pair_members.values() for i in ids}
    rule = '**読むのは `>` で始まる本文だけです。** ID・見出し・読み・条件・演技指示は声に出しません。1つのIDを1つの音声ファイルにします。'
    nav = '[README](../README.md) ／ [1 基本](1_core.md) ／ [2 発音補完](2_supplement.md) ／ [3 長文](3_longform.md) ／ [4 抑揚・感情](4_expression.md) ／ [5 評価](5_evaluation.md)'

    def head(title, subset, purpose):
        return [f'# {title}', '', nav, '', f'{purpose}', '', f'分量：{minutes(subset)}（毎分300〜400字で読む仮定）', '', rule, '']

    def write(name, lines):
        (out_dir / name).write_text('\n'.join(lines).rstrip('\n') + '\n', encoding='utf-8')

    core = [r for r in rows if r['set'] == 'core']
    write('1_core.md', head('1. 基本原稿（JA001〜JA012）', core, '最初に録音する12本です。IVCではここから良質な約1〜2分を選びます。全文にかな読みを付けています。')
          + [l for r in core for l in item_block(r, partners)])
    (out_dir / 'core_read_aloud.txt').write_text('\n\n'.join(r['text'] for r in core) + '\n', encoding='utf-8')

    sup = [r for r in rows if r['set'] == 'supplement']
    write('2_supplement.md', head('2. 発音補完（JA013〜JA036）', sup, '清濁・拗音・長短・外来音・数字など、基本原稿で足りない音を補います。必要な項目を選んで録音します。全文にかな読みを付けています。')
          + [l for r in sup for l in item_block(r, partners)])

    longform = [r for r in rows if r['set'] == 'longform']
    lines = head('3. 長文（JA061〜JA140）', longform, 'PVC向けのまとまった通常音声です。普段の落ち着いた声で、声色や音量を大きく変えずに読みます。20本ごとに休憩してください。')
    lines += ['| 回 | 原稿ID | 分量 |', '|---|---|---|']
    for index in range(4):
        batch = longform[index * 20:(index + 1) * 20]
        lines.append(f"| [第{index + 1}回](#第{index + 1}回{batch[0]['id'].lower()}{batch[-1]['id'].lower()}) | {batch[0]['id']}〜{batch[-1]['id']} | {minutes(batch)} |")
    lines.append('')
    for index in range(4):
        batch = longform[index * 20:(index + 1) * 20]
        lines += section(f"第{index + 1}回（{batch[0]['id']}〜{batch[-1]['id']}）", batch, partners)
    write('3_longform.md', lines)

    expr = [r for r in rows if r['set'] == 'expression']
    fam = lambda rs, f: [r for r in rs if r['expression_family'] == f]
    lines = head('4. 抑揚・感情（JA037〜JA052、JA141〜JA268）', expr, '目的の話し方に合うものだけを選んで録音します。通常音声（1〜3）とは混ぜずに管理してください。使い方は [表現原稿の使い方](../docs/expression_guide.md) を参照。')
    lines += ['| 節 | ID | 内容 |', '|---|---|---|',
              '| [4-1 代表例](#4-1-代表例) | JA037〜JA052 | 平叙／疑問、焦点、基本的な感情 |',
              '| [4-2 感情12種×強度3段階](#4-2-感情12種強度3段階) | JA141〜JA212 | 各感情を弱・中・強それぞれ2文脈 |',
              '| [4-3 同文の抑揚対比](#4-3-同文の抑揚対比) | JA213〜JA260 | 同じ本文を2通りに読み分ける |',
              '| [4-4 発話途中の感情変化](#4-4-発話途中の感情変化) | JA261〜JA268 | 1文の中で気持ちを切り替える |', '']
    lines += section('4-1 代表例', fam(expr, 'legacy'), partners)
    lines += ['## 4-2 感情12種×強度3段階', ''] + by_category('###', fam(expr, 'emotion'), partners)
    lines += ['## 4-3 同文の抑揚対比', '', '同じ本文を2条件で読みます。同じ機材位置・同じ声質で続けて録り、ファイルは分けてください。', ''] + by_category('###', fam(expr, 'prosody'), partners)
    lines += ['## 4-4 発話途中の感情変化', '', '指定の語句を境に変化させます。人物ごとに声を変える読み方ではありません。', ''] + by_category('###', fam(expr, 'transition'), partners)
    # category headings are h3 and items are h3 too; demote items under categories
    write('4_expression.md', demote_items(lines))

    ev = [r for r in rows if r['set'] == 'evaluation']
    lines = head('5. 評価専用（JA053〜JA060、JA269〜JA304）', ev, '⚠️ **参照音声（クローンの学習素材）には絶対に含めません。** 作成した声で合成し、聞き比べるための原稿です。手順は [評価の手順](../docs/evaluation.md) を参照。')
    lines += section('5-1 一般評価', [r for r in ev if r['expression_family'] == 'legacy'], partners)
    lines += section('5-2 感情（中強度、未使用文）', [r for r in ev if r['expression_family'] == 'emotion'], partners)
    lines += section('5-3 同文の抑揚対比（未使用文）', [r for r in ev if r['expression_family'] == 'prosody'], partners)
    write('5_evaluation.md', lines)


def demote_items(lines):
    """カテゴリ見出し(###)の下にある原稿見出しを####に下げる。"""
    out, in_cat = [], False
    for l in lines:
        if l.startswith('## '):
            in_cat = False
        elif l.startswith('### ') and not l[4:6] == 'JA':
            in_cat = True
        elif l.startswith('### JA') and in_cat:
            l = '#' + l
        out.append(l)
    return out


def main():
    with (ROOT / 'source' / 'short.tsv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert len(rows) == 60
    assert [r['id'] for r in rows] == [f'JA{i:03d}' for i in range(1, 61)]
    assert Counter(r['set'] for r in rows) == {'core': 12, 'supplement': 24, 'expression': 16, 'evaluation': 8}
    assert all(set(r) == {'id', 'set', 'focus', 'direction', 'text', 'reading'} for r in rows)
    assert all(all(r.values()) for r in rows)
    assert all(all('\u3041' <= c <= '\u3096' or c == 'ー' or c in PUNCT for c in r['reading']) for r in rows)
    for r in rows:
        r['reading_notes'] = ''
    with (ROOT / 'source' / 'longform.tsv').open(encoding='utf-8') as f:
        long_rows = list(csv.DictReader(f, delimiter='\t'))
    assert [r['id'] for r in long_rows] == [f'JA{i:03d}' for i in range(61, 141)]
    assert all(set(r) == {'id', 'topic', 'text', 'reading_notes'} and all(r.values()) for r in long_rows)
    assert all(180 <= len(r['text']) <= 240 for r in long_rows)
    for r in long_rows:
        rows.append({'id': r['id'], 'set': 'longform', 'focus': r['topic'] + '・文脈内の自然な抑揚と息継ぎ',
                     'direction': '普段の落ち着いた声で、句読点と意味のまとまりに沿って読む。声色や音量を大きく変えない。',
                     'text': r['text'], 'reading': None, 'reading_notes': r['reading_notes']})
    assert len(rows) == 140
    for r in rows:
        r.update(category=r['focus'], intensity='未指定', scenario='', pair_id='', variant='', expression_family='legacy' if r['set'] in ('expression', 'evaluation') else '')
    for pair_id, ids in [('L01', ['JA037', 'JA038']), ('L02', ['JA041', 'JA042'])]:
        for r in rows:
            if r['id'] in ids:
                r['pair_id'] = pair_id
                r['variant'] = r['focus']
    with (ROOT / 'source' / 'expression.tsv').open(encoding='utf-8') as f:
        extra = list(csv.DictReader(f, delimiter='\t'))
    assert [r['id'] for r in extra] == [f'JA{i:03d}' for i in range(141, 305)]
    assert all(all(r[k] for k in ('category', 'intensity', 'scenario', 'direction', 'text', 'reading_notes')) for r in extra)
    assert Counter(r['set'] for r in extra) == {'expression': 128, 'evaluation': 36}
    emotion = extra[:72]
    assert len(set(r['category'] for r in emotion)) == 12
    assert set(Counter((r['category'], r['intensity']) for r in emotion).values()) == {2}
    assert set(r['intensity'] for r in emotion) == {'弱', '中', '強'}
    assert len(set(r['text'] for r in emotion)) == 72
    assert len(set(r['category'] for r in extra[72:120])) == 12
    assert set(Counter(r['category'] for r in extra[72:120]).values()) == {4}
    assert {r['category'] for r in extra[128:140]} == {r['category'] for r in emotion}
    assert {r['category'] for r in extra[140:]} == {r['category'] for r in extra[72:120]}
    assert len(set(r['category'] for r in extra[120:128])) == 4
    assert set(Counter(r['category'] for r in extra[120:128]).values()) == {2}
    for i, r in enumerate(extra):
        r['reading'] = None
        r['focus'] = r['category'] + '・' + r['intensity']
        r['expression_family'] = 'emotion' if i < 72 or 128 <= i < 140 else 'transition' if 120 <= i < 128 else 'prosody'
        rows.append(r)
    assert len(rows) == 304 and len({r['id'] for r in rows}) == 304
    assert Counter(r['set'] for r in rows) == {'core': 12, 'supplement': 24, 'longform': 80, 'expression': 144, 'evaluation': 44}
    pairs = defaultdict(list)
    for r in rows:
        if r['pair_id']:
            pairs[r['pair_id']].append(r)
    assert len(pairs) == 38  # 2 legacy, 24 new reference, 12 held-out contrasts.
    for pair in pairs.values():
        assert len(pair) == 2 and len({r['text'] for r in pair}) == 1
        assert len({r['variant'] for r in pair}) == len({r['direction'] for r in pair}) == 2
        assert len({r['set'] for r in pair}) == 1
    duplicates = defaultdict(list)
    for r in rows:
        duplicates[r['text']].append(r['id'])
    assert sorted(sorted(v) for v in duplicates.values() if len(v) > 1) == sorted(sorted(r['id'] for r in p) for p in pairs.values())
    assert not ({r['text'] for r in rows if r['set'] == 'evaluation'} & {r['text'] for r in rows if r['set'] != 'evaluation'})

    # These are kana spellings, not acoustically verified phonemes/allophones.
    basic = list('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわがぎぐげござじずぜぞだでどばびぶべぼぱぴぷぺぽ')
    palatal = [a + b for a in 'きぎしじちにひびぴみり' for b in 'ゃゅょ']
    foreign = ['ふぁ', 'ふぃ', 'ふぇ', 'ふぉ', 'てぃ', 'でぃ', 'うぃ', 'うぇ', 'うぉ', 'しぇ', 'ちぇ', 'じぇ']
    expected = basic + palatal + foreign + ['っ', 'ん', 'ー']
    witnesses = {}
    for token in expected:
        ids = [r['id'] for r in rows if r['set'] != 'evaluation' and r['reading'] and token in kana_tokens(r['reading'])]
        assert ids, f'Missing kana token: {token}'
        witnesses[token] = ids

    records = []
    stats = {}
    text_dir = ROOT / 'data' / 'texts'
    text_dir.mkdir(parents=True, exist_ok=True)
    for group in GROUPS:
        subset = [r for r in rows if r['set'] == group]
        # Uniform planning assumption for all sets; actual recorded duration takes precedence.
        chars = sum(len(r['text']) for r in subset)
        stats[group] = {'clips': len(subset), 'text_characters': chars,
                        'estimated_minutes': [round(chars / 400, 1), round(chars / 300, 1)]}
        for r in subset:
            (text_dir / f"{r['id']}.txt").write_text(r['text'] + '\n', encoding='utf-8')
            records.append({**r, 'language': 'ja', 'text_origin': 'synthetic_original', 'planned_audio_path': f"audio/{r['id']}.wav",
                            'audio_path': None, 'actual_transcript': None, 'duration_seconds': None, 'recording_status': 'not_recorded'})
    write_recording_scripts(rows, long_rows, stats)
    (ROOT / 'data' / 'corpus.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in records), encoding='utf-8')
    fields = ['id', 'set', 'expression_family', 'category', 'intensity', 'scenario', 'pair_id', 'variant', 'text', 'reading', 'reading_notes', 'direction', 'planned_audio_path', 'audio_path', 'actual_transcript', 'duration_seconds', 'recording_status', 'speaker_id', 'take', 'qc_notes']
    with (ROOT / 'templates' / 'recording_manifest.template.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(records)
    report = ['# 検査結果', '', 'これはテキストの構造と読み仮名の文字列検査です。音声・音素アラインメント・アクセントの実測検証ではありません。', '', '| 区分 | 本数 | 本文文字数 | 推定発話分数 |', '|---|---:|---:|---:|']
    for group, stat in stats.items():
        report.append(f"| {group} | {stat['clips']} | {stat['text_characters']} | {stat['estimated_minutes'][0]}–{stat['estimated_minutes'][1]} |")
    total_chars = sum(len(r['text']) for r in rows)
    neutral_chars = sum(len(r['text']) for r in rows if r['set'] in ('core', 'supplement', 'longform'))
    assert neutral_chars / 400 >= 40
    report.extend(['', f'合計：{len(rows)}本、{total_chars:,}字、約{total_chars / 400:.1f}〜{total_chars / 300:.1f}分。通常の語り口の候補116本：{neutral_chars:,}字、約{neutral_chars / 400:.1f}〜{neutral_chars / 300:.1f}分。', '', '推定は句読点込みの日本語本文を毎分300〜400字で読むという作業上の仮定です。数字・略語・読み方・間で変動します。休憩や録り直しは含みません。採用する音声の実測時間を優先してください。', '', 'ID 304件の一意性、必須欄、全文かな読み60件の文字種、長文80件の長さ、追加164件のメタデータ、感情12種×強度3段階×2文脈、評価文の分離を検査済み。同文38組（参照26組、評価12組）は意図した対比で、各組の本文一致と演技指示の相違を検査しています。', '', f'全文かな読みのある参照候補52本について、基本かな{len(basic)}種・拗音{len(palatal)}種・選択した外来音{len(foreign)}種・特殊拍表記3種、計{len(expected)}項目の出現を確認。長文80本、追加164本、元の評価8本はこの文字列カバレッジの集計対象外です。すべての音素連鎖を網羅するという意味ではありません。', '', '「ぢ・づ」は「じ・ず」と別音素とは扱わず、助詞表記や長母音、母音無声化・撥音の異音もこの検査では音声に変換していません。音響上の実現は録音後に確認してください。', '', '| 読み表記 | 含まれる原稿ID |', '|---|---|'])
    report.extend(f"| {k} | {', '.join(v)} |" for k, v in witnesses.items())
    (ROOT / 'reports' / 'coverage_report.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    expressions = [r for r in rows if r['set'] == 'expression']
    evaluations = [r for r in rows if r['set'] == 'evaluation']
    matrix = ['# 抑揚・感情表現の収録範囲', '', f"感情・抑揚：{len(expressions)}録音項目、異なる本文{len({r['text'] for r in expressions})}種類、{stats['expression']['text_characters']:,}字、推定{stats['expression']['estimated_minutes'][0]}〜{stats['expression']['estimated_minutes'][1]}分。", '', '本数は録音条件ごとのID数です。同文を別条件で読む項目を含みます。カバレッジは設計項目の充足であり、音声品質の保証ではありません。', '', '## 感情12種類：各強度に異なる2本文', '', '| 感情 | 弱 | 中 | 強 | 未使用の評価文（中） |', '|---|---|---|---|---|']
    for cat in dict.fromkeys(r['category'] for r in emotion):
        cells = [', '.join(r['id'] for r in emotion if r['category'] == cat and r['intensity'] == level) for level in ('弱', '中', '強')]
        held = ', '.join(r['id'] for r in extra[128:140] if r['category'] == cat)
        matrix.append('| ' + ' | '.join([cat] + cells + [held]) + ' |')
    matrix += ['', '## 抑揚12観点：2本文×2条件', '', '| 観点 | 本文1の対比ID | 本文2の対比ID | 未使用の評価対 |', '|---|---|---|---|']
    for cat in dict.fromkeys(r['category'] for r in extra[72:120]):
        subset = [r for r in extra[72:120] if r['category'] == cat]
        held = ', '.join(r['id'] for r in extra[140:] if r['category'] == cat)
        matrix.append(f"| {cat} | {subset[0]['id']} / {subset[1]['id']} | {subset[2]['id']} / {subset[3]['id']} | {held} |")
    matrix += ['', '## 発話途中の感情変化：4種類×2本文', '', '| 推移 | 原稿ID |', '|---|---|']
    for cat in dict.fromkeys(r['category'] for r in extra[120:128]):
        matrix.append(f"| {cat} | {', '.join(r['id'] for r in extra[120:128] if r['category'] == cat)} |")
    matrix += ['', '既存JA037〜JA052の16項目も維持しています。評価は既存8項目＋感情12項目＋抑揚対比24項目＝44項目、異なる本文32種類です。感情の弱・強やすべての推移の独立した未使用文は含めていないため、その用途の最終評価では追加してください。', '', '時間は本文毎分300〜400字の仮定。感情の間、休憩、録り直しで所要時間は増えます。']
    (ROOT / 'reports' / 'expression_coverage.md').write_text('\n'.join(matrix) + '\n', encoding='utf-8')
    eval_fields = ['id', 'category', 'intensity', 'pair_id', 'variant', 'direction', 'model', 'settings', 'generated_audio_path', 'speaker_similarity_0_2', 'pronunciation_0_2', 'accent_0_2', 'prosody_0_2', 'voice_stability_0_2', 'expression_match_0_2', 'pair_distinguishable', 'notes']
    with (ROOT / 'templates' / 'evaluation_scores.template.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=eval_fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(evaluations)
    print(json.dumps({'total': len(rows), 'statistics': stats, 'kana_targets_checked': len(expected)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
