"""
08. Полуопределённое программирование (SDP): Max-Cut — уровень: очень сложный.

Max-Cut: разбить вершины графа на две части так, чтобы вес рёбер
между частями был максимален. Задача NP-трудная:
    max  1/4 sum_{ij} W_ij (1 - x_i x_j),   x_i in {-1, +1}

Релаксация Гоэманса–Уильямсона: заменяем x x^T на матрицу X ⪰ 0, diag(X) = 1:
    max  1/4 <W, 1 - X>   s.t. X ⪰ 0, X_ii = 1
Затем округляем решение случайными гиперплоскостями.
Гарантия: E[cut] >= 0.878 * OPT.

Для маленького графа сравниваем с точным перебором.
"""

import itertools

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(6)
n = 12

# Случайный взвешенный граф
W = np.triu(rng.uniform(0, 1, (n, n)) * (rng.uniform(size=(n, n)) < 0.5), 1)
W = W + W.T


def cut_value(signs):
    return 0.25 * np.sum(W * (1 - np.outer(signs, signs)))


# --- SDP-релаксация --------------------------------------------------------
X = cp.Variable((n, n), symmetric=True)
sdp = cp.Problem(
    cp.Maximize(0.25 * cp.sum(cp.multiply(W, 1 - X))),
    [X >> 0, cp.diag(X) == 1],
)
sdp.solve(solver=cp.CLARABEL)
print("SDP верхняя оценка:", round(sdp.value, 4))

# --- Округление случайными гиперплоскостями --------------------------------
eigval, eigvec = np.linalg.eigh(X.value)
V = eigvec * np.sqrt(np.clip(eigval, 0, None))  # X ≈ V V^T, строки — векторы вершин

best_cut, best_signs = -np.inf, None
for _ in range(200):
    r = rng.normal(size=n)
    signs = np.sign(V @ r)
    signs[signs == 0] = 1
    c = cut_value(signs)
    if c > best_cut:
        best_cut, best_signs = c, signs

print("Лучший разрез после округления:", round(best_cut, 4))
print("  часть A:", np.flatnonzero(best_signs > 0).tolist())
print("  часть B:", np.flatnonzero(best_signs < 0).tolist())

# --- Точный ответ перебором (2^(n-1) вариантов) ----------------------------
opt = max(cut_value(np.array((1,) + s)) for s in itertools.product([-1, 1], repeat=n - 1))
print("\nТочный оптимум (перебор):", round(opt, 4))
print(f"Округление / OPT = {best_cut / opt:.3f}   (теор. гарантия >= 0.878)")
print(f"SDP / OPT        = {sdp.value / opt:.3f}   (релаксация всегда >= 1)")
