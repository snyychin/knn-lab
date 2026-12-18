import json
from math import hypot, isfinite

DATA_FILE = "data.json"


def read_point(prompt):
    """Ввод пары вещественных координат."""
    print(prompt)
    while True:
        try:
            x = float(input('Введите координату x: '))
            y = float(input('Введите координату y: '))
            if not (isfinite(x) and isfinite(y)):
                raise ValueError
            return x, y
        except ValueError:
            print('Введите два конечных числа.')


def collect_points():
    """Сбор выборки: минимум две метки и три точки на каждую."""
    data = {}
    while True:
        point = read_point('Введите обучающую точку.')
        label = input('Метка класса: ').strip()
        while not label:
            label = input('Метка не должна быть пустой: ').strip()
        data.setdefault(label, []).append(point)
        if input('Добавить ещё точку? (y/n): ').strip().lower() == 'y':
            continue
        if len(data) >= 2 and all(len(p) >= 3 for p in data.values()):
            return data
        print('Нужно не менее двух меток и трёх точек на каждую.')


def read_k(total):
    """Ввод целого k в допустимом диапазоне."""
    while True:
        try:
            k = int(input(f'Количество соседей k (1..{total}): '))
            if 1 <= k <= total:
                return k
        except ValueError:
            pass
        print('Некорректное k, повторите ввод.')


def distance(p1, p2):
    """Евклидово расстояние."""
    return hypot(p1[0] - p2[0], p1[1] - p2[1])


def ranked_points(data, point):
    """Все точки с расстоянием и меткой, по возрастанию расстояния."""
    return sorted(((distance(p, point), label, p)
                   for label, points in data.items() for p in points),
                  key=lambda item: (item[0], item[1], item[2]))


def neighbours(data, point, k):
    """Первые k пар (расстояние, метка)."""
    if type(k) is not int or not 1 <= k <= sum(map(len, data.values())):
        raise ValueError('Некорректное k')
    return [(d, label) for d, label, _ in ranked_points(data, point)[:k]]


def vote(items):
    """При равенстве голосов выбирается ближайшая из лидирующих меток."""
    votes = {}
    for _, label in items:
        votes[label] = votes.get(label, 0) + 1
    best = max(votes.values())
    winner = next(label for _, label in items if votes[label] == best)
    return winner, votes


def predict(data, point, k):
    """Предсказанная метка."""
    return vote(neighbours(data, point, k))[0]


def save_data(data, path):
    """Сохраняет выборку в JSON."""
    with open(path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False)


def load_data(path):
    """Загружает корректную выборку или возвращает None."""
    try:
        with open(path, encoding='utf-8') as file:
            raw = json.load(file)
        if not isinstance(raw, dict) or len(raw) < 2:
            return None
        data = {}
        for label, points in raw.items():
            if not label.strip() or not isinstance(points, list) or len(points) < 3:
                return None
            if any(not isinstance(p, list) or len(p) != 2 or
                   any(type(v) not in (int, float) or not isfinite(v) for v in p)
                   for p in points):
                return None
            data[label] = [tuple(p) for p in points]
        return data
    except (OSError, ValueError, TypeError, OverflowError):
        return None


def centers(data):
    """Средние координаты точек каждой метки."""
    return {label: (sum(p[0] for p in points) / len(points),
                    sum(p[1] for p in points) / len(points))
            for label, points in data.items()}


def main():
    """Диалог и классификация."""
    data = load_data(DATA_FILE)
    if data is not None:
        total = sum(map(len, data.values()))
        if input(f'Найдена сохранённая выборка ({total} точек). Использовать? (y/n): ').strip().lower() != 'y':
            data = None
    if data is None:
        data = collect_points()
        save_data(data, DATA_FILE)
    total = sum(map(len, data.values()))
    print(f'Введено {total} точек, метки классов: {", ".join(sorted(set(data)))}')
    for label, (x, y) in centers(data).items():
        print(f"Центр {label}: ({x:.2f}, {y:.2f})")
    point = read_point('Введите координаты точки неизвестного класса.')
    k = read_k(total)
    print(f'Ближайшие соседи точки {point}:')
    for d, label, p in ranked_points(data, point)[:k]:
        print(f'  {p} расстояние {d:.2f} метка {label}')
    _, votes = vote(neighbours(data, point, k))
    print('Голоса:', ', '.join(f'{label} — {n}' for label, n in votes.items()))
    print('Предсказанная метка класса:', predict(data, point, k))


if __name__ == '__main__':
    main()
