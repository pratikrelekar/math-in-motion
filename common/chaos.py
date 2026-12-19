"""The maths behind Lesson 6 (Why Forecasts Run Out), in plain numpy.

  dynamical system      a state x and a rule for how it changes, dx/dt = f(x); a forecast model steps it forward
  Lorenz (1963)         dx/dt = sigma (y - x),  dy/dt = x (rho - z) - y,  dz/dt = x y - beta z
                        (sigma, rho, beta) = (10, 28, 8/3): a cartoon of convection rolls that never repeats
  Lyapunov exponent     tiny errors grow like e^(lambda t) on average; for Lorenz lambda is about 0.9 per time unit
  forecast horizon      T = (1/lambda) ln(tolerance / initial error): ten times better data buys only ln(10)/lambda
  ensemble              many runs from nudged starts; the share that ends up somewhere is a probability
  logistic map          x_{n+1} = r x_n (1 - x_n): May's model of insect generations, chaotic for r beyond 3.5699...
"""
import numpy as np

SIGMA, RHO, BETA = 10.0, 28.0, 8.0 / 3.0


def lorenz(s, sigma=SIGMA, rho=RHO, beta=BETA):
    x, y, z = s[..., 0], s[..., 1], s[..., 2]
    return np.stack([sigma * (y - x), x * (rho - z) - y, x * y - beta * z], axis=-1)


def rk4_step(s, dt, f=lorenz):
    k1 = f(s)
    k2 = f(s + 0.5 * dt * k1)
    k3 = f(s + 0.5 * dt * k2)
    k4 = f(s + dt * k3)
    return s + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


def euler_step(s, dt, f=lorenz):
    return s + dt * f(s)


def trajectory(s0, t_end, dt=0.005, step=rk4_step):
    """States at times 0, dt, ..., t_end (works for one state or a stack of states)."""
    n = int(round(t_end / dt))
    out = np.empty((n + 1,) + np.shape(s0))
    s = np.array(s0, float)
    out[0] = s
    for k in range(n):
        s = step(s, dt)
        out[k + 1] = s
    return out


def on_attractor(t_spin=30.0, s0=(1.0, 1.0, 1.0), dt=0.005):
    """A state on the attractor: run long enough to forget the start."""
    return trajectory(np.array(s0), t_spin, dt)[-1]


def lyapunov(t_total=400.0, dt=0.005, d0=1e-8, renorm=1.0, seed=0):
    """Largest Lyapunov exponent by the twin-run method: follow a partner d0 away, measure how much the gap
    grows over each `renorm` time units, shrink it back to d0 along the same direction, and average the logs."""
    rng = np.random.default_rng(seed)
    a = on_attractor()
    v = rng.normal(size=3)
    b = a + d0 * v / np.linalg.norm(v)
    steps = int(round(renorm / dt))
    logs = []
    for _ in range(int(t_total / renorm)):
        for _ in range(steps):
            a, b = rk4_step(a, dt), rk4_step(b, dt)
        d = np.linalg.norm(b - a)
        logs.append(np.log(d / d0))
        b = a + (b - a) * (d0 / d)
    return float(np.mean(logs) / renorm)


def separation(s0, delta, t_end, dt=0.005, direction=(1.0, 0.0, 0.0)):
    """Two runs, the second nudged by `delta`: returns times and the distance between them."""
    u = np.asarray(direction, float) / np.linalg.norm(direction)
    pair = np.stack([s0, s0 + delta * u])
    tr = trajectory(pair, t_end, dt)
    return np.arange(len(tr)) * dt, np.linalg.norm(tr[:, 1] - tr[:, 0], axis=1), tr


def horizon(initial_error, tolerance, lam):
    """How long until an error of `initial_error` grows to `tolerance` at rate e^(lam t)."""
    return np.log(tolerance / initial_error) / lam


def ensemble(s0, spread, members, t_end, dt=0.005, seed=1):
    """`members` runs from s0 plus Gaussian nudges of size `spread`."""
    rng = np.random.default_rng(seed)
    starts = s0 + spread * rng.normal(size=(members, 3))
    return trajectory(starts, t_end, dt)            # shape (steps+1, members, 3)


def logistic_orbit(r, x0=0.2, n=200):
    x = np.empty(n)
    x[0] = x0
    for k in range(n - 1):
        x[k + 1] = r * x[k] * (1 - x[k])
    return x


def bifurcation(r_values, x0=0.2, burn=600, keep=200):
    """For each r, the values the logistic map keeps visiting after it settles."""
    rs, xs = [], []
    for r in r_values:
        x = x0
        for _ in range(burn):
            x = r * x * (1 - x)
        for _ in range(keep):
            x = r * x * (1 - x)
            rs.append(r)
            xs.append(x)
    return np.array(rs), np.array(xs)


def logistic_lyapunov(r, x0=0.2, burn=500, n=4000):
    """lambda = mean of ln|f'(x)| = mean of ln|r (1 - 2x)| along the orbit; positive means chaos."""
    x = x0
    for _ in range(burn):
        x = r * x * (1 - x)
    acc = 0.0
    for _ in range(n):
        x = r * x * (1 - x)
        acc += np.log(abs(r * (1 - 2 * x)) + 1e-300)
    return acc / n
