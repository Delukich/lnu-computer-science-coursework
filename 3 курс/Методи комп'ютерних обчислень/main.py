import numpy as np
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sys

# Спеціальна матриця переходу/масштабування (11x11)
E0_matrix = np.zeros((11, 11))
E0_matrix[0, 0] = 1;
E0_matrix[1, 1] = 1;
E0_matrix[2, 2] = 1
E0_matrix[3, 3] = 2;
E0_matrix[4, 4] = 2;
E0_matrix[5, 5] = 2
E0_matrix[6, 6] = 1;
E0_matrix[7, 7] = 1
E0_matrix[8, 8] = 2;
E0_matrix[9, 9] = 2;
E0_matrix[10, 10] = 2

# Координати 9 точок Гаусса
ksi_coords = np.array([
    [-0.7745966692414834, -0.7745966692414834], [0.0, -0.7745966692414834], [0.7745966692414834, -0.7745966692414834],
    [-0.7745966692414834, 0.0], [0.0, 0.0], [0.7745966692414834, 0.0],
    [-0.7745966692414834, 0.7745966692414834], [0.0, 0.7745966692414834], [0.7745966692414834, 0.7745966692414834]
])

# Вагові коефіцієнти для 9 точок Гаусса
w_cor = 0.5555555556 ** 2
w_sid = 0.5555555556 * 0.8888888889
w_cen = 0.8888888889 ** 2
gauss_weights = [w_cor, w_sid, w_cor, w_sid, w_cen, w_sid, w_cor, w_sid, w_cor]


def generate_mesh(nx, ny, L, H):
    dx = L / (nx * 2)
    dy = H / (ny * 2)
    valid_nodes = []

    for j in range(2 * ny + 1):
        for i in range(2 * nx + 1):
            if i % 2 == 0 or j % 2 == 0:
                valid_nodes.append((i, j))

    # Stable row-wise numbering keeps the global matrix layout consistent
    # with the usual manual/lab convention: left-to-right inside each row.
    element_loop = [(ex, ey) for ey in range(ny) for ex in range(nx)]

    node_map = {}
    nodes_coords = []
    for node_id, (i, j) in enumerate(valid_nodes, start=1):
        node_map[(i, j)] = node_id
        nodes_coords.append([i * dx, j * dy])

    elements = []
    for ex, ey in element_loop:
        cx = ex * 2;
        cy = ey * 2
        el = [node_map[(cx, cy)], node_map[(cx + 1, cy)], node_map[(cx + 2, cy)],
              node_map[(cx + 2, cy + 1)], node_map[(cx + 2, cy + 2)],
              node_map[(cx + 1, cy + 2)], node_map[(cx, cy + 2)], node_map[(cx, cy + 1)]]
        elements.append(el)
    return nodes_coords, elements, dx, dy


def create_B_matrix(E, nu, h):
    B = np.zeros((11, 11))

    coef_1 = (E * h) / ((1 + nu) * (1 - 2 * nu))
    coef_2 = (E * h) / (1 + nu)
    coef_3 = (E * h ** 3) / (12 * (1 + nu) * (1 - 2 * nu))
    coef_4 = (E * h ** 3) / (12 * (1 + nu))

    for i in range(3):
        for j in range(3):
            if i == j:
                B[i, j] = (1 - nu) * coef_1
            else:
                B[i, j] = nu * coef_1
    for i in range(3, 6): B[i, i] = coef_2

    for i in range(6, 8):
        for j in range(6, 8):
            if i == j:
                B[i, j] = (1 - nu) * coef_3
            else:
                B[i, j] = nu * coef_3
    for i in range(8, 11): B[i, i] = coef_4
    return B


def get_shape_functions(xi1, xi2):
    N = np.zeros(8)
    N[0] = -0.25 * (1 - xi1) * (1 - xi2) * (1 + xi1 + xi2)
    N[2] = -0.25 * (1 + xi1) * (1 - xi2) * (1 - xi1 + xi2)
    N[4] = -0.25 * (1 + xi1) * (1 + xi2) * (1 - xi1 - xi2)
    N[6] = -0.25 * (1 - xi1) * (1 + xi2) * (1 + xi1 - xi2)
    N[1] = 0.5 * (1 - xi1 ** 2) * (1 - xi2)
    N[3] = 0.5 * (1 - xi2 ** 2) * (1 + xi1)
    N[5] = 0.5 * (1 - xi1 ** 2) * (1 + xi2)
    N[7] = 0.5 * (1 - xi2 ** 2) * (1 - xi1)
    return N


def get_global_derivatives(xi1, xi2, element_coords):
    dN_dxi = np.zeros((2, 8))

    dN_dxi[0, 0] = -0.25 * (-(1 - xi2) * (1 + xi1 + xi2) + (1 - xi1) * (1 - xi2))
    dN_dxi[0, 1] = -xi1 * (1 - xi2)
    dN_dxi[0, 2] = -0.25 * ((1 - xi2) * (1 - xi1 + xi2) - (1 + xi1) * (1 - xi2))
    dN_dxi[0, 3] = 0.5 * (1 - xi2 ** 2)
    dN_dxi[0, 4] = -0.25 * ((1 + xi2) * (1 - xi1 - xi2) - (1 + xi1) * (1 + xi2))
    dN_dxi[0, 5] = -xi1 * (1 + xi2)
    dN_dxi[0, 6] = -0.25 * (-(1 + xi2) * (1 + xi1 - xi2) + (1 - xi1) * (1 + xi2))
    dN_dxi[0, 7] = -0.5 * (1 - xi2 ** 2)

    dN_dxi[1, 0] = -0.25 * (-(1 - xi1) * (1 + xi1 + xi2) + (1 - xi1) * (1 - xi2))
    dN_dxi[1, 1] = -0.5 * (1 - xi1 ** 2)
    dN_dxi[1, 2] = -0.25 * (-(1 + xi1) * (1 - xi1 + xi2) + (1 + xi1) * (1 - xi2))
    dN_dxi[1, 3] = -xi2 * (1 + xi1)
    dN_dxi[1, 4] = -0.25 * ((1 + xi1) * (1 - xi1 - xi2) - (1 + xi1) * (1 + xi2))
    dN_dxi[1, 5] = 0.5 * (1 - xi1 ** 2)
    dN_dxi[1, 6] = -0.25 * ((1 - xi1) * (1 + xi1 - xi2) - (1 - xi1) * (1 + xi2))
    dN_dxi[1, 7] = -xi2 * (1 - xi1)

    J_e = dN_dxi @ element_coords.T
    det_J = np.linalg.det(J_e)
    J_inv = np.linalg.inv(J_e)
    dN_dalpha = J_inv @ dN_dxi
    return dN_dalpha, J_e, det_J


def get_nodal_C_L(phi, d1, d2, R):
    C_node = np.zeros((11, 6))
    C_node[0, 0] = d1
    C_node[1, 1] = (1 / R) * d2;
    C_node[1, 2] = (1 / R) * phi
    C_node[2, 5] = phi
    C_node[3, 0] = 0.5 * d2 / R;
    C_node[3, 1] = 0.5 * d1
    C_node[4, 2] = 0.5 * d1;
    C_node[4, 3] = 0.5 * phi
    C_node[5, 1] = -0.5 / R * phi;
    C_node[5, 2] = 0.5 * d2 / R;
    C_node[5, 4] = 0.5 * phi
    C_node[6, 3] = d1
    C_node[7, 4] = (1 / R) * d2;
    C_node[7, 5] = (1 / R) * phi
    C_node[8, 1] = 0.5 * d1 / R;
    C_node[8, 3] = 0.5 * d2 / R;
    C_node[8, 4] = 0.5 * d1
    C_node[9, 5] = 0.5 * d1
    C_node[10, 5] = 0.5 * d2 / R
    return C_node


def get_full_C_FEM(N, dN_dalpha, R):
    C_nodes_list = []
    for i in range(8):
        C_node = get_nodal_C_L(N[i], dN_dalpha[0, i], dN_dalpha[1, i], R)
        C_nodes_list.append(C_node)
    C_FEM_full = np.hstack(C_nodes_list)
    return C_nodes_list, C_FEM_full


class FEMApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Аналіз циліндричної оболонки (МСЕ)")
        self.root.geometry("1300x800")

        style = ttk.Style()
        style.theme_use('clam')

        self.left_frame = ttk.Frame(root, padding="10", width=300)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y)

        self.right_frame = ttk.Frame(root, padding="10")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_input_panel()
        self.create_output_panel()

    def create_input_panel(self):
        ttk.Label(self.left_frame, text="ВХІДНІ ПАРАМЕТРИ", font=("Arial", 12, "bold")).pack(pady=10)

        self.inputs = {}
        fields = [
            ("Сітка: Елементів по OX (nx)", "20", int),
            ("Сітка: Елементів по OY (ny)", "1", int),
            ("Сітка: Довжина по OX (L)", "0.4", float),
            ("Сітка: Висота по OY (H)", "0.12566", float),
            ("Матеріал: Модуль Юнга (E)", "80.1e9", float),
            ("Матеріал: Коеф. Пуассона (nu)", "0.3", float),
            ("Матеріал: Товщина (h)", "0.005", float),
            ("Геометрія: Радіус циліндра (R)", "0.1", float),
            ("Навантаження: Тиск (P)", "-1", float),
            # ДОДАНО ДЛЯ ЛАБ 7: Задане переміщення
            ("К.У.: Зсув правого краю X (м)", "0.0", float)
        ]

        for label_text, default_val, var_type in fields:
            frame = ttk.Frame(self.left_frame)
            frame.pack(fill=tk.X, pady=5)
            ttk.Label(frame, text=label_text).pack(anchor=tk.W)
            entry = ttk.Entry(frame)
            entry.insert(0, default_val)
            entry.pack(fill=tk.X)
            self.inputs[label_text] = (entry, var_type)

        calc_btn = tk.Button(self.left_frame, text="ВИКОНАТИ РОЗРАХУНОК", bg="#4CAF50", fg="white",
                             font=("Arial", 10, "bold"), command=self.run_calculations)
        calc_btn.pack(fill=tk.X, pady=20)

    def create_output_panel(self):
        self.notebook = ttk.Notebook(self.right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tab1 = ttk.Frame(self.notebook)
        self.tab2 = ttk.Frame(self.notebook)
        self.tab3 = ttk.Frame(self.notebook)
        self.tab4 = ttk.Frame(self.notebook)
        self.tab5 = ttk.Frame(self.notebook)
        self.tab6 = ttk.Frame(self.notebook)
        self.tab7 = ttk.Frame(self.notebook)

        self.notebook.add(self.tab1, text="Лаб 1 (Сітка)")
        self.notebook.add(self.tab2, text="Лаб 2 (Матриця B)")
        self.notebook.add(self.tab3, text="Лаб 3 (C_L)")
        self.notebook.add(self.tab4, text="Лаб 4 (Лок. K)")
        self.notebook.add(self.tab5, text="Лаб 5 (Глоб. K)")
        self.notebook.add(self.tab6, text="Лаб 6 (Вектор F)")
        self.notebook.add(self.tab7, text="Лаб 7 (Розв'язок)")

        self.text1 = scrolledtext.ScrolledText(self.tab1, wrap=tk.NONE, font=("Courier New", 10))
        self.text1.pack(fill=tk.BOTH, expand=True)
        self.text2 = scrolledtext.ScrolledText(self.tab2, wrap=tk.NONE, font=("Courier New", 10))
        self.text2.pack(fill=tk.BOTH, expand=True)
        self.text3 = scrolledtext.ScrolledText(self.tab3, wrap=tk.NONE, font=("Courier New", 10))
        self.text3.pack(fill=tk.BOTH, expand=True)
        self.text4 = scrolledtext.ScrolledText(self.tab4, wrap=tk.NONE, font=("Courier New", 10))
        self.text4.pack(fill=tk.BOTH, expand=True)
        self.text5 = scrolledtext.ScrolledText(self.tab5, wrap=tk.NONE, font=("Courier New", 10))
        self.text5.pack(fill=tk.BOTH, expand=True)
        self.text6 = scrolledtext.ScrolledText(self.tab6, wrap=tk.NONE, font=("Courier New", 10))
        self.text6.pack(fill=tk.BOTH, expand=True)
        self.text7 = scrolledtext.ScrolledText(self.tab7, wrap=tk.NONE, font=("Courier New", 10))
        self.text7.pack(fill=tk.BOTH, expand=True)

    def run_calculations(self):
        try:
            nx = int(self.inputs["Сітка: Елементів по OX (nx)"][0].get())
            ny = int(self.inputs["Сітка: Елементів по OY (ny)"][0].get())
            L = float(self.inputs["Сітка: Довжина по OX (L)"][0].get())
            H = float(self.inputs["Сітка: Висота по OY (H)"][0].get())
            E = float(self.inputs["Матеріал: Модуль Юнга (E)"][0].get())
            nu = float(self.inputs["Матеріал: Коеф. Пуассона (nu)"][0].get())
            h = float(self.inputs["Матеріал: Товщина (h)"][0].get())
            R = float(self.inputs["Геометрія: Радіус циліндра (R)"][0].get())
            P = float(self.inputs["Навантаження: Тиск (P)"][0].get())
            # Читаємо задане переміщення з інтерфейсу
            U_prescribed = float(self.inputs["К.У.: Зсув правого краю X (м)"][0].get())

            self.text1.delete(1.0, tk.END)
            self.text2.delete(1.0, tk.END)
            self.text3.delete(1.0, tk.END)
            self.text4.delete(1.0, tk.END)
            self.text5.delete(1.0, tk.END)
            self.text6.delete(1.0, tk.END)
            self.text7.delete(1.0, tk.END)

            np.set_printoptions(precision=4, suppress=True, linewidth=200, formatter={'float': '{: 0.4e}'.format})

            # --- ЛАБ 1 ---
            nodes_coords, elements, dx, dy = generate_mesh(nx, ny, L, H)
            out1 = f"=== ГЕНЕРАЦІЯ СІТКИ ===\nКількість вузлів: {len(nodes_coords)}\nКількість елементів: {len(elements)}\n"
            out1 += "МАТРИЦЯ ЗВ'ЯЗНОСТІ:\nЕлем | Вузли\n" + "-" * 40 + "\n"
            for idx, el in enumerate(elements[:10]):
                out1 += f" {idx + 1:2d}  | " + "  ".join(f"{n:2d}" for n in el) + "\n"
            if len(elements) > 10: out1 += f"... і ще {len(elements) - 10} елементів.\n"
            self.text1.insert(tk.END, out1)

            # --- ЛАБ 2 ---
            B_matrix = create_B_matrix(E, nu, h)
            out2 = "=== МАТРИЦЯ ПРУЖНИХ ХАРАКТЕРИСТИК (B) ===\n\n" + np.array2string(B_matrix) + "\n"
            self.text2.insert(tk.END, out2)

            # --- ЛАБ 3 та 4 ---
            L1, L2 = dx * 2, dy * 2
            coords = np.array(
                [[0.0, L1 / 2, L1, L1, L1, L1 / 2, 0.0, 0.0], [0.0, 0.0, 0.0, L2 / 2, L2, L2, L2, L2 / 2]])

            out3 = f"=== ГЕОМЕТРІЯ (Для елемента №1) ===\nРозміри: d_a1 = {L1:.4f}, d_a2 = {L2:.4f}\n\n"
            out3 += "=== ПРОМІЖНІ РЕЗУЛЬТАТИ: 8 ВУЗЛОВИХ МАТРИЦЬ C_Li (11x6) для точки Гаусса 1 ===\n"

            K_elem = np.zeros((48, 48))

            out4 = "=== ЛАБОРАТОРНА 4: Побудова локальної матриці жорсткості K ===\n"
            out4 += "Формула: K_ij = (C_i)^T * E0 * B * C_j\n\n"
            out4 += "Виконується чисельне інтегрування по 9 точках Гаусса...\n"

            for g in range(9):
                xi1, xi2 = ksi_coords[g]
                w = gauss_weights[g]

                N_vals = get_shape_functions(xi1, xi2)
                dN_dalpha, J_e, det_J = get_global_derivatives(xi1, xi2, coords)
                C_nodes_list, _ = get_full_C_FEM(N_vals, dN_dalpha, R)

                if g == 0:
                    for idx, C_node in enumerate(C_nodes_list):
                        out3 += f"\n[ ПРОМІЖНА МАТРИЦЯ C_L Для Вузла №{idx + 1} (11x6) ]\n"
                        out3 += np.array2string(C_node) + "\n"
                    self.text3.insert(tk.END, out3)

                for i in range(8):
                    for j in range(8):
                        Ci = C_nodes_list[i]
                        Cj = C_nodes_list[j]
                        K_ij = Ci.T @ E0_matrix @ B_matrix @ Cj
                        K_ij_weighted = K_ij * w * det_J * R
                        K_elem[i * 6: i * 6 + 6, j * 6: j * 6 + 6] += K_ij_weighted

            out4 += "\n=== РЕЗУЛЬТАТ ІНТЕГРУВАННЯ ===\n"
            out4 += f"Фінальна локальна матриця жорсткості елемента K_elem згенерована.\n"
            out4 += f"Загальний розмір: {K_elem.shape[0]}x{K_elem.shape[1]}.\n\n"
            out4 += "--- ДІАГОНАЛЬНІ БЛОКИ МАТРИЦІ K (6x6) ДЛЯ КОЖНОГО З 8 ВУЗЛІВ ---\n"

            for n in range(8):
                out4 += f"\n[ ВУЗОЛ {n + 1} - Блок K_{n + 1}_{n + 1} ]\n"
                node_block = K_elem[n * 6: n * 6 + 6, n * 6: n * 6 + 6]
                out4 += np.array2string(node_block) + "\n"

            out4 += "\n[!] Повна матриця збережена у файл 'K_matrix_48x48.txt'.\n"

            with open("K_matrix_48x48.txt", "w", encoding="utf-8") as f:
                np.savetxt(f, K_elem, fmt='%12.4e', delimiter='\t')

            self.text4.insert(tk.END, out4)

            # --- ЛАБ 5 ---
            out5 = "=== ЛАБОРАТОРНА 5: Ансамблювання глобальної матриці жорсткості ===\n\n"

            num_nodes = len(nodes_coords)
            total_dof = num_nodes * 6
            K_global = np.zeros((total_dof, total_dof))

            out5 += f"Кількість вузлів загалом: {num_nodes}\n"
            out5 += f"Ступенів вільності на вузол: 6\n"
            out5 += f"Розмір глобальної матриці: {total_dof} x {total_dof}\n\n"
            out5 += "Виконується збирання (ансамблювання) по всіх елементах...\n"

            for el_idx, el_nodes in enumerate(elements):
                for i_local in range(8):
                    for j_local in range(8):
                        node_I_global = el_nodes[i_local] - 1
                        node_J_global = el_nodes[j_local] - 1

                        local_block = K_elem[i_local * 6: i_local * 6 + 6, j_local * 6: j_local * 6 + 6]
                        start_row = node_I_global * 6
                        start_col = node_J_global * 6
                        K_global[start_row: start_row + 6, start_col: start_col + 6] += local_block

            out5 += "Глобальна матриця успішно зібрана!\n\n"

            non_zeros = np.count_nonzero(K_global)
            total_elements = total_dof ** 2
            sparsity = (1.0 - non_zeros / total_elements) * 100

            out5 += f"Ненульових елементів: {non_zeros} з {total_elements}\n"
            out5 += f"Розрідженість матриці: {sparsity:.2f}%\n\n"

            out5 += "--- Фрагмент глобальної матриці (верхній лівий кут 12x12) ---\n"
            out5 += np.array2string(K_global[:12, :12]) + "\n\n"

            out5 += "[!] Повна глобальна матриця збережена у файл 'K_global_matrix.txt'.\n"

            with open("K_global_matrix.txt", "w", encoding="utf-8") as f:
                np.savetxt(f, K_global, fmt='%12.4e', delimiter='\t')

            self.text5.insert(tk.END, out5)

            # --- ЛАБ 6 (Формування вектора навантажень) ---
            out6 = "=== ЛАБОРАТОРНА 6: Формування глобального вектора навантажень (F) ===\n\n"

            F_elem = np.zeros(48)
            for g in range(9):
                xi1, xi2 = ksi_coords[g]
                w = gauss_weights[g]
                N_vals = get_shape_functions(xi1, xi2)
                dN_dalpha, J_e, det_J = get_global_derivatives(xi1, xi2, coords)

                for i in range(8):
                    F_elem[i * 6 + 2] += w * P * N_vals[i] * det_J * R

            out6 += f"Локальний вектор навантажень згенеровано (враховано тиск P={P}).\n"

            F_global = np.zeros(total_dof)
            for el_idx, el_nodes in enumerate(elements):
                for i_local in range(8):
                    node_I_global = el_nodes[i_local] - 1
                    start_row = node_I_global * 6
                    F_global[start_row: start_row + 6] += F_elem[i_local * 6: i_local * 6 + 6]

            out6 += "Глобальний вектор навантажень зібрано.\n\n"
            out6 += "--- Фрагмент глобального вектора навантажень (перші 12 значень) ---\n"
            out6 += np.array2string(F_global[:12]) + "\n\n"
            out6 += "[!] Повний глобальний вектор навантажень збережено у файл 'F_global_vector.txt'.\n"

            with open("F_global_vector.txt", "w", encoding="utf-8") as f:
                np.savetxt(f, F_global.reshape(-1, 1), fmt='%12.4e', delimiter='\t')

            self.text6.insert(tk.END, out6)

            # --- ЛАБ 7 (Метод штрафних функцій) ---
            out7 = "=== ЛАБОРАТОРНА 7: Розв'язання СЛАР (Метод штрафних функцій) ===\n\n"
            out7 += "Накладання крайових умов:\n"
            out7 += "- Лівий край (x=0) повністю зафіксовано (u1=0, u2=0, u3=0)\n"
            out7 += f"- Правий край (x=L) зафіксовано u2=0, u3=0, а переміщення u1 = {U_prescribed} м\n\n"

            penalty = 1e15
            bc_count = 0

            # Накладання штрафів
            for i, (x, y) in enumerate(nodes_coords):
                # Лівий край (x=0) - жорстке закріплення
                if x < 1e-6:
                    for d in [0, 1, 2]:  # Для u1, u2, u3
                        dof = i * 6 + d
                        K_global[dof, dof] += penalty
                        F_global[dof] += penalty * 0.0
                        bc_count += 1

                # Правий край (x=L) - задане переміщення
                elif abs(x - L) < 1e-6:
                    for d in [0, 1, 2]:
                        dof = i * 6 + d
                        K_global[dof, dof] += penalty
                        if d == 0:  # Компонента X (u1)
                            F_global[dof] += penalty * U_prescribed
                        else:  # Компоненти Y та Z (u2, u3)
                            F_global[dof] += penalty * 0.0
                        bc_count += 1

            out7 += f"-> Штрафні умови успішно застосовано до {bc_count} ступенів вільності.\n\n"
            out7 += "Виконується розв'язання системи K * U = F...\n"

            try:
                U_global = np.linalg.solve(K_global, F_global)

                max_u3_idx = np.argmax(np.abs(U_global[2::6])) * 6 + 2
                max_u3 = U_global[max_u3_idx]
                node_max_u3 = (max_u3_idx // 6) + 1

                out7 += "Систему успішно розв'язано!\n"
                out7 += f"-> Максимальне прогинання (переміщення u3) становить {max_u3:.6e} м\n"
                out7 += f"-> Воно виникає у вузлі №{node_max_u3}\n\n"

                out7 += f"--- Детальні переміщення та повороти (Всі {num_nodes} вузлів) ---\n"
                for idx in range(num_nodes):
                    x, y = nodes_coords[idx]
                    u = U_global[idx * 6: idx * 6 + 6]
                    out7 += f"Вузол {idx + 1} (x={x:.3f}, y={y:.3f}):\n"
                    out7 += f"  u1 (X-перем.) = {u[0]: 12.4e} м\n"
                    out7 += f"  u2 (Y-перем.) = {u[1]: 12.4e} м\n"
                    out7 += f"  u3 (Z-прогин) = {u[2]: 12.4e} м\n"
                    out7 += f"  γ1 (Поворот X) = {u[3]: 12.4e} рад\n"
                    out7 += f"  γ2 (Поворот Y) = {u[4]: 12.4e} рад\n"
                    out7 += f"  γ3 (Поворот Z) = {u[5]: 12.4e} рад\n\n"

                header_text = "Вектор переміщень U (u1, u2, u3, g1, g2, g3 для кожного вузла)"
                with open("U_results.txt", "w", encoding="utf-8") as f:
                    np.savetxt(f, U_global.reshape(-1, 1), fmt='%12.6e', header=header_text, comments='# ')

                out7 += "\n[!] Повний вектор переміщень збережено у файл 'U_results.txt' (UTF-8).\n"

            except np.linalg.LinAlgError:
                out7 += "\n[ПОМИЛКА] Матриця вироджена. Перевірте крайові умови або параметри сітки.\n"

            self.text7.insert(tk.END, out7)
            messagebox.showinfo("Успіх", "Лабораторні 1-7 успішно виконані!")

        except Exception as e:
            messagebox.showerror("Помилка", f"Перевірте правильність введених даних.\nДеталі: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FEMApp(root)
    root.mainloop()