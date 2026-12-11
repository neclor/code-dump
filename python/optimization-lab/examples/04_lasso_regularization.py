"""
04. Lasso и разреженная регрессия — уровень: средний.

    min  1/(2m) ||X beta - y||_2^2 + lambda * ||beta||_1

L1-регуляризация зануляет лишние признаки. Истинная модель
зависит лишь от 5 из 50 признаков — проверим, найдёт ли их Lasso.
Также сравним с Ridge (L2) на отложенной выборке.
"""

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(2)
m, n, k = 100, 50, 5

beta_true = np.zeros(n)
support = rng.choice(n, k, replace=False)
beta_true[support] = rng.choice([-1, 1], k) * rng.uniform(1, 3, k)

X = rng.normal(size=(m, n))
y = X @ beta_true + rng.normal(scale=0.5, size=m)
X_test = rng.normal(size=(m, n))
y_test = X_test @ beta_true + rng.normal(scale=0.5, size=m)

beta = cp.Variable(n)
lam = cp.Parameter(nonneg=True)
loss = cp.sum_squares(X @ beta - y) / (2 * m)

lasso = cp.Problem(cp.Minimize(loss + lam * cp.norm1(beta)))
ridge = cp.Problem(cp.Minimize(loss + lam * cp.sum_squares(beta)))


def test_mse(b):
    return float(np.mean((X_test @ b - y_test) ** 2))


print(f"Истинные признаки: {sorted(support.tolist())}\n")
print(f"{'lambda':>8} | {'Lasso: ненулевых':>17} {'MSE':>7} | {'Ridge MSE':>9}")
best = (np.inf, None, None)
for value in np.logspace(-3, 0.5, 10):
    lam.value = value
    lasso.solve()
    b_lasso = beta.value.copy()
    nnz = int(np.sum(np.abs(b_lasso) > 1e-4))
    mse_l = test_mse(b_lasso)
    if mse_l < best[0]:
        best = (mse_l, value, b_lasso)

    ridge.solve()
    mse_r = test_mse(beta.value)
    print(f"{value:8.4f} | {nnz:17d} {mse_l:7.3f} | {mse_r:9.3f}")

mse, lam_best, b = best
found = np.flatnonzero(np.abs(b) > 0.1)
print(f"\nЛучшая lambda = {lam_best:.4f}, test MSE = {mse:.3f}")
print("Lasso нашёл признаки (|beta| > 0.1):", found.tolist())
