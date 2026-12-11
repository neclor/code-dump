"""
03. Портфель Марковица (квадратичное программирование) — уровень: средний.

    max  mu^T w - gamma * w^T Sigma w
    s.t. sum(w) = 1, w >= 0        (без коротких продаж)

gamma — склонность к риску. Используем cp.Parameter, чтобы
перерешивать задачу для разных gamma без повторной компиляции
и построить эффективную границу (риск / доходность).
"""

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(1)
n = 8  # число активов

mu = rng.uniform(0.02, 0.15, n)          # ожидаемые доходности
F = rng.normal(size=(n, 3))
Sigma = F @ F.T * 0.01 + np.diag(rng.uniform(0.001, 0.01, n))  # ковариация (PSD)

w = cp.Variable(n)
gamma = cp.Parameter(nonneg=True)

ret = mu @ w
risk = cp.quad_form(w, Sigma)

problem = cp.Problem(
    cp.Maximize(ret - gamma * risk),
    [cp.sum(w) == 1, w >= 0],
)
print("DPP-совместима (быстрые повторные решения):", problem.is_dcp(dpp=True))

print(f"\n{'gamma':>8} {'доходн.':>9} {'риск(σ)':>9}  веса")
for g in np.logspace(-1, 3, 9):
    gamma.value = g
    problem.solve()
    weights = np.where(np.abs(w.value) < 1e-6, 0, w.value)
    print(f"{g:8.2f} {ret.value:9.4f} {np.sqrt(risk.value):9.4f}  {np.round(weights, 2)}")

# --- Вариант: минимальный риск при заданной доходности + лимит на актив ---
target = 0.08
w2 = cp.Variable(n)
cp.Problem(
    cp.Minimize(cp.quad_form(w2, Sigma)),
    [cp.sum(w2) == 1, w2 >= 0, w2 <= 0.3, mu @ w2 >= target],
).solve()
print(f"\nМин. риск при доходности >= {target} и весе <= 30%:")
print("  веса:", np.round(w2.value, 3))
print("  σ =", round(float(np.sqrt(w2.value @ Sigma @ w2.value)), 4))
