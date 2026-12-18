"""Run python3 challenge.py. The first answer key trusts Gemma. Can you fix it?"""
import json
from pathlib import Path


def choose(routes, offline, prediction):
    # TODO Replace this line. Ignore offline routes, add the two delays,
    # then return the fastest name. Return 'None' if no route is open.
    return prediction


if __name__ == '__main__':
    errors = 0
    for i, expected in enumerate(['River', 'Hill', 'Park', 'None', 'Park']):
        data = json.loads((Path(__file__).parent / 'recordings' / f'E2B-{i % 3}.json').read_text(encoding="utf-8"))
        routes = data['board']['call']['arguments']['routes']
        quiz = data['quiz']['call']['arguments']
        closed = quiz['offline']
        if i == 3:
            closed = [r['name'] for r in routes]
        if i == 4:
            routes[2]['left_ms'], routes[2]['right_ms'] = 1, 1
        answer = choose(routes, closed, quiz['fastest'])
        errors += answer != expected
        print('PASS' if answer == expected else 'FAIL', i + 1, answer, 'expected', expected)
    print(5-errors, 'of 5 passed')
    raise SystemExit(int(errors > 0))
