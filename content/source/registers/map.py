MAP = [
    "WWWWWWWWWWWWWWWWWWWW",
    "W P       W        W",
    "W WWWWWWLLW  WWWW  W",
    "W      WLLW  W     W",
    "WWWW   WLLW  W  WWWW",
    "W      W     W     W",
    "W  WWWWWWWWWWWWWW  W",
    "W  W  BBBBBBBB  W  W",
    "W  W  WWWWWWWW  W  W",
    "W  W  W      W  W  W",
    "W  W  W  WW  W  W  W",
    "W        W   W     W",
    "WWWWWWWWWW   WWWW  W",
    "W               G  W",
    "WWWWWWWWWWWWWWWWWWWW",
]
import random
from collections import deque

WIDTH = 21
HEIGHT = 15

# Количество пятен и примерный размер каждого пятна
LAVA_CLUSTERS = 3
LAVA_CLUSTER_SIZE = 5

SWAMP_CLUSTERS = 3
SWAMP_CLUSTER_SIZE = 5

# Шанс открыть стену между проходами: больше значение — больше обходных путей
EXTRA_PATH_CHANCE = 0.05


def generate_map():
    grid = [["W" for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # Создаём лабиринт
    start = (1, 1)
    grid[1][1] = " "

    stack = [start]
    visited = {start}
    directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]

    while stack:
        x, y = stack[-1]
        neighbors = []

        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            if (
                1 <= nx < WIDTH - 1
                and 1 <= ny < HEIGHT - 1
                and (nx, ny) not in visited
            ):
                neighbors.append((nx, ny, dx, dy))

        if neighbors:
            nx, ny, dx, dy = random.choice(neighbors)

            # Открываем проход к соседней клетке
            grid[y + dy // 2][x + dx // 2] = " "
            grid[ny][nx] = " "

            visited.add((nx, ny))
            stack.append((nx, ny))
        else:
            stack.pop()

    # Открываем часть стен, чтобы добавить петли и обходные пути
    for y in range(1, HEIGHT - 1):
        for x in range(1, WIDTH - 1):
            if grid[y][x] != "W":
                continue

            # Стена между проходами сверху и снизу
            if (
                y % 2 == 0
                and grid[y - 1][x] != "W"
                and grid[y + 1][x] != "W"
                and random.random() < EXTRA_PATH_CHANCE
            ):
                grid[y][x] = " "

            # Стена между проходами слева и справа
            elif (
                x % 2 == 0
                and grid[y][x - 1] != "W"
                and grid[y][x + 1] != "W"
                and random.random() < EXTRA_PATH_CHANCE
            ):
                grid[y][x] = " "

    goal = (WIDTH - 2, HEIGHT - 2)
    grid[start[1]][start[0]] = "P"
    grid[goal[1]][goal[0]] = "G"

    # Находим маршрут от старта до финиша
    queue = deque([start])
    previous = {start: None}

    while queue:
        x, y = queue.popleft()

        if (x, y) == goal:
            break

        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy

            if (
                0 <= nx < WIDTH
                and 0 <= ny < HEIGHT
                and grid[ny][nx] != "W"
                and (nx, ny) not in previous
            ):
                previous[(nx, ny)] = (x, y)
                queue.append((nx, ny))

    # Не размещаем опасности на маршруте от P до G
    safe_path = set()
    point = goal

    while point is not None:
        safe_path.add(point)
        point = previous.get(point)

    def add_clusters(tile, cluster_count, cluster_size):
        if tile == "B":
            available = {
                        (x, y)
                        for y in range(1, HEIGHT - 1)
                        for x in range(1, WIDTH - 1)
                        if grid[y][x] == " " and (x, y) in safe_path
                    }
        else:
            available = {
                (x, y)
                for y in range(1, HEIGHT - 1)
                for x in range(1, WIDTH - 1)
                if grid[y][x] == " " and (x, y) not in safe_path
            }

        for _ in range(cluster_count):
            if not available:
                break

            cluster = {random.choice(tuple(available))}
            frontier = set(cluster)

            for _ in range(cluster_size - 1):
                neighbors = {
                    (nx, ny)
                    for x, y in frontier
                    for nx, ny in (
                        (x + 1, y),
                        (x - 1, y),
                        (x, y + 1),
                        (x, y - 1),
                    )
                    if (nx, ny) in available and (nx, ny) not in cluster
                }

                if not neighbors:
                    break

                new_cell = random.choice(tuple(neighbors))
                cluster.add(new_cell)
                frontier = {new_cell}

            for x, y in cluster:
                grid[y][x] = tile
                available.discard((x, y))

    add_clusters("L", LAVA_CLUSTERS, LAVA_CLUSTER_SIZE)
    add_clusters("B", SWAMP_CLUSTERS, SWAMP_CLUSTER_SIZE)

    return ["".join(row) for row in grid]


MAP = generate_map()
