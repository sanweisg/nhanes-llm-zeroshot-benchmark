# -*- coding: utf-8 -*-
"""Renumber references by order of first citation and reorder the refs list accordingly.
Old numbers in the builder text are 1..16, 19 (Brown) and 20 (Ko) after the two uncited entries were removed."""
import re

TOK = re.compile(r'\[(\d+(?:[,\u2013]\d+)*)\]')
OLD_NUMS = list(range(1, 17)) + [19, 20]


def expand(tok):
    nums = []
    for part in tok.split(','):
        if '\u2013' in part:
            a, b = part.split('\u2013')
            nums += list(range(int(a), int(b) + 1))
        else:
            nums.append(int(part))
    return nums


def compress(nums):
    nums = sorted(set(nums))
    out = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            out.append(f"{nums[i]}\u2013{nums[j]}")
        else:
            out += [str(n) for n in nums[i:j + 1]]
        i = j + 1
    return '[' + ','.join(out) + ']'


def process(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    i0 = lines.index('refs = [')
    i1 = i0 + 1
    while lines[i1].strip() != ']':
        i1 += 1
    entries = []
    for ln in lines[i0 + 1:i1]:
        txt = ln.strip()
        if txt.endswith(','):
            txt = txt[:-1]
        assert txt.startswith("'") and txt.endswith("'"), txt
        entries.append(txt[1:-1])
    assert len(entries) == len(OLD_NUMS), (len(entries), len(OLD_NUMS))
    by_old = dict(zip(OLD_NUMS, entries))

    body_idx = [k for k, l in enumerate(lines) if l.startswith("para(d, '")]
    order = []
    for k in body_idx:
        for m in TOK.finditer(lines[k]):
            for n in expand(m.group(1)):
                if n not in order:
                    order.append(n)
    missing = [n for n in OLD_NUMS if n not in order]
    print(path, 'entries', len(entries), 'cited', len(order), 'missing', missing)
    assert not missing, missing
    assert len(order) == len(OLD_NUMS), (len(order), len(OLD_NUMS))

    mapping = {old: i + 1 for i, old in enumerate(order)}
    for k in body_idx:
        lines[k] = TOK.sub(lambda m: compress([mapping[n] for n in expand(m.group(1))]), lines[k])

    new_entries = [by_old[old] for old in order]
    lines[i0 + 1:i1] = [" '" + e.replace("'", "\\'") + "'," for e in new_entries]
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))
    print(' renumbered', len(new_entries), 'refs; first:', new_entries[0][:70])
    return mapping


m_en = process('make_manuscript_v4.py')
m_zh = process('make_manuscript_v5_zh.py')
print('same mapping:', m_en == m_zh)
print(m_en)
