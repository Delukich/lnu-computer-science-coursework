import tkinter as tk


class App:
    def __init__(self, root):
        self.root, self.run, self.h, self.w, self.cs = root, False, 60, 60, 10
        self.grid = [[0] * self.w for _ in range(self.h)]
        self.rects = [[None] * self.w for _ in range(self.h)]

        f = tk.Frame(root)
        f.pack(pady=5)
        self.var = tk.StringVar(value="simple")
        tk.Radiobutton(f, text="Простий", variable=self.var, value="simple").pack(side=tk.LEFT)
        tk.Radiobutton(f, text="Порядковий", variable=self.var, value="scanline").pack(side=tk.LEFT)
        tk.Button(f, text="Очистити", command=self.clr).pack(side=tk.RIGHT)

        self.cvs = tk.Canvas(root, width=self.w * self.cs, height=self.h * self.cs, bg="white")
        self.cvs.pack(padx=10, pady=10)
        self.cvs.bind("<B1-Motion>", self.draw)
        self.cvs.bind("<Button-1>", self.draw)
        self.cvs.bind("<Button-3>", self.fill)

        for y in range(self.h):
            for x in range(self.w):
                self.rects[y][x] = self.cvs.create_rectangle(
                    x * self.cs, y * self.cs, (x + 1) * self.cs, (y + 1) * self.cs, fill="white", outline="#e0e0e0"
                )
        self.draw_custom_shape()  # Малюємо нову фігуру при старті

    def draw_line(self, x1, y1, x2, y2):
        dx = abs(x2 - x1);
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1;
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        while True:
            if 0 <= y1 < self.h and 0 <= x1 < self.w:
                self.grid[y1][x1] = 1
                self.cvs.itemconfig(self.rects[y1][x1], fill="black")
            if x1 == x2 and y1 == y2: break
            e2 = 2 * err
            if e2 > -dy: err -= dy; x1 += sx
            if e2 < dx: err += dx; y1 += sy

    def draw_custom_shape(self):
        points = [(6, 28), (6, 4), (18, 16), (24, 16), (30, 4), (36, 16),
                  (48, 16), (54, 4), (54, 28), (36, 28), (30, 34), (24, 28)]

        for i in range(len(points)):
            p1 = points[i];
            p2 = points[(i + 1) % len(points)]
            self.draw_line(p1[0], p1[1], p2[0], p2[1])

    def draw(self, e):
        if self.run: return
        x, y = e.x // self.cs, e.y // self.cs
        if 0 <= y < self.h and 0 <= x < self.w:
            self.grid[y][x] = 1
            self.cvs.itemconfig(self.rects[y][x], fill="black")

    def clr(self):
        self.run, self.grid = False, [[0] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                self.cvs.itemconfig(self.rects[y][x], fill="white")
        self.draw_custom_shape()

    def fill(self, e):
        if self.run: return
        x, y = e.x // self.cs, e.y // self.cs
        if not (0 <= y < self.h and 0 <= x < self.w) or self.grid[y][x]: return

        self.run = True
        c = "#3498db" if self.var.get() == "simple" else "#e74c3c"
        gen = self.s_gen(x, y) if self.var.get() == "simple" else self.scan_gen(x, y)
        self.anim(gen, c)

    def anim(self, gen, c):
        try:
            for _ in range(5):
                x, y = next(gen)
                self.cvs.itemconfig(self.rects[y][x], fill=c)
            self.root.after(10, lambda: self.anim(gen, c))
        except StopIteration:
            self.run = False

    def s_gen(self, x, y):
        q = [(x, y)]
        while q:
            cx, cy = q.pop()
            if 0 <= cx < self.w and 0 <= cy < self.h and not self.grid[cy][cx]:
                self.grid[cy][cx] = 2
                yield cx, cy
                q.extend([(cx, cy - 1), (cx, cy + 1), (cx - 1, cy), (cx + 1, cy)])

    def scan_gen(self, x, y):
        q = [(x, y)]
        while q:
            cx, cy = q.pop()
            if self.grid[cy][cx]: continue
            lx = rx = cx
            while lx > 0 and not self.grid[cy][lx - 1]: lx -= 1
            while rx < self.w - 1 and not self.grid[cy][rx + 1]: rx += 1

            for i in range(lx, rx + 1):
                self.grid[cy][i] = 2
                yield i, cy

            for dy in (-1, 1):
                ny = cy + dy
                if 0 <= ny < self.h:
                    span = False
                    for i in range(lx, rx + 1):
                        if not self.grid[ny][i]:
                            if not span: q.append((i, ny)); span = True
                        else:
                            span = False


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()