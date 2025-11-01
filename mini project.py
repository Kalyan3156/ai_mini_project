
import pygame
import random
import heapq
from collections import deque
CELL_SIZE = 20            
GRID_COLS = 31            
GRID_ROWS = 21            
SCREEN_W = CELL_SIZE * GRID_COLS
SCREEN_H = CELL_SIZE * GRID_ROWS
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WALL_COLOR = (20, 20, 20)
PATH_COLOR = (200, 200, 200)
PLAYER_COLOR = (50, 200, 50)
GOAL_COLOR = (200, 50, 50)
VISITED_COLOR = (170, 170, 255)
SOLUTION_COLOR = (255, 200, 50)
def make_empty_grid(cols, rows):
    """Return a grid initialized with walls (1) everywhere."""
    return [[1 for _ in range(cols)] for _ in range(rows)]
def in_bounds(c, r, cols, rows):
    return 0 <= c < cols and 0 <= r < rows
def carve_maze(cols, rows):
    grid = make_empty_grid(cols, rows)
    start_c, start_r = 1, 1
    grid[start_r][start_c] = 0
    stack = [(start_c, start_r)]
    directions = [(2, 0), (-2, 0), (0, 2), (0, -2)]
    while stack:
        c, r = stack[-1]
        neighbors = []
        for dc, dr in directions:
            nc, nr = c + dc, r + dr
            midc, midr = c + dc // 2, r + dr // 2
            if in_bounds(nc, nr, cols, rows) and grid[nr][nc] == 1:
                neighbors.append((nc, nr, midc, midr))
        if neighbors:
            nc, nr, midc, midr = random.choice(neighbors)
            grid[midr][midc] = 0
            grid[nr][nc] = 0
            stack.append((nc, nr))
        else:
            stack.pop()
    return grid
def neighbors_of(grid, node):
    cols = len(grid[0])
    rows = len(grid)
    c, r = node
    for dc, dr in [(1,0),(-1,0),(0,1),(0,-1)]:
        nc, nr = c + dc, r + dr
        if 0 <= nc < cols and 0 <= nr < rows and grid[nr][nc] == 0:
            yield (nc, nr)
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
def a_star(grid, start, goal):
    cols = len(grid[0])
    rows = len(grid)
    open_set = []
    heapq.heappush(open_set, (0 + heuristic(start, goal), 0, start))
    came_from = {}
    gscore = {start: 0}
    visited = set()
    while open_set:
        _, g, current = heapq.heappop(open_set)
        if current == goal:
            # reconstruct
            path = []
            cur = goal
            while cur != start:
                path.append(cur)
                cur = came_from[cur]
            path.append(start)
            path.reverse()
            return path, visited
        visited.add(current)
        for nbr in neighbors_of(grid, current):
            tentative_g = gscore[current] + 1
            if tentative_g < gscore.get(nbr, 1e9):
                came_from[nbr] = current
                gscore[nbr] = tentative_g
                f = tentative_g + heuristic(nbr, goal)
                heapq.heappush(open_set, (f, tentative_g, nbr))
    return [], visited
def draw_grid(surface, grid, path=None, visited=None, player=None, goal=None):
    rows = len(grid)
    cols = len(grid[0])
    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(c*CELL_SIZE, r*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if grid[r][c] == 1:
                pygame.draw.rect(surface, WALL_COLOR, rect)
            else:
                pygame.draw.rect(surface, PATH_COLOR, rect)
    if visited:
        for (c, r) in visited:
            rect = pygame.Rect(c*CELL_SIZE, r*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, VISITED_COLOR, rect)
    if path:
        for (c, r) in path:
            rect = pygame.Rect(c*CELL_SIZE, r*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, SOLUTION_COLOR, rect)
    if player:
        c, r = player
        rect = pygame.Rect(c*CELL_SIZE+3, r*CELL_SIZE+3, CELL_SIZE-6, CELL_SIZE-6)
        pygame.draw.rect(surface, PLAYER_COLOR, rect)
    if goal:
        c, r = goal
        rect = pygame.Rect(c*CELL_SIZE+3, r*CELL_SIZE+3, CELL_SIZE-6, CELL_SIZE-6)
        pygame.draw.rect(surface, GOAL_COLOR, rect)
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Maze Game with AI (A* Pathfinding)")
    clock = pygame.time.Clock()
    cols = GRID_COLS
    rows = GRID_ROWS
    if cols % 2 == 0 or rows % 2 == 0:
        raise ValueError("GRID_COLS and GRID_ROWS should be odd numbers for this generator.")
    grid = carve_maze(cols, rows)
    start = (1, 1)
    goal = (cols - 2, rows - 2)
    player = list(start)
    use_ai = True
    path, visited = a_star(grid, tuple(player), goal)
    ai_step = 0
    ai_delay = 6  
    font = pygame.font.SysFont(None, 20)
    running = True
    frame_counter = 0
    while running:
        frame_counter += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    use_ai = not use_ai
                    if use_ai:
                        path, visited = a_star(grid, tuple(player), goal)
                        ai_step = 0
                elif event.key == pygame.K_r:
                    grid = carve_maze(cols, rows)
                    start = (1, 1)
                    goal = (cols - 2, rows - 2)
                    player = list(start)
                    path, visited = a_star(grid, tuple(player), goal)
                    ai_step = 0
                else:
                    if not use_ai:
                        if event.key == pygame.K_UP:
                            nr = player[1] - 1
                            nc = player[0]
                            if in_bounds(nc, nr, cols, rows) and grid[nr][nc] == 0:
                                player[1] = nr
                        elif event.key == pygame.K_DOWN:
                            nr = player[1] + 1
                            nc = player[0]
                            if in_bounds(nc, nr, cols, rows) and grid[nr][nc] == 0:
                                player[1] = nr
                        elif event.key == pygame.K_LEFT:
                            nr = player[1]
                            nc = player[0] - 1
                            if in_bounds(nc, nr, cols, rows) and grid[nr][nc] == 0:
                                player[0] = nc
                        elif event.key == pygame.K_RIGHT:
                            nr = player[1]
                            nc = player[0] + 1
                            if in_bounds(nc, nr, cols, rows) and grid[nr][nc] == 0:
                                player[0] = nc
        if use_ai:
            if frame_counter % 30 == 0:  
                path, visited = a_star(grid, tuple(player), goal)
                ai_step = 0
            if path and len(path) > 1:
                if frame_counter % ai_delay == 0:
                    try:
                        idx = path.index(tuple(player))
                        next_idx = min(idx + 1, len(path) - 1)
                    except ValueError:
                        next_idx = 1
                    nxt = path[next_idx]
                    player[0], player[1] = nxt[0], nxt[1]
        if tuple(player) == goal:
            grid = carve_maze(cols, rows)
            start = (1, 1)
            goal = (cols - 2, rows - 2)
            player = list(start)
            path, visited = a_star(grid, tuple(player), goal)
        screen.fill(BLACK)
        draw_grid(screen, grid, path=path if use_ai else None, visited=visited if use_ai else None, player=tuple(player), goal=goal)
        mode_text = "AI: ON" if use_ai else "AI: OFF (use arrow keys)"
        info_surface = font.render(f"{mode_text}  |  R = new maze  |  SPACE = toggle AI", True, WHITE)
        screen.blit(info_surface, (8, SCREEN_H - 28))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()
if __name__ == "__main__":
    main()