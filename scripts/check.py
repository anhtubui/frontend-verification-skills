#!/usr/bin/env python3
"""Structural smoke checks; not an official Agent Skills validator."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def require(condition, message):
    if not condition: raise ValueError(message)
def unique(rows, key):
    ids = [r[key] for r in rows]
    require(all(isinstance(i,str) and i for i in ids), f'Invalid {key}')
    require(len(ids)==len(set(ids)), f'Duplicate {key}')
    return set(ids)
def validate(suite, results=None):
    require(suite['schema_version']==1,'Unsupported schema')
    sources=unique(suite['sources'],'id'); specs=unique(suite['specifications'],'id'); cases=unique(suite['cases'],'id')
    for s in suite['specifications']: require(s['source_id'] in sources,'Unknown source')
    for c in suite['cases']:
        require(c['spec_ids'] and set(c['spec_ids'])<=specs,'Unknown/missing specification')
        require(c['origin'] in {'explicit','derived','inferred'},'Invalid origin')
        require(c['priority'] in {'P0','P1','P2'},'Invalid priority')
        require(c['acceptance'] in {'required','advisory'},'Invalid acceptance')
        for key in ('title','category','state','steps','expected','method','evidence_required'): require(bool(c[key]),f'Missing {key}')
        require(isinstance(c['preconditions'],list) and isinstance(c['blocked_by'],list),'Invalid lists')
    if results is not None:
        require(results['schema_version']==1 and results['suite_id']==suite['suite_id'] and results['suite_revision']==suite['revision'],'Suite mismatch')
        require(unique(results['results'],'case_id')==cases,'Result IDs do not match suite')
        for r in results['results']:
            require(r['status'] in {'PASS','FAIL','BLOCKED','NOT_RUN','SKIPPED'},'Invalid status')
            require(bool(r['actual']),'Missing observation')
            if r['status'] in {'PASS','FAIL'}: require(bool(r['evidence']),'Missing evidence')
for p in (ROOT/'skills').glob('*/SKILL.md'):
    body=p.read_text(); require(body.startswith('---\n'),'Missing frontmatter')
    head=body.split('---',2)[1]; require(f'name: {p.parent.name}\n' in head,'Name mismatch')
    require(bool(re.search(r'^description: .+',head,re.M)),'Missing description')
    for ref in re.findall(r'`(references/[^`]+)`',body): require((p.parent/ref).is_file(),f'Missing {ref}')
if len(sys.argv)>1:
    validate(json.loads(Path(sys.argv[1]).read_text()), json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None)
print('Structural checks passed')
