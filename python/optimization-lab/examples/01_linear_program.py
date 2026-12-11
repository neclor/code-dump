"""
01. Линейное программирование (LP) — уровень: лёгкий.

Задача планирования производства:
Фабрика выпускает столы и стулья.
  - стол приносит 70$, стул — 50$ прибыли;
  - стол требует 4 ч работы столяра и 2 ч покраски;
  - стул требует 3 ч работы столяра и 1 ч покраски;
  - доступно 240 ч столяра и 100 ч покраски в неделю.
Сколько столов и стульев делать, чтобы максимизировать прибыль?

    max  70 x + 50 y
    s.t. 4x + 3y <= 240
         2x +  y <= 100
         x, y >= 0
"""

import cvxpy as cp

# Переменные решения
tables = cp.Variable(name="tables")
chairs = cp.Variable(name="chairs")

profit = 70 * tables + 50 * chairs

constraints = [
    4 * tables + 3 * chairs <= 240,  # часы столяра
    2 * tables + 1 * chairs <= 100,  # часы покраски
    tables >= 0,
    chairs >= 0,
]

problem = cp.Problem(cp.Maximize(profit), constraints)
problem.solve()

print("Статус:       ", problem.status)
print("Прибыль:      ", round(problem.value, 2))
print("Столов:       ", round(float(tables.value), 2))
print("Стульев:      ", round(float(chairs.value), 2))

# Двойственные переменные = "теневые цены" ресурсов:
# на сколько вырастет прибыль, если дать ещё 1 час ресурса.
print("\nТеневая цена часа столяра: ", round(float(constraints[0].dual_value), 2))
print("Теневая цена часа покраски:", round(float(constraints[1].dual_value), 2))
