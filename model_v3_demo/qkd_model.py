"""
QKD Protocol Model v3 -- BB84 vs SARG04 with a physical source, channel,
detectors, eavesdroppers, decoy states and full post-processing.
=========================================================================

What changed from v2 (and why)
------------------------------
v2 was an ideal-qubit toy: perfect single photons, no loss, no detector
noise, an abstract "leak probability" standing in for a PNS attack, and it
stopped at the sifted key. v3 replaces every one of those shortcuts with
the model used in the QKD literature:

  * Source   -- phase-randomised weak coherent pulses, photon number
                n ~ Poisson(mu)                     [GLLP 2004; Lo-Ma-Chen 2005]
  * Channel  -- transmittance eta = 10^(-loss_dB/10) * eta_Bob, each photon
                lost independently, so eta_n = 1 - (1 - eta)^n
  * Detector -- efficiency eta_Bob, dark-count probability p_dark,
                optical misalignment e_d (outcome flipped w.p. e_d)
                                                    [Ma, Qi, Zhao, Lo 2005]
  * SARG04   -- key bit = basis identity (X->0, Z->1); Alice announces a
                non-orthogonal pair; Bob keeps a bit only if his outcome
                rules out the same-basis candidate     [Scarani et al. 2004]
  * Attacks  -- intercept-resend, and a true photon-number-splitting (PNS)
                attack: QND photon counting, Eve keeps n-1 photons of every
                multi-photon pulse, forwards 1 over a lossless line, and
                blocks single photons to hide the loss [Brassard et al. 2000].
                For SARG04 Eve then performs OPTIMAL unambiguous state
                discrimination (IDP limit) between the two announced states
                using her k stored copies: success = 1 - (1/sqrt2)^k.
  * Decoys   -- vacuum + weak decoy, Y1 lower bound and e1 upper bound
                                                    [Ma, Qi, Zhao, Lo 2005]
  * Post-processing -- parameter estimation with a statistical margin,
                Cascade error correction (leak counted bit-by-bit)
                                                    [Brassard-Salvail 1993],
                Toeplitz-hash privacy amplification  [Bennett et al. 1995],
                and one-time-pad encryption of a message with the final key.
  * Key-rate theory -- asymptotic secret-key rate vs distance for
                BB84-GLLP, BB84-decoy, SARG04 (no decoy, conservative
                tagging bound) and SARG04-decoy, using the security
                bounds of Tamaki-Lo / Fung-Tamaki-Lo 2006.

Validated against the literature (run this file to reproduce):
  BB84 one-way threshold 11.0%, SARG04 single-photon 9.68%,
  SARG04 two-photon 2.71%, BB84-decoy max distance ~142 km and
  SARG04-decoy ~97 km under the GYS fibre parameters (paper: 141.8 / 97.2).

Run:   pip install numpy scipy matplotlib
       python qkd_model.py
Outputs: printed validation + results tables, four PNG figures,
         results.json (all numbers used in the report).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict, replace
from math import exp, factorial, log2, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.signal import fftconvolve

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# =====================================================================
# 1. Parameters and presets
# =====================================================================
@dataclass(frozen=True)
class Setup:
    name: str
    loss_db_per_km: float   # fibre attenuation alpha (0 for free space)
    distance_km: float
    fixed_loss_db: float    # optics / coupling / free-space loss
    eta_bob: float          # detector efficiency x Bob's internal transmittance
    p_dark: float           # dark-count probability per pulse
    e_d: float              # misalignment error probability
    f_ec: float             # error-correction inefficiency (theory curves)

    def eta(self) -> float:
        loss = self.loss_db_per_km * self.distance_km + self.fixed_loss_db
        return 10 ** (-loss / 10) * self.eta_bob


# GYS: Gobby, Yuan, Shields, APL 84, 3762 (2004) -- the standard parameter
# set used by Ma et al. 2005 and Fung-Tamaki-Lo 2006 (1550 nm fibre, InGaAs).
GYS = Setup("GYS fibre, 1550 nm", 0.21, 0.0, 0.0, 0.045, 1.7e-6, 0.033, 1.22)

# Desk-scale version of THIS project's geometry: 520 nm, ~1 m free space,
# silicon SPADs (much better efficiency and dark counts than InGaAs at
# 1550 nm). Values are representative, not measured on our rig.
DESK = Setup("Desk rig, 520 nm free space, 1 m", 0.0, 0.001, 1.5, 0.60, 1e-5, 0.01, 1.16)


# =====================================================================
# 2. Information-theory helpers
# =====================================================================
def h2(x):
    x = np.clip(x, 1e-15, 1 - 1e-15)
    return -x * np.log2(x) - (1 - x) * np.log2(1 - x)


def entropy(p) -> float:
    p = np.asarray([v for v in p if v > 0], dtype=float)
    return float(-(p * np.log2(p)).sum())


def poisson(mu: float, n: int) -> float:
    return exp(-mu) * mu ** n / factorial(n)


def sarg_priv_1(e: float) -> float:
    """1 - H(Z1|X1) for single-photon SARG04, one-way post-processing.
    Bell-diagonal worst case of Fung-Tamaki-Lo (2006) Thm 1 / Cor 1:
    pX = e - a, pZ = 3e/2 - a, pY = a with a = e/2."""
    if e <= 0:
        return 1.0
    a = e / 2
    pX, pY, pZ = e - a, a, 1.5 * e - a
    pI = 1 - pX - pY - pZ
    if pI <= 0:
        return 0.0
    return max(0.0, 1 - (entropy([pI, pX, pY, pZ]) - float(h2(e))))


def sarg_phase_2(e: float) -> float:
    """Two-photon SARG04 phase-error bound, min_x [x e + g(x)] with
    g(x) = (3 - 2x + sqrt(6 - 6 sqrt2 x + 4x^2)) / 6  (Tamaki-Lo 2006).
    Closed-form minimiser (derived here): with c = 4 - 12e,
    s = sqrt(1.5 / (1 - c^2/16)), x* = (c s + 6 sqrt2) / 8."""
    if e <= 0:
        e = 1e-12
    c = 4 - 12 * e
    if abs(c) >= 4:
        return 0.5
    s = sqrt(1.5 / (1 - c * c / 16))
    x = (c * s + 6 * sqrt(2)) / 8
    return x * e + (3 - 2 * x + s) / 6


def sarg_priv_2(e: float) -> float:
    return max(0.0, 1 - float(h2(min(sarg_phase_2(e), 0.5))))


def bb84_priv_1(e: float) -> float:
    return max(0.0, 1 - float(h2(min(e, 0.5))))


# =====================================================================
# 3. Analytic (asymptotic) model -- the formulas papers compare
# =====================================================================
def yields(setup: Setup, protocol: str, n_max: int = 30):
    """Y_n and e_n per protocol (Fung-Tamaki-Lo 2006, Eqs. 20-21 & 40-41).
    Yields already include the sifting factor (1/2 BB84, ~1/4 SARG04)."""
    eta, pd, ed = setup.eta(), setup.p_dark, setup.e_d
    Y, E = np.zeros(n_max), np.zeros(n_max)
    for n in range(n_max):
        eta_n = 1 - (1 - eta) ** n
        if protocol == "bb84":
            Y[n] = (eta_n + (1 - eta_n) * pd) / 2
        else:
            Y[n] = eta_n * (ed / 2 + 0.25) + (1 - eta_n) * pd / 2
        E[n] = (eta_n * ed / 2 + (1 - eta_n) * pd / 4) / Y[n]
    return Y, E


def gain_error(setup: Setup, protocol: str, mu: float):
    Y, E = yields(setup, protocol)
    P = np.array([poisson(mu, n) for n in range(len(Y))])
    Q = float((Y * P).sum())
    return Q, float((Y * E * P).sum() / Q), Y, E, P


def key_rate(setup: Setup, protocol: str, decoy: bool, mu: float) -> float:
    """Secret bits per pulse sent (asymptotic, one-way post-processing)."""
    Q, Em, Y, E, P = gain_error(setup, protocol, mu)
    ec = Q * setup.f_ec * float(h2(Em))
    if protocol == "bb84":
        if decoy:   # infinite-decoy limit: Q1, e1 known exactly
            return max(0.0, -ec + Y[1] * P[1] * bb84_priv_1(E[1]))
        # GLLP: every multi-photon signal is tagged (Eve knows it), and all
        # errors are attributed to the untagged part.
        tagged = (1 - P[0] - P[1]) * 0.5
        omega = Q - tagged
        if omega <= 0:
            return 0.0
        return max(0.0, -ec + omega * bb84_priv_1(Em * Q / omega))
    # --- SARG04 ---
    if decoy:       # 1- and 2-photon contributions (Tamaki-Lo)
        return max(0.0, -ec + Y[1] * P[1] * sarg_priv_1(E[1]) + Y[2] * P[2] * sarg_priv_2(E[2]))
    # No decoy -- conservative tagging bound (our construction, documented in
    # the report): pulses with n>=3 tagged at the maximum error-free SARG04
    # yield of 1/4; Eve pushes as much of the untagged gain as possible into
    # the weaker two-photon term; all errors go to the untagged part.
    ymax = 0.25
    tagged = (1 - P[0] - P[1] - P[2]) * ymax
    omega = Q - tagged
    if omega <= 0:
        return 0.0
    q2 = min(omega, P[2] * ymax)
    q1 = min(omega - q2, P[1] * ymax)
    e_ut = min(0.5, Em * Q / omega)
    return max(0.0, -ec + q1 * sarg_priv_1(e_ut) + q2 * sarg_priv_2(e_ut))


MU_GRID = np.unique(np.concatenate([np.geomspace(1e-3, 0.3, 70), np.linspace(0.3, 1.5, 50)]))


def best_rate(setup: Setup, protocol: str, decoy: bool):
    rates = [key_rate(setup, protocol, decoy, m) for m in MU_GRID]
    i = int(np.argmax(rates))
    return rates[i], float(MU_GRID[i])


def max_distance(base: Setup, protocol: str, decoy: bool, step=0.5, limit=260.0) -> float:
    lo = 0.0
    if best_rate(replace(base, distance_km=0.0), protocol, decoy)[0] <= 0:
        return 0.0
    d = 0.0
    while d <= limit:
        if best_rate(replace(base, distance_km=d), protocol, decoy)[0] <= 0:
            # refine between lo and d
            a, b = lo, d
            for _ in range(12):
                m = (a + b) / 2
                if best_rate(replace(base, distance_km=m), protocol, decoy)[0] > 0:
                    a = m
                else:
                    b = m
            return a
        lo = d
        d += step * 8
    return limit


# =====================================================================
# 4. Monte-Carlo physical simulator (pulse by pulse, vectorised)
# =====================================================================
# Qubit states: basis index 0 = Z (H/V), 1 = X (+/-). Born-rule table
# P0[meas_basis, state_basis, state_value] = |<meas 0|state>|^2 is computed
# from the actual state vectors, so every outcome is a Born-rule sample.
_S = 1 / sqrt(2)
VEC = np.array([[[1, 0], [0, 1]], [[_S, _S], [_S, -_S]]])  # VEC[basis][value]
P0 = np.einsum("mi,svi->msv", VEC[:, 0, :], VEC) ** 2


def born(rng, meas_basis, state_basis, state_value):
    p0 = P0[meas_basis, state_basis, state_value]
    return (rng.random(p0.shape) >= p0).astype(np.int8)  # 0 w.p. p0


def sarg_key(basis):
    return (1 - basis).astype(np.int8)   # X(1) -> 0, Z(0) -> 1


@dataclass
class MCConfig:
    protocol: str = "sarg04"        # "bb84" | "sarg04"
    n_pulses: int = 400_000
    mu: float = 0.5                 # signal mean photon number
    decoy: bool = True
    nu: float = 0.1                 # weak decoy intensity
    p_signal: float = 0.80
    p_decoy: float = 0.15           # vacuum gets the remainder
    attack: str = "none"            # "none" | "intercept" | "pns"
    seed: int = 42


CHUNK = 2_000_000


def simulate(setup: Setup, cfg: MCConfig) -> dict:
    """Runs the pulse-level simulation in chunks (bounded memory) and
    aggregates per-intensity statistics and the signal-intensity keys."""
    rng = np.random.default_rng(cfg.seed)
    agg = {c: {"pulses": 0, "kept": 0, "err": 0} for c in ("signal", "decoy", "vacuum")}
    keysA, keysB, eve = [], [], []
    y1_num = y1_den = 0
    detections = 0
    left = cfg.n_pulses
    while left > 0:
        n_chunk = min(CHUNK, left)
        left -= n_chunk
        part = _simulate_chunk(rng, setup, cfg, n_chunk)
        for c in agg:
            for k in agg[c]:
                agg[c][k] += part["counts"][c][k]
        keysA.append(part["kA"]); keysB.append(part["kB"]); eve.append(part["eve"])
        y1_num += part["y1"][0]; y1_den += part["y1"][1]
        detections += part["det"]
    stats = {}
    for c, v in agg.items():
        if v["pulses"]:
            stats[c] = {"pulses": v["pulses"], "kept": v["kept"],
                        "Q": v["kept"] / v["pulses"],
                        "E": v["err"] / v["kept"] if v["kept"] else 0.0,
                        "EQ": v["err"] / v["pulses"]}
    eve_all = np.concatenate(eve) if eve else np.zeros(0, bool)
    return {"setup": setup.name, "cfg": asdict(cfg), "stats": stats,
            "true_Y1_signal": y1_num / max(1, y1_den),
            "eve_certain_frac": float(eve_all.mean()) if len(eve_all) else 0.0,
            "keyA": np.concatenate(keysA), "keyB": np.concatenate(keysB),
            "detections": detections}


def _simulate_chunk(rng, setup: Setup, cfg: MCConfig, N: int) -> dict:
    eta, eta_b = setup.eta(), setup.eta_bob

    # --- Alice: intensity class, photon number, basis, value ---------------
    if cfg.decoy:
        cls = rng.choice(3, size=N, p=[cfg.p_signal, cfg.p_decoy, 1 - cfg.p_signal - cfg.p_decoy])
    else:
        cls = np.zeros(N, dtype=np.int64)
    inten = np.array([cfg.mu, cfg.nu, 0.0])[cls]
    n = rng.poisson(inten)
    a_b = rng.integers(0, 2, N).astype(np.int8)
    a_v = rng.integers(0, 2, N).astype(np.int8)

    # What reaches Bob's detector
    r_b, r_v = a_b.copy(), a_v.copy()
    p_det = 1 - (1 - eta) ** n
    eve_kept = np.zeros(N, dtype=np.int64)      # photons stored by Eve
    e_b = e_v = None

    if cfg.attack == "intercept":
        e_b = rng.integers(0, 2, N).astype(np.int8)
        e_v = born(rng, e_b, a_b, a_v)
        r_b, r_v = e_b, e_v                     # resends her result, same n
    elif cfg.attack == "pns":
        # Eve tunes her blocking to reproduce the expected SIGNAL gain --
        # she cannot tell signal from decoy pulses with the same n.
        mu = cfg.mu
        g_norm = 1 - exp(-eta * mu)
        p1 = poisson(mu, 1)
        p_multi = 1 - exp(-mu) - p1
        g_multi = p_multi * eta_b               # forward 1 photon, lossless line
        if g_multi >= g_norm:
            f_multi, f_single = g_norm / g_multi, 0.0
        else:
            f_multi, f_single = 1.0, min(1.0, (g_norm - g_multi) / (p1 * eta_b))
        u = rng.random(N)
        multi = n >= 2
        single = n == 1
        fwd = (multi & (u < f_multi)) | (single & (u < f_single))
        eve_kept = np.where(multi, n - 1, 0)
        p_det = np.where(fwd, eta_b, 0.0)

    det = rng.random(N) < p_det
    dark = rng.random(N) < setup.p_dark
    click = det | dark
    b_b = rng.integers(0, 2, N).astype(np.int8)
    out = born(rng, b_b, r_b, r_v)
    flip = rng.random(N) < setup.e_d
    out = np.where(flip, 1 - out, out).astype(np.int8)
    out = np.where(det, out, rng.integers(0, 2, N)).astype(np.int8)   # dark-only click: random

    # --- Sifting ----------------------------------------------------------
    if cfg.protocol == "bb84":
        keep = click & (a_b == b_b)
        kA, kB = a_v, out
    else:
        d_v = rng.integers(0, 2, N).astype(np.int8)       # decoy candidate value
        same_is_true = b_b == a_b
        cand_v = np.where(same_is_true, a_v, d_v)
        other_basis = np.where(same_is_true, 1 - a_b, a_b).astype(np.int8)
        keep = click & (out != cand_v)
        kA, kB = sarg_key(a_b), sarg_key(other_basis)

    # --- What Eve knows with certainty about each kept bit ----------------
    eve_knows = np.zeros(N, dtype=bool)
    if cfg.attack == "intercept":
        if cfg.protocol == "bb84":
            eve_knows = e_b == a_b
        else:
            e_same_true = e_b == a_b
            e_cand = np.where(e_same_true, a_v, d_v)
            e_other = np.where(e_same_true, 1 - a_b, a_b)
            eve_knows = (e_v != e_cand) & (sarg_key(e_other) == kA)
    elif cfg.attack == "pns":
        if cfg.protocol == "bb84":
            eve_knows = eve_kept >= 1                   # measures in announced basis
        else:
            p_usd = 1 - (1 / sqrt(2)) ** eve_kept     # IDP optimum for the pair
            eve_knows = (eve_kept >= 1) & (rng.random(N) < p_usd)

    # --- Counts per intensity class -------------------------------------
    counts = {}
    for c, label in enumerate(["signal", "decoy", "vacuum"]):
        m = cls == c
        k = keep & m
        counts[label] = {"pulses": int(m.sum()), "kept": int(k.sum()),
                         "err": int((kA[k] != kB[k]).sum())}
    sig = (cls == 0) & keep
    s1 = (cls == 0) & (n == 1)
    return {"counts": counts, "kA": kA[sig].astype(np.int8), "kB": kB[sig].astype(np.int8),
            "eve": eve_knows[sig], "y1": (int((keep & s1).sum()), int(s1.sum())),
            "det": int(click.sum())}


# =====================================================================
# 5. Decoy-state estimation (vacuum + weak decoy, Ma-Qi-Zhao-Lo 2005)
# =====================================================================
def _bound(rate: float, trials: int, u: float, upper: bool) -> float:
    """rate +/- u standard deviations of the observed count (Ma et al. 2005,
    Sec. 'statistical fluctuations': Q^{U,L} = Q (1 +/- u / sqrt(N Q)))."""
    counts = rate * trials
    if counts <= 0:
        return (u * u / trials) if upper else 0.0
    d = u / sqrt(counts)
    return rate * (1 + d) if upper else max(0.0, rate * (1 - d))


def decoy_estimate(stats: dict, mu: float, nu: float, u: float = 3.0):
    """Vacuum + weak-decoy bounds (Ma, Qi, Zhao, Lo, PRA 72, 012326, 2005):
      Y1 >= mu/(mu nu - nu^2) [Q_nu e^nu - Q_mu e^mu nu^2/mu^2 - (mu^2-nu^2)/mu^2 Y0]
      e1 <= (E_nu Q_nu e^nu - Y0/2) / (Y1_L nu)
    with every measured gain replaced by its worst-case u-sigma bound, so the
    estimate stays a valid bound despite finite statistics."""
    s, d, v = stats["signal"], stats["decoy"], stats.get("vacuum")
    QmuU = _bound(s["Q"], s["pulses"], u, True)
    QnuL = _bound(d["Q"], d["pulses"], u, False)
    EQnuU = _bound(d["EQ"], d["pulses"], u, True)
    Y0U = _bound(v["Q"], v["pulses"], u, True) if v else 0.0
    Y0L = _bound(v["Q"], v["pulses"], u, False) if v else 0.0
    Y1L = mu / (mu * nu - nu * nu) * (QnuL * exp(nu) - QmuU * exp(mu) * nu * nu / (mu * mu)
                                       - (mu * mu - nu * nu) / (mu * mu) * Y0U)
    Y1L = max(Y1L, 0.0)
    e1U = min(0.5, (EQnuU * exp(nu) - 0.5 * Y0L) / (Y1L * nu)) if Y1L > 0 else 0.5
    Q1L = Y1L * mu * exp(-mu)
    return {"Y0": v["Q"] if v else 0.0, "Y1_L": Y1L, "e1_U": max(e1U, 0.0), "Q1_L": Q1L,
            "single_frac_L": min(1.0, Q1L / s["Q"]) if s["Q"] > 0 else 0.0, "u_sigma": u}


def wilson_upper(e: float, k: int, z: float = 3.0) -> float:
    if k == 0:
        return 0.5
    den = 1 + z * z / k
    c = e + z * z / (2 * k)
    return min(0.5, (c + z * sqrt(e * (1 - e) / k + z * z / (4 * k * k))) / den)


# =====================================================================
# 6. Post-processing: Cascade, privacy amplification, OTP
# =====================================================================
def parity(bits, idx):
    return int(bits[idx].sum() & 1)


def cascade(a: np.ndarray, b: np.ndarray, qber: float, rng, passes: int = 4):
    """Brassard-Salvail Cascade. Returns corrected Bob key and bits leaked."""
    n = len(a)
    b = b.copy()
    leak = 0
    k1 = int(max(4, min(n, round(0.73 / max(qber, 1e-3)))))
    perms = [np.arange(n)] + [rng.permutation(n) for _ in range(passes - 1)]
    pos_in_pass = [np.empty(n, dtype=np.int64) for _ in range(passes)]
    for p in range(passes):
        pos_in_pass[p][perms[p]] = np.arange(n)

    def block_of(p, i):
        k = k1 * (2 ** p)
        pos = pos_in_pass[p][i]
        start = (pos // k) * k
        return perms[p][start:min(start + k, n)]

    def binary(idx):
        nonlocal leak
        lo = idx
        while len(lo) > 1:
            half = lo[: len(lo) // 2]
            leak += 1
            if parity(a, half) != parity(b, half):
                lo = half
            else:
                lo = lo[len(lo) // 2:]
        return int(lo[0])

    for p in range(passes):
        k = k1 * (2 ** p)
        for start in range(0, n, k):
            blk = perms[p][start:start + k]
            leak += 1
            if parity(a, blk) != parity(b, blk):
                i = binary(blk)
                b[i] ^= 1
                # cascade back through earlier passes
                queue = [(q, i) for q in range(p)]
                while queue:
                    q, j = queue.pop()
                    blk2 = block_of(q, j)
                    leak += 1
                    if parity(a, blk2) != parity(b, blk2):
                        j2 = binary(blk2)
                        b[j2] ^= 1
                        queue.extend((r, j2) for r in range(p + 1) if r != q)
    return b, leak


def toeplitz_hash(bits: np.ndarray, out_len: int, seed: int) -> np.ndarray:
    """out = T * bits (mod 2), T an out_len x n Toeplitz matrix from n+out_len-1
    public random bits (2-universal family). Computed as a convolution."""
    n = len(bits)
    r = np.random.default_rng(seed).integers(0, 2, n + out_len - 1)
    # (T x)_i = sum_j r[i - j + n - 1] x_j  ==  (r * x)[i + n - 1]
    conv = fftconvolve(r.astype(float), bits.astype(float))
    full = np.rint(conv).astype(np.int64)
    return (full[n - 1:n - 1 + out_len] & 1).astype(np.int8)


def text_to_bits(s: str) -> np.ndarray:
    return np.unpackbits(np.frombuffer(s.encode(), dtype=np.uint8)).astype(np.int8)


def bits_to_text(b: np.ndarray) -> str:
    return np.packbits(b.astype(np.uint8)).tobytes().decode(errors="replace")


def run_pipeline(setup: Setup, cfg: MCConfig, message="MPSTME QKD DEMO", eps_pa=1e-10, pe_frac=0.1):
    sim = simulate(setup, cfg)
    rng = np.random.default_rng(cfg.seed + 1)
    kA, kB = sim["keyA"], sim["keyB"]
    n_sift = len(kA)
    res = {k: v for k, v in sim.items() if k not in ("keyA", "keyB")}
    res["n_sifted_signal"] = n_sift
    if n_sift < 200:
        res.update(status="abort: too few sifted bits", final_len=0)
        return res

    # Parameter estimation: reveal a random sample of signal bits
    idx = rng.permutation(n_sift)
    k_pe = max(100, int(pe_frac * n_sift))
    pe, rest = idx[:k_pe], idx[k_pe:]
    e_hat = float((kA[pe] != kB[pe]).mean())
    e_up = wilson_upper(e_hat, k_pe)
    a_key, b_key = kA[rest], kB[rest]
    res.update(qber_sample=e_hat, qber_upper=e_up, true_qber=float((a_key != b_key).mean()))

    # Secret fraction per sifted signal bit
    mu = cfg.mu
    P = [poisson(mu, i) for i in range(3)]
    Qmu = sim["stats"]["signal"]["Q"]
    if cfg.decoy:
        est = decoy_estimate(sim["stats"], mu, cfg.nu)
        e1 = est["e1_U"]
        priv = bb84_priv_1(e1) if cfg.protocol == "bb84" else sarg_priv_1(e1)
        frac = est["single_frac_L"] * priv
        res["decoy"] = est
    else:
        if cfg.protocol == "bb84":
            omega = 1 - (1 - P[0] - P[1]) * 0.5 / Qmu
            frac = omega * bb84_priv_1(min(0.5, e_up / omega)) if omega > 0 else 0.0
        else:
            ymax = 0.25
            omega_abs = Qmu - (1 - sum(P)) * ymax
            if omega_abs <= 0:
                frac = 0.0
            else:
                q2 = min(omega_abs, P[2] * ymax)
                q1 = min(omega_abs - q2, P[1] * ymax)
                e_ut = min(0.5, e_up * Qmu / omega_abs)
                frac = (q1 * sarg_priv_1(e_ut) + q2 * sarg_priv_2(e_ut)) / Qmu
        res["tagging_secret_fraction"] = frac

    # Error correction (Cascade), then verification hash (64 bits)
    b_corr, leak = cascade(a_key, b_key, max(e_hat, 0.005), rng)
    leak += 64
    residual = int((a_key != b_corr).sum())
    n_key = len(a_key)
    final_len = int(np.floor(n_key * frac - leak - 2 * log2(1 / eps_pa)))
    # Explicit security check (necessary condition): the bits hashed away by
    # privacy amplification must cover everything Eve actually knows --
    # the bits she holds with certainty plus everything leaked during EC.
    eve_bits = res["eve_certain_frac"] * n_key
    removed = n_key - max(0, final_len)
    res.update(n_key_before_ec=n_key, ec_leak_bits=leak,
               ec_efficiency=leak / (n_key * float(h2(max(res["true_qber"], 1e-6)))) if res["true_qber"] > 0 else None,
               residual_errors_after_ec=residual, secret_fraction=frac, final_len=max(0, final_len),
               eve_certain_bits=int(round(eve_bits)),
               pa_security_margin_bits=int(round(removed - eve_bits - leak)),
               security_check_pass=(bool(removed - eve_bits - leak >= 0) if final_len > 0 else None))
    if final_len <= 0 or residual > 0:
        res["status"] = "abort: no secret key can be extracted" if final_len <= 0 else "abort: EC failed"
        return res

    seed_pa = int(rng.integers(0, 2**31))
    fa = toeplitz_hash(a_key, final_len, seed_pa)
    fb = toeplitz_hash(b_corr, final_len, seed_pa)
    msg_bits = text_to_bits(message)
    res.update(status="ok", keys_identical=bool((fa == fb).all()),
               eve_certain_frac_before_pa=res["eve_certain_frac"])
    if len(fa) >= len(msg_bits):
        cipher = msg_bits ^ fa[:len(msg_bits)]
        plain = cipher ^ fb[:len(msg_bits)]
        res.update(otp_message=message,
                   otp_cipher_hex=np.packbits(cipher.astype(np.uint8)).tobytes().hex(),
                   otp_decrypted=bits_to_text(plain))
    else:
        res["otp_note"] = f"final key ({len(fa)} bits) shorter than message ({len(msg_bits)} bits)"
    return res


# =====================================================================
# 7. Validation, experiments, figures
# =====================================================================
def validation():
    rows = []
    t_bb = brentq(lambda e: bb84_priv_1(e) - h2(e), 0.01, 0.3)
    t_s1 = brentq(lambda e: sarg_priv_1(e) - h2(e), 0.01, 0.3)
    t_s2 = brentq(lambda e: sarg_priv_2(e) - h2(e), 0.001, 0.2)
    rows += [
        ("BB84 single-photon QBER threshold (one-way)", "11.0%", f"{t_bb*100:.2f}%", "Shor-Preskill 2000"),
        ("SARG04 single-photon threshold (one-way)", "9.68%", f"{t_s1*100:.2f}%", "Tamaki-Lo 2006 / Fung-Tamaki-Lo 2006"),
        ("SARG04 two-photon threshold (one-way)", "2.71%", f"{t_s2*100:.2f}%", "Tamaki-Lo 2006"),
    ]
    d_bb = max_distance(GYS, "bb84", True)
    d_sg = max_distance(GYS, "sarg04", True)
    rows += [
        ("BB84 decoy max distance, GYS", "141.8 km", f"{d_bb:.1f} km", "Fung-Tamaki-Lo 2006"),
        ("SARG04 decoy max distance, GYS", "97.2 km", f"{d_sg:.1f} km", "Fung-Tamaki-Lo 2006"),
    ]
    # Monte-Carlo vs closed form (honest channel)
    for proto in ("bb84", "sarg04"):
        cfg = MCConfig(protocol=proto, n_pulses=600_000, mu=0.5, decoy=False, seed=7)
        s = simulate(DESK, cfg)["stats"]["signal"]
        Q, E, *_ = gain_error(DESK, proto, 0.5)
        rows.append((f"{proto.upper()} gain Q_mu, desk, mu=0.5 (MC vs theory)", f"{Q:.4f}", f"{s['Q']:.4f}", "Fung-Tamaki-Lo Eqs. 20/42"))
        rows.append((f"{proto.upper()} QBER E_mu, desk (MC vs theory)", f"{E*100:.2f}%", f"{s['E']*100:.2f}%", "Fung-Tamaki-Lo Eqs. 21/43"))
    # Ideal intercept-resend
    ideal = replace(DESK, e_d=0.0, p_dark=0.0, eta_bob=1.0, fixed_loss_db=0.0)
    for proto, exp_q in (("bb84", "25.0%"), ("sarg04", "33.3%")):
        cfg = MCConfig(protocol=proto, n_pulses=400_000, mu=1.0, decoy=False, attack="intercept", seed=11)
        s = simulate(ideal, cfg)["stats"]["signal"]
        rows.append((f"{proto.upper()} intercept-resend QBER (ideal channel)", exp_q, f"{s['E']*100:.2f}%", "textbook / SARG04 analysis"))
    return rows, {"bb84_decoy_km": d_bb, "sarg04_decoy_km": d_sg, "t_bb84": t_bb, "t_sarg1": t_s1, "t_sarg2": t_s2}


def fig_keyrate(path):
    dist = np.linspace(0, 150, 76)
    curves = {
        "BB84, no decoy (GLLP)": ("bb84", False, "#b3691a", "--"),
        "BB84 + decoy states": ("bb84", True, "#b3691a", "-"),
        "SARG04, no decoy (tagging bound)": ("sarg04", False, "#1f8f4e", "--"),
        "SARG04 + decoy states": ("sarg04", True, "#1f8f4e", "-"),
    }
    out = {}
    plt.figure(figsize=(7.6, 5))
    for label, (p, d, col, ls) in curves.items():
        r = [best_rate(replace(GYS, distance_km=L), p, d)[0] for L in dist]
        out[label] = r
        rr = np.array(r, dtype=float)
        rr[rr <= 0] = np.nan
        plt.semilogy(dist, rr, ls, color=col, lw=2, label=label)
    plt.xlabel("Fibre distance (km)")
    plt.ylabel("Secret key rate (bits per pulse)")
    plt.title("Asymptotic key rate vs distance, GYS parameters\n(optimal mu at each distance)")
    plt.grid(alpha=0.3, which="both")
    plt.legend(fontsize=8.5)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return {"distance_km": dist.tolist(), **{k: v for k, v in out.items()}}


def fig_pns(path):
    mus = [0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    setup = replace(GYS, distance_km=25.0)
    data = {"mu": mus, "bb84": [], "sarg04": []}
    for proto in ("bb84", "sarg04"):
        for m in mus:
            cfg = MCConfig(protocol=proto, n_pulses=3_000_000, mu=m, decoy=False, attack="pns", seed=5)
            data[proto].append(simulate(setup, cfg)["eve_certain_frac"])
    plt.figure(figsize=(7, 4.6))
    plt.plot(mus, data["bb84"], "o-", color="#b3691a", lw=2, label="BB84")
    plt.plot(mus, data["sarg04"], "s-", color="#1f8f4e", lw=2, label="SARG04")
    plt.xlabel("Mean photon number mu")
    plt.ylabel("Fraction of sifted key Eve knows with certainty")
    plt.title("Photon-number-splitting attack, 25 km fibre (no decoy states)\nEve: QND counting + optimal USD on stored photons")
    plt.ylim(0, 1.02)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return data


def fig_photons(path, mus=(0.1, 0.5, 1.0)):
    ns = np.arange(0, 6)
    w = 0.26
    plt.figure(figsize=(7, 4.2))
    cols = ["#9bbf9f", "#1f8f4e", "#0d4d2a"]
    table = {}
    for i, m in enumerate(mus):
        p = [poisson(m, k) for k in ns]
        table[str(m)] = {"P0": p[0], "P1": p[1], "P>=2": 1 - p[0] - p[1]}
        plt.bar(ns + (i - 1) * w, p, w, color=cols[i], label=f"mu = {m}")
    plt.xlabel("Photons in a pulse (n)")
    plt.ylabel("P(n) = e^-mu mu^n / n!")
    plt.title("Weak coherent pulse photon statistics")
    plt.legend()
    plt.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return table


def fig_decoy(path, results):
    labels = ["BB84\nno attack", "BB84\nPNS", "SARG04\nno attack", "SARG04\nPNS"]
    true_v = [results[k]["true_Y1_signal"] for k in ("bb84_none", "bb84_pns", "sarg04_none", "sarg04_pns")]
    est_v = [results[k]["decoy"]["Y1_L"] for k in ("bb84_none", "bb84_pns", "sarg04_none", "sarg04_pns")]
    x = np.arange(4)
    plt.figure(figsize=(7, 4.4))
    plt.bar(x - 0.18, true_v, 0.36, color="#9bbf9f", label="True single-photon yield Y1 (simulator)")
    plt.bar(x + 0.18, est_v, 0.36, color="#1f8f4e", label="Decoy-state lower bound Y1_L (what Alice & Bob see)")
    plt.xticks(x, labels)
    plt.ylabel("Single-photon yield")
    plt.title("Decoy states expose the PNS attack, 25 km fibre")
    plt.legend(fontsize=8.5)
    plt.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def fmt_pipeline(r):
    st = r["stats"]["signal"]
    line = (f"  sifted {r['n_sifted_signal']:>6}  QBER {st['E']*100:5.2f}%  "
            f"Eve-certain {r['eve_certain_frac']*100:5.1f}%  ")
    if "decoy" in r:
        line += f"Y1_L {r['decoy']['Y1_L']:.4f} (true {r['true_Y1_signal']:.4f})  "
    line += f"secret frac {r.get('secret_fraction', 0):.3f}  final key {r.get('final_len', 0):>6} bits  "
    if "security_check_pass" in r:
        sc = r["security_check_pass"]
        line += "sec-check " + ("n/a " if sc is None else ("PASS" if sc else "FAIL")) + "  "
    line += f"[{r['status']}]"
    return line


def main():
    print("=" * 78)
    print("QKD model v3 -- validation against published results")
    print("=" * 78)
    rows, vsum = validation()
    print(f"{'Check':<58}{'Literature':>12}{'This model':>12}")
    for c, lit, ours, src in rows:
        print(f"{c:<58}{lit:>12}{ours:>12}   [{src}]")

    print("\nDesk rig (520 nm, 1 m free space, Si-SPAD), 400k pulses, decoy states ON")
    results = {}
    for proto in ("bb84", "sarg04"):
        for att in ("none", "intercept", "pns"):
            r = run_pipeline(DESK, MCConfig(protocol=proto, attack=att, decoy=True))
            results[f"desk_{proto}_{att}"] = r
            print(f"{proto.upper():<7}{att:<10}" + fmt_pipeline(r))
    ok = results["desk_sarg04_none"]
    if ok.get("otp_decrypted"):
        print(f"\n  OTP demo (SARG04 key): '{ok['otp_message']}' -> cipher {ok['otp_cipher_hex']} -> Bob decrypts '{ok['otp_decrypted']}'")

    fib = replace(GYS, distance_km=25.0)
    mu_opt = {p: best_rate(fib, p, True)[1] for p in ("bb84", "sarg04")}
    print(f"\n25 km fibre (GYS), 20M pulses, decoy states ON, each protocol at its optimal mu "
          f"(BB84 {mu_opt['bb84']:.2f}, SARG04 {mu_opt['sarg04']:.2f})")
    for proto in ("bb84", "sarg04"):
        for att in ("none", "pns"):
            r = run_pipeline(fib, MCConfig(protocol=proto, attack=att, decoy=True, n_pulses=20_000_000,
                                           mu=mu_opt[proto]))
            results[f"{proto}_{att}"] = r
            print(f"{proto.upper():<7}{att:<10}" + fmt_pipeline(r))
    print("  Same PNS attack WITHOUT decoy states (GLLP / tagging bounds, same mu):")
    for proto in ("bb84", "sarg04"):
        r = run_pipeline(fib, MCConfig(protocol=proto, attack="pns", decoy=False, n_pulses=20_000_000,
                                       mu=mu_opt[proto]))
        results[f"{proto}_pns_nodecoy"] = r
        print(f"{proto.upper():<7}{'pns/noDEC':<10}" + fmt_pipeline(r))

    print("\nFigures...")
    kr = fig_keyrate("fig_keyrate_vs_distance.png")
    pns = fig_pns("fig_pns_eve_knowledge.png")
    ph = fig_photons("fig_photon_statistics.png")
    fig_decoy("fig_decoy_detection.png", results)
    print("  saved fig_keyrate_vs_distance.png, fig_pns_eve_knowledge.png, fig_photon_statistics.png, fig_decoy_detection.png")

    # max distances without decoys (for the report)
    vsum["bb84_gllp_km"] = max_distance(GYS, "bb84", False)
    vsum["sarg04_nodecoy_km"] = max_distance(GYS, "sarg04", False)
    low_ed = replace(GYS, e_d=0.01)
    vsum["low_ed_bb84_gllp_km"] = max_distance(low_ed, "bb84", False)
    vsum["low_ed_sarg04_nodecoy_km"] = max_distance(low_ed, "sarg04", False)
    print(f"\nMax distance (GYS): BB84-GLLP {vsum['bb84_gllp_km']:.1f} km | SARG04 no-decoy {vsum['sarg04_nodecoy_km']:.1f} km | "
          f"BB84-decoy {vsum['bb84_decoy_km']:.1f} km | SARG04-decoy {vsum['sarg04_decoy_km']:.1f} km")
    print(f"Max distance (GYS but e_d = 1%): BB84-GLLP {vsum['low_ed_bb84_gllp_km']:.1f} km | SARG04 no-decoy {vsum['low_ed_sarg04_nodecoy_km']:.1f} km")

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    with open("results.json", "w") as fh:
        json.dump(clean({"validation": rows, "summary": vsum, "runs": results,
                         "keyrate_curves": kr, "pns_sweep": pns, "photon_stats": ph}), fh, indent=1)
    print("Saved results.json")


if __name__ == "__main__":
    main()
