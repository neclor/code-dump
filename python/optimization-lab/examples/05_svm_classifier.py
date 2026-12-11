"""
05. Метод опорных векторов (SVM) с мягким зазором — уровень: средний.

    min  ||w||_2^2 / 2 + C * sum_i max(0, 1 - y_i (w^T x_i + b))

Hinge loss записывается через cp.pos(). Затем решаем ту же задачу
в двойственной форме и сравниваем, а также считаем опорные векторы.
"""

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(3)
n_per_class = 60

X_pos = rng.normal(loc=[2, 2], scale=1.0, size=(n_per_class, 2))
X_neg = rng.normal(loc=[-1, -1], scale=1.0, size=(n_per_class, 2))
X = np.vstack([X_pos, X_neg])
y = np.hstack([np.ones(n_per_class), -np.ones(n_per_class)])
m = len(y)
C = 1.0

# --- Прямая задача ---------------------------------------------------------
w = cp.Variable(2)
b = cp.Variable()
hinge = cp.sum(cp.pos(1 - cp.multiply(y, X @ w + b)))
primal = cp.Problem(cp.Minimize(0.5 * cp.sum_squares(w) + C * hinge))
primal.solve()

pred = np.sign(X @ w.value + b.value)
print("Прямая задача")
print("  w =", np.round(w.value, 4), " b =", round(float(b.value), 4))
print("  точность на обучении:", np.mean(pred == y))

# --- Двойственная задача ---------------------------------------------------
#   max  sum(a) - 1/2 ||sum_i a_i y_i x_i||^2
#   s.t. 0 <= a <= C, y^T a = 0
a = cp.Variable(m)
dual = cp.Problem(
    cp.Maximize(cp.sum(a) - 0.5 * cp.sum_squares(X.T @ cp.multiply(a, y))),
    [a >= 0, a <= C, y @ a == 0],
)
dual.solve()

w_dual = X.T @ (a.value * y)
sv = a.value > 1e-5                      # опорные векторы
margin_sv = sv & (a.value < C - 1e-5)    # лежат ровно на границе зазора
b_dual = np.mean(y[margin_sv] - X[margin_sv] @ w_dual)

print("\nДвойственная задача")
print("  w =", np.round(w_dual, 4), " b =", round(float(b_dual), 4))
print("  опорных векторов:", int(sv.sum()), "из", m)
print("  оптимумы совпадают:", np.isclose(primal.value, dual.value, rtol=1e-3))
