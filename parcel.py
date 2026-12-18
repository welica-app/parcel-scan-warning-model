"""Fit and compare a warning rule using the supplied fictional parcel records."""

import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

DATA = Path(__file__).resolve().parent / 'data'
FEATURES = ('parcel_id', 'scan_gap_min', 'observed_at_min')
OUTCOMES = ('parcel_id', 'missed_loading_window')


@dataclass(frozen=True)
class Parcel:
    parcel_id: str
    scan_gap_min: int
    observed_at_min: int


def whole(value):
    if not isinstance(value, str) or re.fullmatch(r'[+-]?[0-9]+', value.strip()) is None:
        raise ValueError('Expected a whole number')
    return int(value)


def validate_input(row):
    raw_id = row.get('parcel_id')
    if not isinstance(raw_id, str) or not raw_id.strip():
        raise ValueError('Missing parcel ID')
    gap = whole(row.get('scan_gap_min'))
    observed = whole(row.get('observed_at_min'))
    if gap < 0:
        raise ValueError('Scan gap cannot be negative')
    # TODO: Enforce the review-time boundary here.
    return Parcel(raw_id.strip(), gap, observed)


def csv_rows(path, columns):
    with path.open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(columns):
            raise ValueError(f'{path.name}: unexpected columns')
        for row in reader:
            if None in row:
                raise ValueError(f'{path.name}: unexpected cells on line {reader.line_num}')
            yield row


def index_rows(items):
    indexed = {}
    for parcel_id, value in items:
        if parcel_id in indexed:
            raise ValueError(f'Duplicate parcel ID: {parcel_id}')
        indexed[parcel_id] = value
    return indexed


def labels(rows):
    for row in rows:
        parcel_id = (row.get('parcel_id') or '').strip()
        value = row.get('missed_loading_window')
        if not parcel_id or value not in ('0', '1'):
            raise ValueError('An outcome needs a parcel ID and a 0 or 1')
        yield parcel_id, int(value)


def paths(split):
    return DATA / f'{split}_inputs.csv', DATA / f'{split}_outcomes.csv'


def load_split(split, rules):
    inputs_file, outcomes_file = paths(split)
    parcels = map(validate_input, csv_rows(inputs_file, FEATURES))
    inputs = index_rows((p.parcel_id, p) for p in parcels)
    outcomes = index_rows(labels(csv_rows(outcomes_file, OUTCOMES)))
    expected = set(rules['splits'][split])
    if set(inputs) != expected or set(outcomes) != expected:
        raise ValueError(f'{split}: input and outcome IDs must match the fixed split')
    return [(inputs[parcel_id], outcomes[parcel_id]) for parcel_id in sorted(expected)]


def evaluate(samples, threshold, costs):
    counts = dict(tp=0, fp=0, tn=0, fn=0)
    predictions = []
    for parcel, missed in samples:
        warning = int(parcel.scan_gap_min >= threshold)
        if warning:
            bucket = 'tp' if missed else 'fp'
        else:
            bucket = 'fn' if missed else 'tn'
        counts[bucket] += 1
        predictions.append({'parcel_id': parcel.parcel_id, 'warning': warning,
                            'missed_loading_window': missed})
    counts['cost'] = costs['fn'] * counts['fn'] + costs['fp'] * counts['fp']
    return counts, predictions


def select_threshold(training, candidates, costs):
    """Choose one candidate using the specified training cost and tie rules."""
    # TODO: Use evaluate() on training rows and apply both tie rules.
    raise NotImplementedError('Complete select_threshold before fitting the model')


def dump(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def profile(rules):
    rows = load_split('train', rules)
    preview, _ = evaluate(rows, rules['deskThreshold'], rules['costs'])
    cases = {parcel.parcel_id: int(parcel.scan_gap_min >= rules['deskThreshold'])
             for parcel, _ in rows if parcel.parcel_id in rules['previewCases']}
    print(json.dumps({'validTrainingRows': len(rows),
                      'positives': preview['tp'] + preview['fn'],
                      'deskPreview': cases}, indent=2))


def digest_training():
    return {path.name: sha256(path.read_bytes()).hexdigest() for path in paths('train')}


def fit(rules):
    training = load_split('train', rules)
    threshold = select_threshold(training, rules['candidates'], rules['costs'])
    if type(threshold) is not int or threshold not in rules['candidates']:
        raise ValueError('Select one of the named threshold candidates')
    model = {'threshold': threshold, 'trainingSourceSha256': digest_training()}
    dump(Path('model.json'), model)
    print(json.dumps(model, indent=2))


def compare(rules):
    model = json.loads(Path('model.json').read_text(encoding='utf-8'))
    if model['threshold'] not in rules['candidates']:
        raise ValueError('Saved model has an invalid threshold')
    held_out = load_split('holdout', rules)
    desk_counts, desk_predictions = evaluate(held_out, rules['deskThreshold'], rules['costs'])
    model_counts, model_predictions = evaluate(held_out, model['threshold'], rules['costs'])
    result = {'model': model, 'parcelsCompared': len(held_out),
              'desk': {'threshold': rules['deskThreshold'], 'counts': desk_counts,
                       'predictions': desk_predictions},
              'learned': {'threshold': model['threshold'], 'counts': model_counts,
                          'predictions': model_predictions}}
    dump(Path('comparison.json'), result)
    print(json.dumps({'parcelsCompared': len(held_out), 'desk': desk_counts,
                      'learned': model_counts}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('profile', 'fit', 'compare'))
    args = parser.parse_args()
    rules = json.loads((DATA / 'rules.json').read_text(encoding='utf-8'))
    action = {'profile': profile, 'fit': fit, 'compare': compare}[args.action]
    try:
        action(rules)
    except (OSError, ValueError, NotImplementedError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
