"""
06. Целочисленное программирование (MILP) — уровень: сложный.

Часть 1. Задача о рюкзаке (boolean-переменные).
Часть 2. Размещение складов (capacitated facility location):
  - есть кандидаты на склады с ценой открытия и вместимостью;
  - есть клиенты со спросом и стоимостью доставки от каждого склада;
  - нужно решить, какие склады открыть и как распределить поставки.

Решатель: HIGHS (умеет MILP). Нужен `pip install highspy` либо cvxpy[HIGHS].
"""

import cvxpy as cp
import numpy as np

rng = np.random.default_rng(4)

# ===== Часть 1: рюкзак =====================================================
values = np.array([60, 100, 120, 80, 30, 70, 90])
weights = np.array([10, 20, 30, 15, 5, 12, 25])
capacity = 60

take = cp.Variable(len(values), boolean=True)
knapsack = cp.Problem(
    cp.Maximize(values @ take),
    [weights @ take <= capacity],
)
knapsack.solve(solver=cp.HIGHS)

chosen = np.flatnonzero(take.value > 0.5)
print("Рюкзак")
print("  взяли предметы:", chosen.tolist())
print("  ценность:", int(values[chosen].sum()), " вес:", int(weights[chosen].sum()), "/", capacity)

# ===== Часть 2: размещение складов =========================================
n_fac, n_cust = 6, 15
fac_xy = rng.uniform(0, 100, (n_fac, 2))
cust_xy = rng.uniform(0, 100, (n_cust, 2))
open_cost = rng.uniform(300, 600, n_fac)
fac_cap = rng.uniform(40, 80, n_fac)
demand = rng.uniform(5, 15, n_cust)
dist = np.linalg.norm(fac_xy[:, None, :] - cust_xy[None, :, :], axis=2)
ship_cost = dist * 1.0  # цена доставки единицы товара

is_open = cp.Variable(n_fac, boolean=True)      # открыт ли склад
flow = cp.Variable((n_fac, n_cust), nonneg=True)  # сколько везём со склада i клиенту j

constraints = [
    cp.sum(flow, axis=0) == demand,                 # спрос каждого клиента покрыт
    cp.sum(flow, axis=1) <= cp.multiply(fac_cap, is_open),  # закрытый склад ничего не отгружает
]
total_cost = open_cost @ is_open + cp.sum(cp.multiply(ship_cost, flow))

facility = cp.Problem(cp.Minimize(total_cost), constraints)
facility.solve(solver=cp.HIGHS)

opened = np.flatnonzero(is_open.value > 0.5)
print("\nРазмещение складов")
print("  статус:", facility.status)
print("  открыты склады:", opened.tolist())
print("  итоговая стоимость:", round(facility.value, 1))
print("  загрузка складов:")
for i in opened:
    print(f"    склад {i}: {flow.value[i].sum():6.1f} / {fac_cap[i]:.1f}")

# Сравнение с LP-релаксацией: насколько "целочисленность" дороже
relaxed = cp.Variable(n_fac)
lp = cp.Problem(
    cp.Minimize(open_cost @ relaxed + cp.sum(cp.multiply(ship_cost, flow))),
    [cp.sum(flow, axis=0) == demand,
     cp.sum(flow, axis=1) <= cp.multiply(fac_cap, relaxed),
     relaxed >= 0, relaxed <= 1],
)
lp.solve(solver=cp.HIGHS)
print(f"  LP-релаксация (нижняя оценка): {lp.value:.1f},"
      f" integrality gap = {100 * (facility.value - lp.value) / facility.value:.1f}%")
