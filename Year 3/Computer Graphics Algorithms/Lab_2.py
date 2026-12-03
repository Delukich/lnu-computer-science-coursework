import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.widgets import Button

INSIDE = 0b0000
LEFT   = 0b0001
RIGHT  = 0b0010
BOTTOM = 0b0100
TOP    = 0b1000


def get_code(x: float, y: float,
             xmin: float, ymin: float,
             xmax: float, ymax: float) -> int:
    code = INSIDE
    if   x < xmin: code |= LEFT
    elif x > xmax: code |= RIGHT
    if   y < ymin: code |= BOTTOM
    elif y > ymax: code |= TOP
    return code


def clip_line(x1, y1, x2, y2, xmin, ymin, xmax, ymax):

    if abs(x2 - x1) < 1e-12 and abs(y2 - y1) < 1e-12:
        c = get_code(x1, y1, xmin, ymin, xmax, ymax)
        return (x1, y1, x2, y2) if c == INSIDE else None

    while True:
        c1 = get_code(x1, y1, xmin, ymin, xmax, ymax)
        c2 = get_code(x2, y2, xmin, ymin, xmax, ymax)

        if (c1 | c2) == 0:
            return x1, y1, x2, y2

        if c1 & c2:
            return None

        code_out = c1 if c1 else c2
        dx = x2 - x1
        dy = y2 - y1

        x = y = 0.0

        if code_out & TOP:
            if abs(dy) < 1e-12:
                return None
            x = x1 + dx * (ymax - y1) / dy
            y = ymax
        elif code_out & BOTTOM:
            if abs(dy) < 1e-12:
                return None
            x = x1 + dx * (ymin - y1) / dy
            y = ymin
        elif code_out & RIGHT:
            if abs(dx) < 1e-12:
                return None
            y = y1 + dy * (xmax - x1) / dx
            x = xmax
        elif code_out & LEFT:
            if abs(dx) < 1e-12:
                return None
            y = y1 + dy * (xmin - x1) / dx
            x = xmin
        else:
            return None

        if code_out == c1:
            x1, y1 = x, y
        else:
            x2, y2 = x, y


def _is_same(a1, b1, a2, b2, tol=1e-8):
    return abs(a1 - a2) < tol and abs(b1 - b2) < tol


class ClipperApp:

    CLR_VISIBLE_FULL  = '#00e676'
    CLR_VISIBLE_CLIP  = '#ffd600'
    CLR_REMOVED       = '#ff7043'
    CLR_WINDOW        = '#ffffff'
    CLR_PREVIEW       = '#ce93d8'

    def __init__(self):
        plt.rcParams.update({
            'figure.facecolor': '#1a1a2e',
            'axes.facecolor':   '#16213e',
            'axes.edgecolor':   "#35639b",
            'grid.color':       "#618dc3",
            'text.color':       '#e0e0e0',
            'axes.labelcolor':  '#b0bec5',
            'xtick.color':      '#78909c',
            'ytick.color':      '#78909c',
        })

        self.fig = plt.figure(figsize=(11, 9))
        self.fig.patch.set_facecolor('#1a1a2e')

        self.ax = self.fig.add_subplot(111)
        plt.subplots_adjust(left=0.07, right=0.97, bottom=0.14, top=0.93)

        self.xmin, self.ymin, self.xmax, self.ymax = 20, 20, 80, 80
        rect = plt.Rectangle(
            (self.xmin, self.ymin),
            self.xmax - self.xmin,
            self.ymax - self.ymin,
            fill=True, facecolor='#0f3460', lw=2.5,
            edgecolor=self.CLR_WINDOW, zorder=2,
            label='Вікно відсікання'
        )
        self.ax.add_patch(rect)

        self.full_line,    = self.ax.plot([], [], color=self.CLR_PREVIEW,  lw=1.5, alpha=0.5,  ls='--', zorder=3)
        self.visible_line, = self.ax.plot([], [], color=self.CLR_VISIBLE_CLIP, lw=3, zorder=5)
        self.removed_line, = self.ax.plot([], [], color=self.CLR_REMOVED,  lw=2,  alpha=0.7, ls=':', zorder=4)

        self.pt_marker, = self.ax.plot([], [], 'o', color='#fff176', ms=7, zorder=6)

        self.saved_lines = []
        self.start = None


        self.coord_text = self.ax.text(
            0.01, 0.99, '',
            transform=self.ax.transAxes,
            va='top', ha='left', fontsize=9,
            color='#fff176', family='monospace',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1a2e', alpha=0.7),
            zorder=10
        )

        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)
        self.ax.set_aspect('equal', adjustable='box')
        self.ax.set_title(
            'Алгоритм Коена-Сазерленда для відсікання відрізків',
            fontsize=13, color='#e0e0e0', pad=12, weight='bold'
        )
        self.ax.set_xlabel('X', fontsize=10)
        self.ax.set_ylabel('Y', fontsize=10)
        self.ax.grid(True, ls=':', lw=0.7, alpha=0.5, zorder=0)

        legend_items = [
            mpatches.Patch(color=self.CLR_VISIBLE_FULL, label='Повністю всередині'),
            mpatches.Patch(color=self.CLR_VISIBLE_CLIP, label='Видима частина'),
            mpatches.Patch(color=self.CLR_REMOVED,      label='Відсічена частина'),
            mpatches.Patch(facecolor='#0f3460',
                           edgecolor=self.CLR_WINDOW,   label='Вікно відсікання'),
        ]
        self.ax.legend(
            handles=legend_items,
            loc='upper right', fontsize=8.5,
            facecolor='#1a1a2e', edgecolor='#0f3460',
            labelcolor='#e0e0e0', framealpha=0.9
        )

        btn_style = dict(color='#0f3460', hovercolor='#1a237e')

        ax_clear = plt.axes([0.28, 0.03, 0.20, 0.055])
        self.btn_clear = Button(ax_clear, 'Очистити все', **btn_style)
        self.btn_clear.label.set_color('#ef9a9a')
        self.btn_clear.label.set_fontsize(10)
        self.btn_clear.on_clicked(self.clear)

        ax_undo = plt.axes([0.52, 0.03, 0.20, 0.055])
        self.btn_undo = Button(ax_undo, 'Скасувати', **btn_style)
        self.btn_undo.label.set_color('#fff176')
        self.btn_undo.label.set_fontsize(10)
        self.btn_undo.on_clicked(self.undo)

        self.saved_groups = []

        self.fig.canvas.mpl_connect('button_press_event',   self.on_press)
        self.fig.canvas.mpl_connect('motion_notify_event',  self.on_move)
        self.fig.canvas.mpl_connect('button_release_event', self.on_release)
        self.fig.canvas.mpl_connect('axes_leave_event',     self.on_leave)

        plt.show()


    def _classify(self, x1, y1, x2, y2, res):
        if res is None:
            return 'Відрізок повністю поза вікном — відкидається', self.CLR_REMOVED

        cx1, cy1, cx2, cy2 = res
        if _is_same(x1, y1, cx1, cy1) and _is_same(x2, y2, cx2, cy2):
            return 'Відрізок повністю всередині вікна', self.CLR_VISIBLE_FULL

        return (f'Частково відсічено  ({cx1:.1f},{cy1:.1f})→({cx2:.1f},{cy2:.1f})'), self.CLR_VISIBLE_CLIP

    def _update_temp_lines(self, x1, y1, x2, y2):
        self.full_line.set_data([x1, x2], [y1, y2])
        self.pt_marker.set_data([x1, x2], [y1, y2])

        res = clip_line(x1, y1, x2, y2, self.xmin, self.ymin, self.xmax, self.ymax)
        _, vis_color = self._classify(x1, y1, x2, y2, res)

        if res:
            cx1, cy1, cx2, cy2 = res
            self.visible_line.set_color(vis_color)
            self.visible_line.set_data([cx1, cx2], [cy1, cy2])

            rx, ry = [], []
            if not _is_same(x1, y1, cx1, cy1):
                rx += [x1, cx1, None]
                ry += [y1, cy1, None]
            if not _is_same(x2, y2, cx2, cy2):
                rx += [x2, cx2]
                ry += [y2, cy2]
            self.removed_line.set_data(rx, ry)
        else:
            self.visible_line.set_data([], [])
            self.removed_line.set_data([x1, x2], [y1, y2])

        self.coord_text.set_text(
            f'P1 ({x1:.1f}, {y1:.1f})\nP2 ({x2:.1f}, {y2:.1f})'
        )
        self.fig.canvas.draw_idle()

    def _reset_temp(self):
        for artist in (self.full_line, self.visible_line,
                       self.removed_line, self.pt_marker):
            artist.set_data([], [])
        self.coord_text.set_text('')
        self.fig.canvas.draw_idle()

    def _commit_line(self, x1, y1, x2, y2):
        res = clip_line(x1, y1, x2, y2,
                        self.xmin, self.ymin, self.xmax, self.ymax)
        _, vis_color = self._classify(x1, y1, x2, y2, res)

        group = []

        if res:
            cx1, cy1, cx2, cy2 = res
            vis, = self.ax.plot(
                [cx1, cx2], [cy1, cy2],
                color=vis_color, lw=3.5, alpha=0.92, solid_capstyle='round', zorder=5
            )
            group.append(vis)

            for (ax_, ay_), (bx, by) in [((x1, y1), (cx1, cy1)),
                                           ((x2, y2), (cx2, cy2))]:
                if not _is_same(ax_, ay_, bx, by):
                    rem, = self.ax.plot(
                        [ax_, bx], [ay_, by],
                        color=self.CLR_REMOVED, lw=2, ls='--', alpha=0.80, zorder=4
                    )
                    group.append(rem)
        else:
            rem, = self.ax.plot(
                [x1, x2], [y1, y2],
                color=self.CLR_REMOVED, lw=2, ls='--', alpha=0.80, zorder=4
            )
            group.append(rem)

        self.saved_groups.append(group)
        self.saved_lines.extend(group)


    def on_press(self, event):
        if event.inaxes == self.ax and event.button == 1:
            self.start = (event.xdata, event.ydata)

    def on_move(self, event):
        if self.start and event.inaxes == self.ax:
            self._update_temp_lines(*self.start, event.xdata, event.ydata)

    def on_release(self, event):
        if not self.start:
            return
        if event.inaxes != self.ax or event.button != 1:
            self._reset_temp()
            self.start = None
            return

        x1, y1 = self.start
        x2, y2 = event.xdata, event.ydata

        if abs(x2 - x1) < 0.5 and abs(y2 - y1) < 0.5:
            self._reset_temp()
            self.start = None
            return

        self._commit_line(x1, y1, x2, y2)
        _, status_color = self._classify(
            x1, y1, x2, y2,
            clip_line(x1, y1, x2, y2, self.xmin, self.ymin, self.xmax, self.ymax)
        )
        self._reset_temp()
        self.start = None

    def on_leave(self, event):
        if event.inaxes == self.ax and self.start:
            self._reset_temp()


    def clear(self, event=None):
        for line in self.saved_lines:
            line.remove()
        self.saved_lines.clear()
        self.saved_groups.clear()
        self.fig.canvas.draw_idle()

    def undo(self, event=None):
        if not self.saved_groups:
            self.fig.canvas.draw_idle()
            return
        last_group = self.saved_groups.pop()
        for line in last_group:
            line.remove()
            self.saved_lines.remove(line)
        self.fig.canvas.draw_idle()


if __name__ == '__main__':
    app = ClipperApp()