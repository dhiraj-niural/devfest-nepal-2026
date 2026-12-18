"""Our app owns validation, the clock and the answer key."""
BOARD = [('River', 8, 4), ('Hill', 3, 6), ('Park', 7, 9)]
UPDATES = [{'Hill'}, set(), {'River','Hill'}]


def winner(routes, offline, prediction):
    """Fastest open route. An empty network has no winner."""
    available = [r for r in routes
                 if r['name'] not in offline]
    if not available:
        return 'None'
    def delay(row):
        return row['left_ms'] + row['right_ms']
    first = min(available, key=delay)
    return first['name']


def evaluate(trace, note, choose=winner):
    board, quiz = trace['board']['call'], trace['quiz']['call']
    if board['name'] != 'read_routes' or quiz['name'] != 'build_quiz':
        raise ValueError("Unexpected tool. Nothing executed.")
    routes = board['arguments']['routes']
    args = quiz['arguments']
    if (not isinstance(routes, list) or len(routes) != 3 or
        any(type(row[k]) is not int for row in routes for k in ('left_ms', 'right_ms')) or
        [(r['name'], r['left_ms'], r['right_ms']) for r in routes] != BOARD):
        raise ValueError("The model misread this board. Check the rows before running the race.")
    closed, guess = args['offline'], args['fastest']
    names = {row['name'] for row in routes}
    if (not isinstance(closed, list) or not all(isinstance(x, str) for x in closed)
            or len(set(closed)) != len(closed) or not set(closed) <= names
            or guess not in names | {'None'}):
        raise ValueError("Invalid quiz arguments. No race started.")
    # These known fixture checks never enter the model prompt.
    if note is not None and set(closed) != UPDATES[note]:
        raise ValueError("The parsed closures disagree with the recorded update. Try Replay.")
    return dict(trace=trace, answer=choose(routes, closed, guess),
                actual=winner(routes, closed, guess))
