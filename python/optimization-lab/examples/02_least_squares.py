"""
02. Метод наименьших квадратов — уровень: лёгкий.

Подгоняем полином 3-й степени к зашумлённым данным:
    min ||A c - b||_2^2
Затем решаем ту же задачу с ограничениями (монотонность полинома),
чего обычный numpy.linalg.lstsq сделать уже не может.
"""

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(0)

# Данные: y = 1 + 2t - 0.5t^2 + шум
t = np.linspace(0, 3, 30)
y = 1 + 2 * t - 0.5 * t**2 + rng.normal(scale=0.3, size=t.size)

degree = 3
A = np.vander(t, degree + 1, increasing=True)  # столбцы: 1, t, t^2, t^3

# --- 1. Обычный МНК -------------------------------------------------------
c = cp.Variable(degree + 1)
problem = cp.Problem(cp.Minimize(cp.sum_squares(A @ c - y)))
problem.solve()

print("МНК без ограничений")
print("  коэффициенты:", np.round(c.value, 3))
print("  совпадает с numpy:", np.allclose(c.value, np.linalg.lstsq(A, y, rcond=None)[0], atol=1e-5))

# --- 2. МНК с ограничением: полином неубывающий на сетке ------------------
# Производная p'(t) = c1 + 2 c2 t + 3 c3 t^2 >= 0 во всех точках сетки
t_grid = np.linspace(0, 3, 100)
D = np.column_stack([np.zeros_like(t_grid), np.ones_like(t_grid), 2 * t_grid, 3 * t_grid**2])

c_mono = cp.Variable(degree + 1)
problem_mono = cp.Problem(
    cp.Minimize(cp.sum_squares(A @ c_mono - y)),
    [D @ c_mono >= 0],
)
# OSQP (решатель QP по умолчанию) здесь неточен — берём внутренне-точечный CLARABEL
problem_mono.solve(solver=cp.CLARABEL)

print("\nМНК с условием монотонности")
print("  коэффициенты:", np.round(c_mono.value, 3))
print("  мин. производная на сетке:", round(float((D @ c_mono.value).min()), 4))
print("  ошибка без огр. / с огр.:", round(problem.value, 3), "/", round(problem_mono.value, 3))
