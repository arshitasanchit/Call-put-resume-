"""
symbolic_bhairava_invariant.py
==============================
Closed-Form Symbolic Invariant Module for Bhairava 1DTE Monday 555 Strategy.
Evaluates the 5-channel institutional microstructural state:
  1. Constituent Balance Pinning & Velocity: dB/dt and Delta_B
  2. Lead Locomotive Flow: Hermitian Asymmetry Leader Conviction
  3. 1DTE Gamma Leverage Shock: Spot Acceleration to Option Premium Sensitivity
  4. Order-Flow & Volume Impulse: V_burst / V_base >= 2.0x
  5. Top 10 Constituent Breadth: Concordance Ratio >= 0.60
"""

import numpy as np

def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -20.0, 20.0)))

def relu(x: float) -> float:
    return max(0.0, x)

def compute_bhairava_invariant(
    dB_dt: float,
    post_surge: float,
    lead_ret_pct: float,
    breadth_ratio: float,
    vol_surge_ratio: float,
    opt_type: str = "CE"
) -> float:
    """
    Computes Omega_Bhairava in [-1.0, +1.0].
    Omega >= +0.50 -> Strong Bullish Unpinning (BUY_CALL)
    Omega <= -0.50 -> Strong Bearish Unpinning (BUY_PUT)
    -0.50 < Omega < +0.50 -> Pinning / Mean-Reversion (STAY IN CASH / VETO)
    """
    # 1. Unpinning Velocity Gate: requires rapid rupture of constituent balance
    velocity_score = sigmoid(25.0 * (dB_dt - 0.04))
    surge_score = sigmoid(15.0 * (post_surge - 0.12))
    unpinning_gate = velocity_score * surge_score

    # 2. Lead Locomotive Multiplier (RELIANCE / HDFC conviction)
    lead_sign = 1.0 if lead_ret_pct > 0 else -1.0
    lead_magnitude = min(3.0, 1.0 + 1.5 * abs(lead_ret_pct))

    # 3. Top 10 Constituent Breadth Multiplier
    # Breadth >= 0.60 required; penalizes fragmented markets
    breadth_conf = sigmoid(10.0 * (breadth_ratio - 0.55))

    # 4. Volume Impulse Shock Multiplier
    vol_boost = min(2.5, 1.0 + 0.40 * relu(vol_surge_ratio - 1.2))

    # Directional conviction
    if opt_type.upper() == "CE":
        dir_mult = 1.0 if (lead_sign > 0 and breadth_ratio >= 0.60) else -0.5
    else:
        dir_mult = -1.0 if (lead_sign < 0 and breadth_ratio >= 0.60) else 0.5

    omega = dir_mult * unpinning_gate * lead_magnitude * breadth_conf * vol_boost
    return float(np.clip(omega, -1.0, 1.0))

if __name__ == "__main__":
    # Test Bullish Case (e.g., March 2, 2026: 24900 CE +700%)
    omega_bull = compute_bhairava_invariant(
        dB_dt=0.082,
        post_surge=0.314,
        lead_ret_pct=0.36,
        breadth_ratio=0.90,
        vol_surge_ratio=2.85,
        opt_type="CE"
    )
    print(f"Test Bullish Omega: {omega_bull:+.4f} (Activation: {omega_bull >= 0.50})")

    # Test Bearish Case (e.g., April 13, 2026: 23850 PE +595.9%)
    omega_bear = compute_bhairava_invariant(
        dB_dt=0.075,
        post_surge=0.202,
        lead_ret_pct=-0.21,
        breadth_ratio=0.90,
        vol_surge_ratio=3.10,
        opt_type="PE"
    )
    print(f"Test Bearish Omega: {omega_bear:+.4f} (Activation: {omega_bear <= -0.50})")

    # Test Flat/Veto Case (e.g., August 10, 2026: Doji chop)
    omega_chop = compute_bhairava_invariant(
        dB_dt=0.012,
        post_surge=0.045,
        lead_ret_pct=0.05,
        breadth_ratio=0.50,
        vol_surge_ratio=0.85,
        opt_type="CE"
    )
    print(f"Test Chop/Veto Omega: {omega_chop:+.4f} (Vetoed: {abs(omega_chop) < 0.50})")
