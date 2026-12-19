"""Replay editorial decisions in reading order. Only accepted prose teaches the reader."""
from collections import defaultdict
from copy import deepcopy
import re

from check_coherence import topics
from research_integrity import digest, index, require, substantive, validate
from writing_style import sentences

FILES = ('narrative_plan', 'sentence_register', 'reader_state', 'editorial_review')


def outline(plan):
    substantive(plan['argument'], plan['writer'], plan['continuity'])
    index(plan['sections'])
    pairs = [(s, p) for s in plan['sections'] for p in s['paragraphs']]
    index(p for _, p in pairs)
    index(plan['entities'])
    names = set()
    for entity in plan['entities']:
        if 'assumed_reason' in entity:
            substantive(entity['assumed_reason'])
        for name in entity['names']:
            key = name.strip().casefold()
            require(key not in names, f'Ambiguous entity name {name}')
            names.add(key)
    for section, paragraph in pairs:
        substantive(section['purpose'], paragraph['purpose'], paragraph['bridge'])
        for block in paragraph.get('before', []):
            require(re.fullmatch(r'!\[[^\]]+\]\(.+\)|\|.*\|', block),
                    'Only Markdown images or table rows may precede a paragraph')
    return pairs


def visible(text):
    """Leave inline link labels visible and ignore trailing parenthetical citations."""
    text = re.sub(r'\(\[[^\]]+\]\([^)]+\)(?:\s*·\s*\[[^\]]+\]\([^)]+\))*\)\s*$', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return text.replace('**', '').strip()


def reading_prompts(rows, entities):
    """Prompt the editor about possible omissions, including before acceptance."""
    previous = None
    seen = set()
    openers = set('The This That These Those There Their Its For From With When After Before While '
                  'At By In On One Two Three Four Both However Le La Les Un Une Des Dans En Ce Cette '
                  'Ces Pour Sur Après Avant'.casefold().split())
    for row in rows:
        key = row['id']
        text = visible(row['sentence']['text'])
        current = topics(text)
        if previous is not None and not previous.intersection(current):
            yield f'{key} — check the link with the previous sentence'
        previous = current
        for entity in entities:
            for name in sorted(entity['names'], key=len, reverse=True):
                text = re.sub(r'(?<!\w)' + re.escape(name) + r'(?!\w)', ' ', text, flags=re.I)
        for word in re.findall(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", text):
            if len(word) > 1 and word[0].isupper() and word.casefold() not in openers | seen:
                yield f'{key} — does “{word}” need an introduction or an alias in the plan?'
                seen.add(word.casefold())


def check_evidence(line, findings, sources):
    fids, eids = set(line['finding_ids']), set(line['evidence_ids'])
    require(eids <= sources.keys(), 'Unknown evidence')
    require(fids <= findings.keys(), 'Unknown or withheld finding')
    if line['kind'] == 'claim':
        require(fids and eids, 'A claim needs findings and evidence')
    elif line['kind'] == 'context' or line['introductions']:
        require(eids, 'Source the context or introduction')
    else:
        require(not fids and not eids, 'Classify factual material as a claim or context')
    if fids:
        cited = set()
        for fid in fids:
            finding = findings[fid]
            require(eids.intersection(finding['supporting']), f'No supporting passage for {fid}')
            cited.update(finding['supporting'] + finding['contrary'])
        require(eids <= cited, 'Unrelated evidence for this finding')


def teach(state, row, entities, findings, sources):
    key, line = row['id'], row['sentence']
    text = visible(line['text'])
    require(text and re.search(r'[.!?…][”’"»)]*$', text) and len(list(sentences(text))) == 1
            and not text.startswith(('#', '|', '![', '<!--')), 'Propose one complete sentence')
    substantive(line['purpose'], line['subject'], line['inherited_information'], line['new_information'])
    known = {k['sentence_id'] for k in state['knowledge']}
    require(not known or line['requires'], 'Link the sentence to prior context')
    require((line['relationship'] == 'opening') == (not known), 'Use opening only for the first sentence')
    require(set(line['requires']) <= known, 'Required context has not been established')
    require(not known or state['knowledge'][-1]['sentence_id'] in line['requires'],
            'Account for the immediately preceding sentence')
    check_evidence(line, findings, sources)
    introduced = {e['entity_id'] for e in state['introduced_entities']}
    explanations = index(line['introductions'], 'entity_id')
    for entity in entities:
        eid = entity['id']
        appears = any(re.search(r'(?<!\w)' + re.escape(name) + r'(?!\w)', text, re.I)
                      for name in entity['names'])
        if not appears or eid in introduced:
            continue
        if eid in explanations:
            info = explanations.pop(eid)
            desc = info['description']
            substantive(desc)
            require(desc in text and desc.casefold() not in {n.casefold() for n in entity['names']},
                    f'Include the explanation of {eid} in the sentence')
            state['introduced_entities'].append(dict(info, sentence_id=key))
        else:
            require('assumed_reason' in entity, f'Introduce {eid} at first mention')
    require(not explanations, 'Unknown, repeated or absent entity introduction')
    for question in line['opens']:
        require(question not in state['open_questions'] + state['resolved_questions'],
                'Question already introduced')
        state['open_questions'].append(question)
    for question in line['resolves']:
        require(question in state['open_questions'], 'Resolve only an open question')
        state['open_questions'].remove(question)
        state['resolved_questions'].append(question)
    state['knowledge'].append(dict(sentence_id=key, subject=line['subject'],
                                   information=line['new_information']))


def render(plan, rows):
    by_paragraph = defaultdict(list)
    for row in rows:
        by_paragraph[row['paragraph_id']].append(row['sentence']['text'])
    blocks = ['# ' + plan['title']]
    for section in plan['sections']:
        if section['paragraphs'][0]['id'] not in by_paragraph:
            break
        blocks.append('## ' + section['heading'])
        for para in section['paragraphs']:
            if para['id'] not in by_paragraph:
                break
            if 'topic' in para:
                blocks.append('### ' + para['topic'])
            if para.get('before'):
                blocks.append('\n'.join(para['before']))
            blocks.append(('- ' if para.get('bullet') else '') + ' '.join(by_paragraph[para['id']]))
    return '\n\n'.join(blocks) + '\n'


def normalized(name):
    return ' '.join(name.casefold().split())


def replay(plan, register, editorial, research):
    """Derive the one active paragraph and the next permissible review from the prefix."""
    validate(register, 'sentence_register')
    validate(editorial, 'editorial_review')
    pairs = outline(plan)
    state = dict(version=1, audience=research['study']['audience'],
                 assumed_knowledge=plan['assumed_knowledge'], knowledge=[], introduced_entities=[],
                 open_questions=[research['study']['question']], resolved_questions=[])
    rows = register['accepted']
    reviews = editorial['reviews']
    cursor = digest([plan, research['basis']])
    i = j = 0
    result = dict(reader_state=state, accepted=len(rows), warnings=[], status='draft')
    authors = {normalized(plan['writer'])}
    authors.update(normalized(name) for name in research['participants'])

    def checkpoint(scope, key):
        nonlocal j, cursor
        target = dict(scope=scope, id=key, sha256=digest([cursor, scope, key]))
        if j == len(reviews):
            result['next_review'] = target
            return False
        review = reviews[j]
        require(all(review[k] == v for k, v in target.items()), f'Stale or out-of-order {scope} review {key}')
        substantive(review['by'], review['notes'])
        if scope == 'reader':
            substantive(review['retelling'], review['limits'], review['first_difficulty'], review['resolution'])
            require(normalized(review['by']) not in authors, 'Use an independent reader')
        authors.add(normalized(review['by']))
        cursor = digest([cursor, review])
        j += 1
        return True

    def walk():
        nonlocal i, cursor
        for pos, (section, para) in enumerate(pairs):
            pid = para['id']
            start = i
            while i < len(rows) and rows[i]['paragraph_id'] == pid:
                row = rows[i]
                require(row['section_id'] == section['id'] and row['id'] == f'S{i+1}' and
                        row['previous_sentence_id'] == (rows[i-1]['id'] if i else None),
                        'Broken sentence order')
                line = row['sentence']
                require(row['review']['sha256'] == digest([cursor, pid, line]),
                        f"Stale sentence {row['id']}. Reopen it before continuing.")
                substantive(row['review']['continuity'])
                teach(state, row, plan['entities'], research['findings'], research['sources'])
                cursor = digest([cursor, row])
                i += 1
            if i == start or not checkpoint('paragraph', pid):
                result.update(section_id=section['id'], paragraph=para, next_id=f'S{i+1}',
                              previous_sentence_id=rows[-1]['id'] if rows else None,
                              following_paragraph=pairs[pos+1][1] if pos+1 < len(pairs) else None)
                return
            if para is section['paragraphs'][-1] and not checkpoint('section', section['id']):
                return
        require(not state['open_questions'], 'Address remaining questions, including unresolved limits')
        require(any(r['sentence']['kind'] == 'claim' for r in rows), 'Manuscript lacks a sourced finding')
        if checkpoint('article', plan['study_id']) and checkpoint('reader', plan['study_id']):
            result['status'] = 'reviewed composition'

    walk()
    require(i == len(rows) and j == len(reviews), 'Finish the current paragraph and section in order')
    pending = register['pending']
    if pending is not None:
        require('next_id' in result, 'Complete the current review first')
        teach(deepcopy(state), dict(id=result['next_id'], sentence=pending),
              plan['entities'], research['findings'], research['sources'])
        result.pop('next_review', None)
        result.update(pending=pending, pending_sha256=digest([cursor, result['paragraph']['id'], pending]))
    candidates = rows + ([dict(id=result['next_id'], sentence=pending)] if pending else [])
    result['warnings'] = list(reading_prompts(candidates, plan['entities']))
    validate(state, 'reader_state')
    return result
