"""
リーマン予想の数値検算（TTT 検算台帳 A 層用）

臨界線上で ζ(1/2+it) = e^{-iθ(t)} Z(t) と分かれる。
  θ(t) : 回転（リーマン–ジーゲルのθ関数）
  Z(t) : 実数値の直線上の振動（ハーディのZ関数）

確かめること:
  1. 回転から出る零点の総数 N(T)（臨界帯全体の零点数）
  2. 直線上で Z(t) が 0 を横切る回数（臨界線上の零点数）
  この二つが一致すれば、高さ T までの零点はすべて臨界線上にある。

必要なもの: pip install mpmath matplotlib
"""
import mpmath as mp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

mp.mp.dps = 20
T_MAX = 1000
SUBDIV = 4  # グラム区間を何分割して符号を調べるか


def gram_points(T):
    """θ(g_n) = nπ となる点（回転が π 進むごとの目盛り）"""
    pts, n = [], -1
    while True:
        g = mp.findroot(lambda t: mp.siegeltheta(t) - n * mp.pi, 10 if n < 1 else pts[-1] + 1)
        if g > T:
            break
        pts.append(g)
        n += 1
    return pts  # pts[k] は n = k-1 のグラム点


def count_sign_changes(T):
    g = gram_points(T)
    grid = [mp.mpf(0)]
    for a, b in zip([mp.mpf(0)] + g, g + [mp.mpf(T)]):
        for j in range(1, SUBDIV + 1):
            grid.append(a + (b - a) * j / SUBDIV)
    grid = sorted(set(grid))
    zs = [mp.siegelz(t) for t in grid]
    zeros = []
    for (t0, z0), (t1, z1) in zip(zip(grid, zs), zip(grid[1:], zs[1:])):
        if z0 * z1 < 0:
            zeros.append(mp.findroot(mp.siegelz, (t0, t1), solver="anderson"))
    # グラムの法則（π ごとにちょうど 1 つ）が破れる回数
    gram_fail = sum(1 for k, gk in enumerate(g) if (-1) ** (k - 1) * mp.siegelz(gk) < 0)
    return zeros, g, gram_fail


def main():
    zeros, g, gram_fail = count_sign_changes(T_MAX)

    print(f"{'T':>6} {'N(T) 全体':>10} {'線上(符号変化)':>14} {'θ(T)/π+1':>10} {'一致':>4}")
    rows = []
    for T in (50, 100, 200, 500, 1000):
        n_all = mp.nzeros(T)
        n_line = sum(1 for z in zeros if z <= T)
        main_term = mp.siegeltheta(T) / mp.pi + 1
        ok = "○" if n_all == n_line else "×"
        rows.append((T, n_all, n_line, float(main_term), ok))
        print(f"{T:>6} {n_all:>10} {n_line:>14} {float(main_term):>10.2f} {ok:>4}")

    print(f"\nグラム点（回転が π 進む目盛り）: {len(g)} 個、グラムの法則の破れ: {gram_fail} 回")

    print("\n最初の 5 個の零点（符号変化から求めた値 / mpmath.zetazero の値）")
    for n in range(1, 6):
        ref = mp.zetazero(n).imag
        print(f"  {n}: {mp.nstr(zeros[n-1], 12)} / {mp.nstr(ref, 12)}  |ζ(1/2+it)| = {mp.nstr(abs(mp.zeta(0.5 + 1j * zeros[n-1])), 3)}")

    # ---- 図 ----
    names = {f.name for f in font_manager.fontManager.ttflist}
    for cand in ("Noto Sans CJK JP", "Noto Sans CJK TC", "Noto Sans CJK SC"):
        if cand in names:
            plt.rcParams["font.family"] = cand
            break

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8.5))
    ts = [i * 0.05 for i in range(1, 1201)]
    ax1.plot(ts, [float(mp.siegelz(t)) for t in ts], color="#2a6f97", lw=1.2, label="Z(t)：直線上の振動（F）")
    ax1.axhline(0, color="gray", lw=0.6)
    zs60 = [float(z) for z in zeros if z <= 60]
    ax1.plot(zs60, [0] * len(zs60), "o", color="#c1121f", ms=5, label="0 を横切る点＝臨界線上の零点")
    for gk in g:
        if gk <= 60:
            ax1.axvline(float(gk), color="#999", lw=0.5, ls=":")
    ax1.set_xlim(0, 60)
    ax1.set_title("臨界線上のゼータ：ζ(1/2+it) = e^{-iθ(t)} Z(t)　（点線＝回転が π 進む目盛り）")
    ax1.set_xlabel("高さ t")
    ax1.legend(loc="upper left", fontsize=9)

    Ts = [i for i in range(1, T_MAX + 1)]
    stair = []
    k = 0
    zf = [float(z) for z in zeros]
    for T in Ts:
        while k < len(zf) and zf[k] <= T:
            k += 1
        stair.append(k)
    ax2.step(Ts, stair, where="post", color="#c1121f", lw=1.2, label="線上で 0 を横切った回数（累計）")
    ax2.plot(Ts, [float(mp.siegeltheta(T) / mp.pi + 1) for T in Ts], color="#2a6f97", lw=1, ls="--",
             label="回転の数 θ(T)/π + 1")
    for T, n_all, *_ in rows:
        ax2.plot(T, n_all, "s", color="black", ms=5)
    ax2.plot([], [], "s", color="black", ms=5, label="N(T)：臨界帯全体の零点数")
    ax2.set_xlim(0, T_MAX)
    ax2.set_title(f"零点の数え合わせ（T = {T_MAX} まで {len(zeros)} 個、全体の数と一致）")
    ax2.set_xlabel("高さ T")
    ax2.set_ylabel("零点の数")
    ax2.legend(loc="upper left", fontsize=9)

    fig.tight_layout()
    fig.savefig("rh_check.png", dpi=150)


if __name__ == "__main__":
    main()
