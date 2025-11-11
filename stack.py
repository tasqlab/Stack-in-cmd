import curses
import random
import time
import os

width = 80
brickW = 32
speed = 10.0  
score = 0 
clear = lambda: os.system('cls' if os.name == 'nt' else 'clear')

class Brick: 
    def __init__(self, x, w, color, moving=True):
        self.x = float(x)  
        self.w = w
        self.color = color
        self.moving = moving
        self.direction = 1

    def move(self, dt):
        if self.moving:
            self.x += self.direction * speed * dt
            if self.x <= 0:
                self.x = 0
                self.direction *= -1
            elif self.x + self.w >= width:
                self.x = width - self.w
                self.direction *= -1

    def render(self, win, y):
        for i in range(self.w):  
            win.addstr(y, int(self.x) + i, "█", curses.color_pair(self.color))

class Stack:
    def __init__(self):
        self.stack = [Brick(width//2 - brickW//2, brickW, random.randint(1, 7), False)]

    def add_new_brick(self):
        self.stack.append(Brick(0, self.stack[-1].w, random.randint(1, 7)))

    def push_to_stack(self):
        global score, brickW
        b = self.stack[-2]
        b2 = self.stack[-1]
        overlap_start = max(int(b.x), int(b2.x))
        overlap_end = min(int(b.x) + b.w, int(b2.x) + b2.w)
        if overlap_start < overlap_end:
            new_w = overlap_end - overlap_start
            b2.x = float(overlap_start)
            b2.w = new_w
            b2.moving = False
            score += 1
            brickW = new_w
        else:
            return False
        return True

    def render(self, win):
        for i, brick in enumerate(reversed(self.stack)):
            brick.render(win, i + 2)

def init_colors():
    curses.start_color()
    if not curses.has_colors():
        return
    curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(7, curses.COLOR_WHITE, curses.COLOR_BLACK)

def game_loop(stdscr):
    global score, speed
    clear()
    curses.curs_set(0)
    stdscr.nodelay(True)
    init_colors()

    stack = Stack()
    stack.add_new_brick()

    last_time = time.time()

    while True:
        now = time.time()
        dt = now - last_time
        last_time = now

        stdscr.clear()
        stack.stack[-1].move(dt)
        stack.render(stdscr)

        stdscr.addstr(0, 0, f"Score: {score}")
        stdscr.addstr(1, 0, 'Press `Space` to drop brick, "q" to quit')

        stdscr.refresh()

        key = stdscr.getch()
        if score > 7:
            speed = 20.0 + score * 0.5
        else:
            speed = 20.0

        if key == ord('q'): 
            break
        elif key == ord(' ') or key == 13:
            if not stack.push_to_stack():
                stdscr.addstr(0, 0, f"Game Over! Final Score: {score}")
                stdscr.refresh()
                time.sleep(2)
                break
            stack.add_new_brick()

if __name__ == "__main__":
    curses.wrapper(game_loop)
