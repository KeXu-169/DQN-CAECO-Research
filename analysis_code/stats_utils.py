import numpy as np
from scipy.stats import wilcoxon
def boot_ci(x, n=10000, seed=0):
    r = np.random.default_rng(seed); x = np.asarray(x, float)
    m = r.choice(x, (n, len(x)), replace=True).mean(1); return np.percentile(m, [2.5, 97.5])
def paired(a, b):
    """a, b: chi so theo episode (cung episode). Tra ve chenh lech TB, CI95 bootstrap, p Wilcoxon."""
    d = np.asarray(a, float) - np.asarray(b, float); lo, hi = boot_ci(d)
    p = wilcoxon(a, b).pvalue if np.any(d != 0) else 1.0
    return d.mean(), lo, hi, p
