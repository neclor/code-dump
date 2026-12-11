"""
07. Оптимальное управление / MPC — уровень: сложный.

Дрон на плоскости как двойной интегратор:
    x_{t+1} = A x_t + B u_t,    x = (px, py, vx, vy),  u = (ax, ay)
Нужно долететь из старта в цель за T шагов:
  - ограничения на тягу ||u_t||_2 <= u_max (конус второго порядка);
  - ограничение скорости ||v_t||_inf <= v_max;
  - нельзя залетать в "запретную зону" (полуплоскость в середине пути);
  - минимизируем расход энергии sum ||u_t||_2 + небольшой штраф за рывки.

Затем — модельно-предиктивное управление (MPC) с помехой:
на каждом шаге решаем задачу на горизонт H и применяем лишь первый u.
"""

import cvxpy as cp
import numpy as np

dt = 0.2
A = np.eye(4)
A[0, 2] = A[1, 3] = dt
B = np.array([[0.5 * dt**2, 0], [0, 0.5 * dt**2], [dt, 0], [0, dt]])

u_max, v_max = 3.0, 4.0
x_start = np.array([0.0, 0.0, 0.0, 0.0])
x_goal = np.array([10.0, 5.0, 0.0, 0.0])


def plan(x0, T, goal, extra_constraints=None):
    x = cp.Variable((4, T + 1))
    u = cp.Variable((2, T))
    cons = [x[:, 0] == x0, x[:, T] == goal]
    cons += [x[:, 1:] == A @ x[:, :-1] + B @ u]          # динамика (векторизовано)
    cons += [cp.norm(u, 2, axis=0) <= u_max]             # тяга
    cons += [cp.abs(x[2:, :]) <= v_max]                  # скорость
    if extra_constraints:
        cons += extra_constraints(x)
    energy = cp.sum(cp.norm(u, 2, axis=0)) * dt
    jerk = cp.sum_squares(cp.diff(u, axis=1))
    prob = cp.Problem(cp.Minimize(energy + 0.01 * jerk), cons)
    prob.solve()
    return prob, x, u


# --- 1. Открытый план с запретной зоной -----------------------------------
T = 40
# Запретная зона: на отрезке времени [15, 25] дрон должен быть выше линии py >= 0.6*px
def obstacle(x):
    return [x[1, t] >= 0.6 * x[0, t] for t in range(15, 26)]

prob, x, u = plan(x_start, T, x_goal, obstacle)
print("Открытый план")
print("  статус:", prob.status, " энергия:", round(prob.value, 3))
print("  макс. тяга:", round(float(np.linalg.norm(u.value, axis=0).max()), 3), "/", u_max)
print("  траектория (каждый 5-й шаг):")
for t in range(0, T + 1, 5):
    px, py, vx, vy = x.value[:, t]
    print(f"    t={t:2d}  pos=({px:5.2f},{py:5.2f})  vel=({vx:5.2f},{vy:5.2f})")

# --- 2. MPC с параметрами и случайным ветром ------------------------------
H = 15
x_param = cp.Parameter(4)
xs = cp.Variable((4, H + 1))
us = cp.Variable((2, H))
Q = np.diag([10, 10, 1, 1])
mpc = cp.Problem(
    cp.Minimize(sum(cp.quad_form(xs[:, t] - x_goal, Q) for t in range(1, H + 1))
                + 0.1 * cp.sum_squares(us)),
    [xs[:, 0] == x_param,
     xs[:, 1:] == A @ xs[:, :-1] + B @ us,
     cp.norm(us, 2, axis=0) <= u_max,
     # ограничение скорости только на будущие шаги: ветер может вытолкнуть
     # текущее состояние за v_max, и тогда задача стала бы недопустимой
     cp.abs(xs[2:, 1:]) <= v_max],
)

rng = np.random.default_rng(5)
state = x_start.copy()
for step in range(60):
    x_param.value = state
    mpc.solve()
    if mpc.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
        raise RuntimeError(f"MPC: шаг {step}, статус {mpc.status}")
    wind = rng.normal(scale=0.05, size=4) * np.array([0, 0, 1, 1])
    state = A @ state + B @ us.value[:, 0] + wind
    if np.linalg.norm(state[:2] - x_goal[:2]) < 0.1 and np.linalg.norm(state[2:]) < 0.1:
        break

print("\nMPC с ветром")
print(f"  шагов: {step + 1}, итоговая позиция: {np.round(state[:2], 3)}, скорость: {np.round(state[2:], 3)}")
