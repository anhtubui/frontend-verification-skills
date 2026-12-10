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
    mode = suite.get('mode', 'full')
    require(mode in {'full', 'lite'}, 'Invalid mode')
    sources=unique(suite['sources'],'id'); specs=unique(suite['specifications'],'id'); cases=unique(suite['cases'],'id')
    for s in suite['specifications']: require(s['source_id'] in sources,'Unknown source')
    for c in suite['cases']:
        require(c['spec_ids'] and set(c['spec_ids'])<=specs,'Unknown/missing specification')
        require(c['origin'] in {'explicit','derived','inferred'},'Invalid origin')
        require(c['priority'] in {'P0','P1','P2'},'Invalid priority')
        require(c['acceptance'] in {'required','advisory'},'Invalid acceptance')
        for key in ('title','category','state','steps','expected','method','evidence_required'): require(bool(c[key]),f'Missing {key}')
        require(isinstance(c['preconditions'],list) and isinstance(c['blocked_by'],list),'Invalid lists')
    if mode == 'lite':
        for source in suite['sources']:
            require(bool(source['locator']) and bool(source['status']) and bool(source['revision']), 'Missing lite source provenance')
        for spec in suite['specifications']:
            require(bool(spec['locator']) and bool(spec['status']) and bool(spec['expectation']), 'Missing lite specification traceability')
            if spec['id'].startswith('DES-'):
                require('viewport' in spec and bool(spec['state']), 'Missing lite design viewport/state')
        issues = unique(suite['issues'], 'id')
        for issue in suite['issues']:
            require(bool(issue['locator']) and issue['status'] in {'open', 'resolved'}, 'Invalid lite issue')
        require(isinstance(suite['scope_limitations'], list), 'Invalid scope limitations')
        gaps = unique(suite['coverage_gaps'], 'spec_id')
        require(gaps <= specs, 'Unknown coverage gap specification')
        for gap in suite['coverage_gaps']:
            require(gap['status'] in {'partial', 'unmapped', 'blocked', 'excluded'} and bool(gap['reason']), 'Invalid coverage gap')
        mapped = set()
        for case in suite['cases']:
            mapped.update(case['spec_ids'])
            require(set(case['blocked_by']) <= issues, 'Unknown blocking issue')
        require(specs - mapped <= gaps, 'Missing coverage gap for unmapped specification')
    if results is not None:
        require(results['schema_version']==1 and results['suite_id']==suite['suite_id'] and results['suite_revision']==suite['revision'],'Suite mismatch')
        require(unique(results['results'],'case_id')==cases,'Result IDs do not match suite')
        for r in results['results']:
            require(r['status'] in {'PASS','FAIL','BLOCKED','NOT_RUN','SKIPPED'},'Invalid status')
            require(bool(r['actual']),'Missing observation')
            if r['status'] in {'PASS','FAIL'}: require(bool(r['evidence']),'Missing evidence')
def main():
    for p in (ROOT/'skills').glob('*/SKILL.md'):
        body=p.read_text(); require(body.startswith('---\n'),'Missing frontmatter')
        head=body.split('---',2)[1]; require(f'name: {p.parent.name}\n' in head,'Name mismatch')
        require(bool(re.search(r'^description: .+',head,re.M)),'Missing description')
        for ref in re.findall(r'`(references/[^`]+)`',body): require((p.parent/ref).is_file(),f'Missing {ref}')
    if len(sys.argv)>1:
        try:
            suite = json.loads(Path(sys.argv[1]).read_text())
            results = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None
            validate(suite, results)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f'Structural check failed: {exc}', file=sys.stderr)
            return 1
    print('Structural checks passed')
    return 0

if __name__ == '__main__':
    sys.exit(main())
