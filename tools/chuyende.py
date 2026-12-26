"""Notebook and CLI helpers for the standalone week 1–4 project."""

import argparse
import csv
from hashlib import file_digest
import json
import os
from pathlib import Path

from cdtn.prepare import DAY, SPLITS, START, VALID, prepare


SPECIALIZATION_MODELS = ('M0', 'lightgcn', 'tgn', 'mbgcn')


def make_fixture(path):
    """Write a deterministic Taobao-schema CSV with deliberate duplicates and OOV labels."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        for day in range(9):
            for user in range(1, 13):
                base = 100 + 3 * user
                events = [(base, 'pv'), (base + 1, 'fav'), (base + 2, 'cart'),
                          (base + day % 3, 'buy')]
                for j, (item, behavior) in enumerate(events):
                    writer.writerow((user, item, user % 3 + 1, behavior, START + day * DAY + j * 60))
        writer.writerows([
            (1, 103, 2, 'pv', START),  # Duplicate of the first valid event.
            (1, 999, 1, 'buy', START + 6 * DAY),  # Out-of-catalog purchase in Validation.
            (50, 103, 2, 'buy', START + 6 * DAY),  # User not in Train.
            (1, 103, 2, 'pv', START - 1),
            (1, 103, 2, 'pv', START + 9 * DAY),
            (0, 103, 2, 'pv', START),
            (1, 103, 2, 'unknown', START),
        ])
    return path


def profile():
    """Read one consistent notebook configuration from environment variables."""
    raw = os.getenv('CDTN_CSV')
    work = Path(os.getenv('CDTN_WORK', f'outputs/notebook/{"taobao" if raw else "demo"}')).resolve()
    users = int(os.getenv('CDTN_USERS', '5000' if raw else '0'))
    seeds = [int(seed) for seed in os.getenv('CDTN_SEEDS', '13,42,73' if raw else '13').split(',')]
    epochs = int(os.getenv('CDTN_EPOCHS', '5' if raw else '1'))
    if users < 0 or epochs < 1 or len(set(seeds)) != len(seeds):
        raise ValueError('CDTN_USERS, CDTN_EPOCHS or CDTN_SEEDS is invalid')
    return {
        'tag': 'Taobao' if raw else 'Dữ liệu tổng hợp',
        'work': work, 'data': work / 'prepared', 'models': work / 'models',
        'csv': Path(raw).resolve() if raw else work / 'fixture.csv',
        'synthetic': not raw, 'users': users, 'seeds': seeds, 'epochs': epochs,
        'engine': os.getenv('CDTN_ETL', 'duckdb'),
    }


def prepare_profile(settings):
    """Prepare the chosen CSV once, validating the manifest before reuse."""
    raw, data = settings['csv'], settings['data']
    if settings['synthetic'] and not raw.is_file():
        make_fixture(raw)
    if not raw.is_file():
        raise FileNotFoundError(f'CSV not found: {raw}')
    engine = settings['engine']
    if engine not in ('duckdb', 'spark'):
        raise ValueError('CDTN_ETL must be duckdb or spark')
    manifest = data / 'manifest.json'
    if not data.exists():
        prepare(raw, data, settings['users'], engine, strict=not settings['synthetic'])
    if not manifest.is_file():
        raise ValueError(f'Incomplete ETL output. Use a new CDTN_WORK: {data}')
    saved = json.loads(manifest.read_text(encoding='utf-8'))
    with raw.open('rb') as stream:
        digest = file_digest(stream, 'sha256').hexdigest()
    if ((saved['sha256'], saved['users'], saved['engine']) != (digest, settings['users'], engine)
            or any(not (data / split / 'part_0000.parquet').is_file() for split in saved['sample'])):
        raise ValueError('ETL source or options changed. Use a new CDTN_WORK.')
    return saved


def verify_fixture(settings):
    """Check duplicate counts for the small local fixture prepared with DuckDB."""
    import duckdb

    if not settings['synthetic'] or settings['users']:
        raise ValueError('Use the full synthetic fixture for this check')
    columns = ('user_id', 'item_id', 'category_id', 'behavior', 'timestamp')
    fields = ', '.join(columns)
    mismatch = 0
    with duckdb.connect() as db:
        schema = dict.fromkeys(columns, 'BIGINT')
        schema['behavior'] = 'VARCHAR'
        db.read_csv(str(settings['csv']), columns=schema, header=False, delimiter=',').create_view('raw')
        for name, (lo, hi) in SPLITS.items():
            path = settings['data'] / name / 'part_0000.parquet'
            db.read_parquet(str(path)).create_view('exported', replace=True)
            delta = db.execute(f'''
                SELECT coalesce(sum(abs(balance)), 0) FROM (
                    SELECT {fields}, sum(sign) AS balance FROM (
                        SELECT {fields}, 1 AS sign FROM raw
                        WHERE {VALID} AND timestamp >= ? AND timestamp < ?
                        UNION ALL
                        SELECT {fields}, -1 AS sign FROM exported
                    ) GROUP BY ALL
                )
            ''', [START + lo * DAY, START + hi * DAY]).fetchall()[0][0]
            mismatch += delta
    if mismatch:
        raise ValueError(f'Fixture CSV/Parquet mismatch: {mismatch}')
    result = {'multiplicity_difference': mismatch, 'profile': 'synthetic'}
    (settings['work'] / 'etl_audit.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result


def evaluate_profile(settings):
    from cdtn.run import main

    data, out = settings['data'], settings['models']
    main([str(data), str(out), '--models', *SPECIALIZATION_MODELS, '--epochs', str(settings['epochs']), '--seeds',
          *map(str, settings['seeds']), '--dim', '8' if settings['synthetic'] else '32',
          '--batch', '65536', '--test', *(['--resume'] if out.exists() else [])])
    return json.loads((out / 'summary.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('fixture', 'prepare', 'train'))
    args = parser.parse_args()
    settings = profile()
    if args.action == 'fixture':
        if not settings['synthetic']:
            parser.error('Unset CDTN_CSV before generating a fixture')
        print(make_fixture(settings['csv']))
    elif args.action == 'prepare':
        print(prepare_profile(settings)['sample'])
    else:
        print(json.dumps(evaluate_profile(settings), indent=2))
