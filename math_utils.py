import numpy as np
import random

from scipy.interpolate import CubicSpline
from scipy.stats import truncnorm, lognorm
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import NearestNeighbors

SEED = 5  # escolhe um número fixo
np.random.seed(SEED)
random.seed(SEED)

def generate_trend_points(n_points, order=1, x_range=(1,100), noise_level=5, outlier_prob=0.1):
    x = np.random.uniform(*x_range, n_points)
    coeffs = np.random.uniform(-1, 1, order+1)
    poly = np.poly1d(coeffs)
    y = poly(x)
    y += np.random.normal(0, noise_level, n_points)
    for i in range(n_points):
        if np.random.rand() < outlier_prob:
            y[i] += np.random.uniform(-3*noise_level, 3*noise_level)
    return x, y, coeffs

import numpy as np

def rescale(arr, new_min, new_max):
    old_min = np.min(arr)
    old_max = np.max(arr)

    if old_max - old_min == 0:
        raise ValueError("Não é possível reescalar um array constante.")

    return new_min + (arr - old_min) * (new_max - new_min) / (old_max - old_min)


def generate_trend_points_rescaled(
    n_points,
    order=1,
    x_range=(0, 10),
    y_range=(20, 80),
    noise_level=5,
    outlier_prob=0.1
):
    # ---------- 1) FUNÇÃO ORIGINAL ----------
    x = np.random.uniform(0, 1, n_points)

    coeffs = np.random.uniform(-1, 1, order+1)
    poly = np.poly1d(coeffs)

    y = poly(x)
    y += np.random.normal(0, noise_level, n_points)

    for i in range(n_points):
        if np.random.rand() < outlier_prob:
            y[i] += np.random.uniform(-3*noise_level, 3*noise_level)

    # ---------- 2) RESCALE DO X ----------
    x_new = rescale(x, x_range[0], x_range[1])

    # ---------- 3) RESCALE DO Y + NOVOS COEFICIENTES ----------
    y_min, y_max = y.min(), y.max()
    alpha = (y_range[1] - y_range[0]) / (y_max - y_min)
    beta = y_range[0] - alpha * y_min

    y_new = alpha * y + beta

    new_coeffs = coeffs * alpha
    new_coeffs[-1] += beta

    # ---------- 4) AJUSTAR POLINÓMIO PARA NOVO X ----------
    # x_norm = (x - xmin)/(xmax - xmin)
    # substituir x por (x_new - xmin)/(xmax - xmin)
    xmin, xmax = x_range
    scale = 1 / (xmax - xmin)
    shift = -xmin / (xmax - xmin)

    # compor polinómios
    p = np.poly1d(new_coeffs)
    transform = np.poly1d([scale, shift])  # scale*x + shift
    final_poly = p(transform)

    final_coeffs = final_poly.coeffs

    return x_new, y_new, final_coeffs


def generate_trend_points2(
        n_points,
        x2=None,
        x_min=None,
        trend_type="linear",
        n_knots=5,
        x_values=None,
        y_min=None,
        y_max=None,
        max_attempts=100
    ):
        """
        Generate synthetic trend data with Gaussian noise and outliers,
        respecting optional y_min and y_max without clipping (rescale if necessary),
        and recalculate trend parameters after rescale.

        Returns x, y, params
        """

        # --- Choose or generate x values ---
        if x_values is not None:
            x_values = np.array(x_values)
            replace = len(x_values) < n_points
            x = np.sort(np.random.choice(x_values, size=n_points, replace=replace))
        else:
            if x2 is None:
                raise ValueError("x2 must be provided if x_values is not given.")
            x = np.sort(np.random.uniform(x_min, x2, n_points))

        for attempt in range(max_attempts):
            # --- Generate y based on trend type ---
            if trend_type == "linear":
                a1 = np.random.uniform(0.1, 2.0)
                a0 = np.random.uniform(0.0, 10.0)
                y = a1 * x + a0
            elif trend_type == "quadratic":
                a2 = np.random.uniform(-0.02, -0.001)
                a1 = np.random.uniform(0.1, 2.0)
                a0 = np.random.uniform(0.0, 10.0)
                y = a2 * x**2 + a1 * x + a0
            elif trend_type == "cubic":
                a3 = np.random.uniform(-0.01, 0.01)
                a2 = np.random.uniform(-0.1, 0.1)
                a1 = np.random.uniform(0.1, 1.0)
                a0 = np.random.uniform(0.0, 5.0)
                y = a3*x**3 + a2*x**2 + a1*x + a0
            elif trend_type == "log":
                a = np.random.uniform(0.5, 5.0)
                b = np.random.uniform(0.0, 10.0)
                x_safe = np.where(x <= 0, np.finfo(float).eps, x)
                y = a * np.log(x_safe) + b
            elif trend_type == "spline":
                x_knots = np.linspace(np.min(x), np.max(x), n_knots)
                y_knots = np.random.uniform(0.0, 100.0, n_knots)
                spline = CubicSpline(x_knots, y_knots)
                y = spline(x)
            else:
                raise ValueError(f"Unknown trend_type '{trend_type}'.")

            # --- Add noise and outliers ---
            noise_level = np.random.uniform(0.5, 1.0)
            y += np.random.normal(0, noise_level, n_points)
            outlier_prob = np.random.uniform(0.01, 0.08)
            mask = np.random.rand(n_points) < outlier_prob
            y[mask] += np.random.uniform(-3 * noise_level, 3 * noise_level, mask.sum())

            # --- Check if y within bounds ---
            y_need_rescale = False
            if y_min is not None and y.max() > y_max:
                y_need_rescale = True
            if y_min is not None and y.min() < y_min:
                y_need_rescale = True

            if not y_need_rescale:
                break
            else:
                # Rescale linearly to [y_min, y_max] if limits provided
                if y_min is not None and y_max is not None:
                    y = y_min + (y - y.min()) * (y_max - y_min) / (y.max() - y.min())
                break  # after rescale, stop attempts

        else:
            raise RuntimeError(
                f"Could not generate values within bounds [{y_min}, {y_max}] after {max_attempts} attempts."
            )

        # --- Recalculate params ---
        if trend_type == "linear":
            coeffs = np.polyfit(x, y, 1)
            params = {"coeffs": coeffs.tolist()}
        elif trend_type == "quadratic":
            coeffs = np.polyfit(x, y, 2)
            params = {"coeffs": coeffs.tolist()}
        elif trend_type == "cubic":
            coeffs = np.polyfit(x, y, 3)
            params = {"coeffs": coeffs.tolist()}
        elif trend_type == "log":
            x_safe = np.where(x <= 0, np.finfo(float).eps, x)
            coeffs = np.polyfit(np.log(x_safe), y, 1)
            params = {"a": coeffs[0], "b": coeffs[1]}
        elif trend_type == "spline":
            # Fit spline again to rescaled y values
            x_knots = np.linspace(np.min(x), np.max(x), n_knots)
            y_knots = np.interp(x_knots, x, y)
            params = {"x_knots": x_knots, "y_knots": y_knots}

        return x, y, params




def generate_trend_points3(
    n_points,
    x2=None,
    trend_type="linear",
    n_knots=5,
    x_values=None
):
    """
    Generate synthetic trend data (linear, polynomial, logarithmic, or cubic spline)
    with Gaussian noise and optional outliers.

    Parameters
    ----------
    n_points : int
        Number of data points to generate.
    x2 : float, optional
        Upper bound for random x generation (ignored if x_values is provided).
    trend_type : str
        Type of trend: "linear", "quadratic", "cubic", "log", or "spline".
    n_knots : int
        Number of spline knots (only used for trend_type="spline").
    x_values : np.ndarray, optional
        Optional predefined x-values to select from.

    Returns
    -------
    x : np.ndarray
        x-values (either generated or selected from provided ones)
    y : np.ndarray
        y-values (noisy + outliers)
    params : dict
        Parameters or coefficients used to generate the trend
    """

    # --- Choose or generate x values ---
    if x_values is not None:
        x_values = np.array(x_values)
        # Always sample n_points values from provided x_values
        replace = len(x_values) < n_points
        x = np.sort(np.random.choice(x_values, size=n_points, replace=replace))
    else:
        if x2 is None:
            raise ValueError("x2 must be provided if x_values is not given.")
        x = np.sort(np.random.uniform(0, x2, n_points))

    # --- Generate y values ---
    if trend_type == "linear":
        a1 = np.random.uniform(0.1, 2.0)
        a0 = np.random.uniform(0.0, 10.0)
        y_true = a1 * x + a0
        params = {"coeffs": [a1, a0]}

    elif trend_type == "quadratic":
        a2 = np.random.uniform(-0.02, -0.001)
        a1 = np.random.uniform(0.1, 2.0)
        a0 = np.random.uniform(0.0, 10.0)
        y_true = a2 * x**2 + a1 * x + a0
        params = {"coeffs": [a2, a1, a0]}

    elif trend_type == "cubic":
        a3 = np.random.uniform(-0.01, 0.01)
        a2 = np.random.uniform(-0.1, 0.1)
        a1 = np.random.uniform(0.1, 1.0)
        a0 = np.random.uniform(0.0, 5.0)
        y_true = a3 * x**3 + a2 * x**2 + a1 * x + a0
        params = {"coeffs": [a3, a2, a1, a0]}

    elif trend_type == "log":
        a = np.random.uniform(0.5, 5.0)
        b = np.random.uniform(0.0, 10.0)
        x_safe = np.where(x <= 0, np.finfo(float).eps, x)
        y_true = a * np.log(x_safe) + b
        params = {"a": a, "b": b}

    elif trend_type == "spline":
        x_knots = np.linspace(np.min(x), np.max(x), n_knots)
        y_knots = np.random.uniform(0.0, 100.0, n_knots)
        spline = CubicSpline(x_knots, y_knots)
        y_true = spline(x)
        params = {"x_knots": x_knots, "y_knots": y_knots}

    else:
        raise ValueError(f"Unknown trend_type '{trend_type}'.")

    # --- Add noise and outliers ---
    noise_level = np.random.uniform(0.5, 1.0)
    y = y_true + np.random.normal(0, noise_level, n_points)

    outlier_prob = np.random.uniform(0.01, 0.08)
    mask = np.random.rand(n_points) < outlier_prob
    y[mask] += np.random.uniform(-3 * noise_level, 3 * noise_level, mask.sum())

    return x, y, params


def order():
    if random.choice([True, False]):
        order = 1  # linear
    else:
        order = random.choice([2,3])  # polynomial
    return order

def generate_error_bars_percent(y):
    """
    Generates lower and upper error bars as a percentage of the y values.
    The same percentage is applied to all points in the series.
    """
    y = np.array(y)
    pct = np.random.uniform(0.01, 0.1)  # mesma percentagem para toda a série
    lower = np.abs(y) * pct
    upper = np.abs(y) * pct
    return [lower, upper]


def overlap_calc(ax, eps_overlap=0.02):
    """
    Analyses all points of all scatters in a matplotlib graph.
    Returns the percentage of points with overlap (in normalised coordinates 0–1).
    """
    pontos = []

    # Extrair coordenadas de todos os scatter plots
    for coll in ax.collections:
        if hasattr(coll, "get_offsets"):
            offsets = coll.get_offsets()
            if len(offsets) == 0:
                continue
            pontos.extend(offsets)

    if not pontos:
        return 0.0

    pontos = np.array(pontos)
    scaler = MinMaxScaler()
    p_norm = scaler.fit_transform(pontos)

    # Identificar pontos muito próximos (overlaps)
    nbrs = NearestNeighbors(radius=eps_overlap).fit(p_norm)
    vizinhos = nbrs.radius_neighbors(p_norm, return_distance=False)

    overlap_indices = set()
    for idx, neigh in enumerate(vizinhos):
        neigh = neigh[neigh != idx]
        if len(neigh) > 0:
            overlap_indices.add(idx)

    percent_overlap = len(overlap_indices) / len(p_norm) * 100
    return percent_overlap


def auto_scale(x_vals, y_vals, lim_ratio=1000):

    def needs_log(values):
        values = np.array(values, dtype=float)
        # remover zeros e negativos — não são válidos em escala log
        values = values[values > 0]
        if len(values) < 2:
            return False
        ratio = np.max(values) / np.min(values)
        return ratio > lim_ratio

    x_scale = "log" if needs_log(x_vals) else "linear"
    y_scale = "log" if needs_log(y_vals) else "linear"

    return x_scale, y_scale


def inside_norm(mean, sd, low, high):
    """
    Gera um número aleatório de uma distribuição normal truncada 
    entre low e high.
    """
    a, b = (low - mean) / sd, (high - mean) / sd
    value = truncnorm(a, b, loc=mean, scale=sd).rvs(1)[0]
    return value


def inside_log_norm(s, loc, scale, low, high):
    """
    Gera um número aleatório de uma distribuição lognormal truncada
    entre low e high.
    """
    lognorm_dist = lognorm(s=s, loc=loc, scale=scale)
    while True:
        x = lognorm_dist.rvs(1)[0]  # gera um número
        if low <= x <= high:         # verifica se está dentro do intervalo
            return x    


