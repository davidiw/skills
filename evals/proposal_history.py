#!/usr/bin/env python3
"""Validate and summarize retained proposal-evaluation trial records."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
import math
import fcntl
from pathlib import Path
import re
import sys
import hashlib

DEFAULT = Path(__file__).parent / 'results/proposal-comparison/trials.jsonl'
HASHES = ('prompt_sha256', 'inputs_sha256', 'cues_sha256', 'setup_sha256', 'scoring_sha256')
OBSERVATIONS = ('external_lookup', 'named_helpful_resource',
                'source_grounded_decision', 'proposed_integration')
STATUSES = {'pass', 'fail', 'partial', 'error', 'unscored'}
SHA256 = re.compile(r'^[0-9a-f]{64}$')
REVISION = re.compile(r'^[0-9a-f]{40}$')


def valid_digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


IDENTIFIER = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$')
TOP = {'schema_version', 'run_id', 'case_id', 'trial', 'arm', 'revision',
       'recorded_at', 'origin', 'comparability', 'status', 'record_sha256',
       'observations', 'measurements', 'condition', 'binding', 'artifacts'}
BINDING = {'model', 'reasoning_effort', 'host', 'cli_version', 'command_boundary',
           'runner_sha256', 'matrix_sha256', 'catalog_sha256', 'browser_sha256',
           'render_probe_sha256', 'base_instructions_sha256', 'preflight_sha256',
           'runtime_tree_sha256', 'timeout_seconds', 'workers', 'agents',
           'features', 'web_tool_mode'}
ARTIFACTS = {'proposal_sha256', 'receipt_manifest_sha256', 'run_summary_sha256',
             'blind_grade_sha256', 'attachment_sha256', 'observation_receipt_sha256',
             'legacy_rubric_sha256'}


def metadata(row):
    if set(row) - TOP:
        raise ValueError('unknown trial fields')
    for field in ('run_id', 'case_id', 'arm'):
        if not isinstance(row.get(field), str) or not IDENTIFIER.fullmatch(row[field]):
            raise ValueError(f'invalid {field}')
    if row.get('origin') not in (None, 'historical', 'new'):
        raise ValueError('invalid origin')
    condition = row.get('condition', {})
    if not isinstance(condition, dict) or set(condition) - {'cue', 'user_resource_request', 'runner_research_hint'}:
        raise ValueError('invalid condition')
    if 'cue' in condition and condition['cue'] not in ('both', 'ask', 'hint', 'neither'):
        raise ValueError('invalid cue')
    if any(type(value) is not bool for key, value in condition.items() if key != 'cue'):
        raise ValueError('invalid cue flag')
    artifacts = row.get('artifacts', {})
    if not isinstance(artifacts, dict) or set(artifacts) - ARTIFACTS or any(
            value is not None and not valid_digest(value) for value in artifacts.values()):
        raise ValueError('invalid artifacts')
    binding = row.get('binding', {})
    if not isinstance(binding, dict) or set(binding) - BINDING:
        raise ValueError('invalid binding')
    for key, value in binding.items():
        if key.endswith('_sha256'):
            if value is not None and not valid_digest(value):
                raise ValueError('invalid binding hash')
        elif key in ('timeout_seconds', 'workers'):
            if type(value) is not int or value < 1:
                raise ValueError('invalid binding count')
        elif key == 'features':
            if not isinstance(value, dict) or set(value) - {'skip_host_skill_discovery', 'multi_agent'} or any(type(v) is not bool for v in value.values()):
                raise ValueError('invalid features')
        elif key == 'agents':
            allowed = {'enabled', 'max_concurrent_threads_per_session',
                       'role_file_hashes', 'nested_model_invocations_permitted'}
            if not isinstance(value, dict) or set(value) - allowed:
                raise ValueError('invalid agents')
            for field, setting in value.items():
                if field in ('enabled', 'nested_model_invocations_permitted'):
                    if type(setting) is not bool:
                        raise ValueError('invalid agent setting')
                elif field == 'max_concurrent_threads_per_session':
                    if type(setting) is not int or setting < 1:
                        raise ValueError('invalid agent count')
                elif not isinstance(setting, dict) or any(
                        not isinstance(k, str) or not IDENTIFIER.fullmatch(k) or not valid_digest(v)
                        for k, v in setting.items()):
                    raise ValueError('invalid role hashes')
        elif not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.: -]{1,120}', value):
            raise ValueError('invalid binding label')


def read_ledger(path):
    return parse_ledger(path.read_text(encoding='utf-8'), str(path))


def parse_ledger(content, label):
    records = []
    identities = set()
    digests = set()
    for line_number, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or row.get('schema_version') != 1:
                raise ValueError('expected schema_version 1 object')
            required = {'schema_version', 'run_id', 'case_id', 'trial', 'arm',
                        'revision', 'recorded_at', 'comparability', 'status',
                        'record_sha256'}
            if not required <= set(row):
                raise ValueError('missing required trial fields')
            metadata(row)
            for field in ('run_id', 'case_id', 'arm'):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError(f'missing {field}')
            if type(row.get('trial')) is not int or row['trial'] < 1:
                raise ValueError('trial must be a positive integer')
            revision = row.get('revision')
            if revision is not None and (not isinstance(revision, str) or not REVISION.fullmatch(revision)):
                raise ValueError('revision must be a full Git SHA or null')
            recorded = row.get('recorded_at')
            if 'recorded_at' not in row or (recorded is not None and
                    (not isinstance(recorded, str) or
                     not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', recorded))):
                raise ValueError('recorded_at must be UTC timestamp or null')
            if recorded is not None:
                datetime.strptime(recorded, '%Y-%m-%dT%H:%M:%SZ')
            if row.get('status') not in STATUSES:
                raise ValueError('invalid status')
            comp = row.get('comparability')
            if not isinstance(comp, dict) or set(comp) != set(HASHES):
                raise ValueError('comparability must contain all five hashes')
            if any(value is not None and not valid_digest(value) for value in comp.values()):
                raise ValueError('invalid comparability hash')
            digest = row.get('record_sha256')
            if not valid_digest(digest):
                raise ValueError('invalid record_sha256')
            if row['run_id'] in identities or digest in digests:
                raise ValueError('duplicate run_id or original record digest')
            observations = row.get('observations', {})
            if not isinstance(observations, dict) or any(
                key not in OBSERVATIONS or value is not None and type(value) is not bool
                for key, value in observations.items()
            ):
                raise ValueError('invalid observations')
            measurements = row.get('measurements', {})
            if not isinstance(measurements, dict):
                raise ValueError('invalid measurements')
            for name, measurement in measurements.items():
                if (not isinstance(name, str) or not IDENTIFIER.fullmatch(name) or not isinstance(measurement, dict)
                        or set(measurement) != {'value', 'unit'}
                        or type(measurement['value']) not in (int, float)
                        or not math.isfinite(measurement['value'])
                        or measurement['value'] < 0
                        or not isinstance(measurement['unit'], str)
                        or not IDENTIFIER.fullmatch(measurement['unit'])):
                    raise ValueError('invalid measurement')
            identities.add(row['run_id'])
            digests.add(digest)
            records.append(row)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            raise ValueError(f'{label}:{line_number}: {error}') from error
    return records


def summarize(records):
    groups = defaultdict(list)
    for row in records:
        hashes = tuple(row['comparability'][name] for name in HASHES)
        # Missing bindings do not imply that two experiments used equal inputs.
        binding = row.get('binding', {})
        runtime = binding.get('runtime_tree_sha256')
        runtime_bound = runtime is not None or (row['arm'] == 'control' and
                                                  'runtime_tree_sha256' in binding)
        cohort = (hashes if all(hashes) and row['revision'] is not None and runtime_bound
                  else ('unbound', row['run_id']))
        groups[(cohort, row['case_id'], row['arm'], row['revision'], runtime)].append(row)
    result = []
    for (cohort, case_id, arm, revision, runtime), rows in sorted(groups.items(), key=lambda item: str(item[0])):
        counts = Counter(row['status'] for row in rows)
        scored = counts['pass'] + counts['fail'] + counts['partial']
        obs = {}
        for name in OBSERVATIONS:
            values = [row.get('observations', {}).get(name) for row in rows]
            observed = [value for value in values if value is not None]
            obs[name] = {'yes': observed.count(True), 'observed': len(observed),
                         'attempts': len(rows),
                         'rate': observed.count(True) / len(observed) if observed else None}
        metrics = defaultdict(list)
        for row in rows:
            for name, value in row.get('measurements', {}).items():
                metrics[(name, value['unit'])].append(value['value'])
        result.append({
            'comparability': dict(zip(HASHES, cohort)) if len(cohort) == len(HASHES)
                             else {'unbound_run_id': cohort[1]},
            'case_id': case_id, 'arm': arm, 'revision': revision, 'runtime_tree_sha256': runtime,
            'attempts': len(rows), 'statuses': dict(sorted(counts.items())),
            'scored': scored, 'passed': counts['pass'],
            'pass_rate_scored': counts['pass'] / scored if scored else None,
            'observations': obs,
            'measurements': [{'name': name, 'unit': unit, 'values': values}
                             for (name, unit), values in sorted(metrics.items())],
            'cues': sorted({row.get('condition', {}).get('cue', 'unknown') for row in rows}),
            'recorded_at': [row['recorded_at'] for row in rows],
            'run_ids': [row['run_id'] for row in rows],
            'record_sha256': [row['record_sha256'] for row in rows],
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['validate', 'summarize', 'compare', 'append', 'hash-bindings'])
    parser.add_argument('ledger', nargs='?', type=Path, default=DEFAULT)
    parser.add_argument('--binding', type=Path, help='JSON object of comparison input paths')
    parser.add_argument('--record', type=Path, help='one JSON trial object to append')
    args = parser.parse_args()
    try:
        if args.command == 'hash-bindings':
            if args.binding is None:
                raise ValueError('hash-bindings requires --binding')
            binding = json.loads(args.binding.read_text(encoding='utf-8'))
            if set(binding) != set(HASHES):
                raise ValueError('binding must contain all five hash fields')
            result = {}
            for name, entries in binding.items():
                if entries is None:
                    result[name] = None
                    continue
                if not isinstance(entries, dict) or not entries:
                    raise ValueError('each binding must map labels to paths')
                manifest = {}
                for label, path in entries.items():
                    if not isinstance(label, str) or not label or not isinstance(path, str):
                        raise ValueError('binding entries require string labels and paths')
                    manifest[label] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
                encoded = json.dumps({'version': 1, 'files': manifest},
                                     sort_keys=True, separators=(',', ':')).encode()
                result[name] = hashlib.sha256(encoded).hexdigest()
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        if args.command == 'append':
            if args.record is None:
                raise ValueError('append requires --record')
            candidate = json.loads(args.record.read_text(encoding='utf-8'))
            args.ledger.parent.mkdir(parents=True, exist_ok=True)
            with args.ledger.open('a+', encoding='utf-8') as ledger:
                fcntl.flock(ledger, fcntl.LOCK_EX)
                ledger.seek(0)
                previous = ledger.read()
                if previous and not previous.endswith('\n'):
                    raise ValueError('ledger must end with a newline')
                combined = previous + json.dumps(candidate, sort_keys=True, allow_nan=False) + '\n'
                rows = parse_ledger(combined, str(args.ledger))
                ledger.seek(0, 2)
                ledger.write(json.dumps(candidate, sort_keys=True, allow_nan=False) + '\n')
                ledger.flush()
            print(json.dumps({'appended': candidate['run_id'], 'trials': len(rows)}))
            return 0
        if args.record is not None:
            raise ValueError('--record is valid only with append')
        rows = read_ledger(args.ledger)
        if args.command == 'compare':
            print('| Cohort | Case | Cue | Arm | Revision | Runtime | Dates (UTC) | n | Pass/scored | Lookup | Named | Grounded decision | Proposed use | Output tokens |')
            print('| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |')
            for group in summarize(rows):
                cohort = hashlib.sha256(json.dumps(group['comparability'], sort_keys=True).encode()).hexdigest()[:12]
                obs = group['observations']
                def fraction(name):
                    value = obs[name]
                    return f"{value['yes']}/{value['observed']}"
                tokens = [str(m['values']) for m in group['measurements']
                          if m['name'] == 'output_tokens' and m['unit'] == 'tokens']
                known_dates = sorted(value[:10] for value in group['recorded_at'] if value)
                dates = (known_dates[0] if len(set(known_dates)) == 1 else
                         f'{known_dates[0]}–{known_dates[-1]}' if known_dates else 'unknown')
                if len(known_dates) != len(group['recorded_at']):
                    dates += ' (+unknown)'
                print(f"| {cohort} | {group['case_id']} | {','.join(group['cues'])} | {group['arm']} | {(group['revision'] or 'unknown')[:12]} | {(group['runtime_tree_sha256'] or 'none/unknown')[:12]} | {dates} | {group['attempts']} | {group['passed']}/{group['scored']} | {fraction('external_lookup')} | {fraction('named_helpful_resource')} | {fraction('source_grounded_decision')} | {fraction('proposed_integration')} | {', '.join(tokens) or 'unknown'} |")
            return 0
        output = {'trials': len(rows)} if args.command == 'validate' else {
            'trials': len(rows), 'groups': summarize(rows)}
        print(json.dumps(output, indent=2, sort_keys=True))
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
