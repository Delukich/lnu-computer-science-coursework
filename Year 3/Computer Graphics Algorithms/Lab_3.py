import numpy as np
import matplotlib.pyplot as plt
from itertools import combinations, product
from matplotlib.widgets import Slider
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# --- Математика відсікання та трансформацій ---

def get_rotation_matrix(rx_deg, ry_deg, rz_deg):
    """Повертає комбіновану матрицю обертання для 3D простору."""
    rx, ry, rz = np.radians([rx_deg, ry_deg, rz_deg])
    
    Rx = np.array([
        [1, 0, 0], 
        [0, np.cos(rx), -np.sin(rx)], 
        [0, np.sin(rx), np.cos(rx)]
    ])
    Ry = np.array([
        [np.cos(ry), 0, np.sin(ry)], 
        [0, 1, 0], 
        [-np.sin(ry), 0, np.cos(ry)]
    ])
    Rz = np.array([
        [np.cos(rz), -np.sin(rz), 0], 
        [np.sin(rz), np.cos(rz), 0], 
        [0, 0, 1]
    ])
    
    return Rz @ Ry @ Rx

def clip_polygon_against_plane(polygon, plane_normal, plane_point):
    """Відсікає багатокутник однією площиною."""
    def distance(p):
        return np.dot(plane_normal, p - plane_point)

    def intersect(p1, p2, d1, d2):
        t = d1 / (d1 - d2)
        return p1 + t * (p2 - p1)

    if len(polygon) == 0:
        return []

    clipped_polygon = []
    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]
        d1 = distance(p1)
        d2 = distance(p2)

        if d1 >= 0:
            clipped_polygon.append(p1)
            if d2 < 0:
                clipped_polygon.append(intersect(p1, p2, d1, d2))
        elif d2 >= 0:
            clipped_polygon.append(intersect(p1, p2, d1, d2))

    return np.array(clipped_polygon) if clipped_polygon else np.array([])

def sutherland_hodgman_3d(polygon, planes):
    """Алгоритм Сазерленда-Ходжмена для 3D."""
    clipped = polygon
    for normal, point in planes:
        if len(clipped) == 0:
            break
        clipped = clip_polygon_against_plane(clipped, normal, point)
    return clipped

def calculate_polygon_area_3d(polygon):
    """Рахує площу 3D багатокутника за допомогою векторного добутку."""
    if len(polygon) < 3:
        return 0.0
    area = 0.0
    v0 = polygon[0]
    for i in range(1, len(polygon) - 1):
        v1 = polygon[i]
        v2 = polygon[i + 1]
        cross_prod = np.cross(v1 - v0, v2 - v0)
        area += 0.5 * np.linalg.norm(cross_prod)
    return area


# --- Клас візуалізації (UI та Логіка сцени) ---

class ClippingApp:
    def __init__(self, base_polygon):
        self.base_polygon = np.array(base_polygon)
        
        # Налаштування вікна: робимо його ширшим для бокової панелі
        self.fig = plt.figure(figsize=(12, 7))
        self.fig.canvas.manager.set_window_title("3D Sutherland-Hodgman Clipping")
        
        # Графік займає ліві 65% екрану
        self.ax = self.fig.add_axes([0.05, 0.1, 0.65, 0.8], projection="3d")
        
        # Змінні стану
        self.clipped_collection = None
        self.orig_collection = None
        self.cube_lines = []
        
        self._setup_axes()
        self._setup_ui()
        self.update() 

    def _setup_axes(self):
        self.ax.set_xlim([-3, 3])
        self.ax.set_ylim([-3, 3])
        self.ax.set_zlim([-3, 3])
        self.ax.set_xlabel("Вісь X", fontweight='bold')
        self.ax.set_ylabel("Вісь Y", fontweight='bold')
        self.ax.set_zlabel("Вісь Z", fontweight='bold')
        # Робимо фон осей трохи світлішим для контрасту
        self.ax.xaxis.set_pane_color((0.95, 0.95, 0.95, 1.0))
        self.ax.yaxis.set_pane_color((0.95, 0.95, 0.95, 1.0))
        self.ax.zaxis.set_pane_color((0.95, 0.95, 0.95, 1.0))

    def _setup_ui(self):
        """Ініціалізує слайдери у правій частині вікна."""
        axcolor = "lightsteelblue"
        
        # Координати: [зліва, знизу, ширина, висота]
        self.ax_size = plt.axes([0.78, 0.75, 0.15, 0.04], facecolor=axcolor)
        self.ax_rx   = plt.axes([0.78, 0.60, 0.15, 0.04], facecolor=axcolor)
        self.ax_ry   = plt.axes([0.78, 0.45, 0.15, 0.04], facecolor=axcolor)
        self.ax_rz   = plt.axes([0.78, 0.30, 0.15, 0.04], facecolor=axcolor)

        self.slider_size = Slider(self.ax_size, "Розмір куба\n", 0.5, 3.0, valinit=1.5)
        self.slider_rx = Slider(self.ax_rx, "Оберт X\n", 0.0, 360.0, valinit=45.0)
        self.slider_ry = Slider(self.ax_ry, "Оберт Y\n", 0.0, 360.0, valinit=30.0)
        self.slider_rz = Slider(self.ax_rz, "Оберт Z\n", 0.0, 360.0, valinit=0.0)

        # Прибираємо зайві лінії на слайдерах для мінімалізму
        for slider in [self.slider_size, self.slider_rx, self.slider_ry, self.slider_rz]:
            slider.valtext.set_fontweight('bold')

        self.slider_size.on_changed(self.update)
        self.slider_rx.on_changed(self.update)
        self.slider_ry.on_changed(self.update)
        self.slider_rz.on_changed(self.update)

    def _clear_collections(self):
        if self.clipped_collection in self.ax.collections:
            self.clipped_collection.remove()
        if self.orig_collection in self.ax.collections:
            self.orig_collection.remove()
        for line in self.cube_lines:
            line.remove()
        self.cube_lines.clear()

    def update(self, val=None):
        size = self.slider_size.val
        rx = self.slider_rx.val
        ry = self.slider_ry.val
        rz = self.slider_rz.val

        R = get_rotation_matrix(rx, ry, rz)
        transformed_polygon = self.base_polygon @ R.T

        planes = [
            (np.array([1, 0, 0]), np.array([-size, 0, 0])),
            (np.array([-1, 0, 0]), np.array([size, 0, 0])),
            (np.array([0, 1, 0]), np.array([0, -size, 0])),
            (np.array([0, -1, 0]), np.array([0, size, 0])),
            (np.array([0, 0, 1]), np.array([0, 0, -size])),
            (np.array([0, 0, -1]), np.array([0, 0, size])),
        ]

        clipped_poly = sutherland_hodgman_3d(transformed_polygon, planes)
        area = calculate_polygon_area_3d(clipped_poly)

        self._clear_collections()

        # 1. Малюємо куб (змінено колір на фіолетовий та стиль лінії на крапки)
        r = [-size, size]
        pts = list(product(r, r, r))
        for s, e in combinations(pts, 2):
            s_arr, e_arr = np.array(s), np.array(e)
            if np.sum(s_arr == e_arr) == 2:
                (line,) = self.ax.plot3D(*zip(s, e), color="blueviolet", alpha=0.4, linestyle=":")
                self.cube_lines.append(line)

        # 2. Малюємо вихідний багатокутник (змінено на напівпрозорий блакитний)
        self.orig_collection = Poly3DCollection(
            [transformed_polygon], alpha=0.15, facecolors="deepskyblue", edgecolors="dodgerblue"
        )
        self.ax.add_collection3d(self.orig_collection)

        # 3. Малюємо обрізаний багатокутник (змінено на контрастний помаранчевий)
        self.clipped_collection = None
        if len(clipped_poly) > 2:
            self.clipped_collection = Poly3DCollection(
                [clipped_poly],
                alpha=0.9,
                facecolors="darkorange",
                edgecolors="black",
                linewidths=2.5,
            )
            self.ax.add_collection3d(self.clipped_collection)

        # Оновлюємо заголовок
        self.ax.set_title(
            f"Площа відсіченої фігури: {area:.2f} кв. од.",
            fontweight='bold', fontsize=12, pad=20
        )
        
        self.fig.canvas.draw_idle()


if __name__ == "__main__":
    initial_polygon = [[-2.5, -1.5, 0.0], [2.5, -1.5, 0.0], [0.0, 3.5, 0.0]]
    app = ClippingApp(initial_polygon)
    plt.show()