"""線形動的システムによる日本の人口予測（2020年基準）

data/ にある公表値（年齢各歳別人口，5歳階級別の出生数・死亡数）から
年齢別の出生率・死亡率を求め，人口動態モデル x_{t+1} = A x_t で将来の人口を予測する．

    python population_model.py

出力（output/ に保存）
    japan_data.csv                 年齢，人口，推計出生数，出生率，推計死亡数，死亡率
    population_2020.png            2020年の年齢別人口
    birth_rate_2020.png            年齢別出生率
    death_rate_2020.png            年齢別死亡率
    pred_population_2030.png       2030年の予測
    pred_population_2050.png       2050年の予測（2020年と重ねて表示）

必要なライブラリ：numpy，pandas，matplotlib
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "output"
N = 100        # 0〜99歳
YEAR = 2020    # 基準年


# ------------------------------------------------------------
# 1. データの読み込み
# ------------------------------------------------------------
pop = pd.read_csv(DATA / "population.csv", header=None, names=["年齢", "人口"])
assert list(pop["年齢"]) == list(range(N))
x0 = pop["人口"].to_numpy(float)                                   # (x0)_i：(i-1)歳の人口

births = pd.read_csv(DATA / "birth.csv")["出生数"].to_numpy(float)  # 母の年齢 10〜14歳 … 50〜54歳の9階級
deaths = pd.read_csv(DATA / "death.csv")["死亡数"].to_numpy(float)  # 0〜4歳 … 95〜99歳の20階級
assert len(births) == 9 and len(deaths) == N // 5


# ------------------------------------------------------------
# 2. 出生率・死亡率
#    階級ごとに「階級の出生数（死亡数）÷ 階級の人口」を求め，
#    階級に含まれる5つの年齢に同じ値を割り当てる．
# ------------------------------------------------------------
bin_pop = x0.reshape(-1, 5).sum(axis=1)       # 5歳階級ごとの人口（20階級）

b = np.zeros(N)
b[10:55] = np.repeat(births / bin_pop[2:11], 5)   # 「14歳以下」は10〜14歳，「50歳以上」は50〜54歳として扱う
d = np.repeat(deaths / bin_pop, 5)

# 確認：各歳の推計値を階級ごとに足すと，元の出生数・死亡数に戻る
assert np.allclose((b * x0)[10:55].reshape(-1, 5).sum(axis=1), births)
assert np.allclose((d * x0).reshape(-1, 5).sum(axis=1), deaths)


# ------------------------------------------------------------
# 3. 行列 A：1行目が出生率，その下の副対角が生存率 1 - d_i
# ------------------------------------------------------------
A = np.zeros((N, N))
A[0, :] = b
A[1:, :-1] = np.diag(1 - d[:-1])   # 99歳の人は翌年のモデルから外れる


def predict(x, years):
    """x_{t+1} = A x_t を years 回くり返す．"""
    for _ in range(years):
        x = A @ x
    return x


x2030 = predict(x0, 10)
x2050 = predict(x0, 30)


# ------------------------------------------------------------
# 4. 保存と図
# ------------------------------------------------------------
OUT.mkdir(exist_ok=True)
pd.DataFrame({
    "年齢": np.arange(N),
    "人口": x0.astype(int),
    "推計出生数": (b * x0).round(1),
    "出生率": b.round(8),
    "推計死亡数": (d * x0).round(1),
    "死亡率": d.round(8),
}).to_csv(OUT / "japan_data.csv", index=False)


def step_plot(series, filename, ylabel=None, title=None, labels=None, size=(4.8, 4.0)):
    """年齢 i〜i+1 の区間に値を描く階段状のグラフ．"""
    ages = np.arange(N + 1)
    fig, ax = plt.subplots(figsize=size)
    for k, values in enumerate(series):
        label = labels[k] if labels else None
        ax.step(ages, np.append(values, values[-1]), where="post", linewidth=1.2, label=label,
                color="blue" if k == 0 else "gray")
    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 10))
    ax.set_xlabel("Age")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if labels:
        ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=150)
    plt.close(fig)


step_plot([x0 / 1e6], "population_2020.png", ylabel="Population (millions)")
step_plot([100 * b], "birth_rate_2020.png", title="Approximate birth rate (%)", size=(3.7, 3.7))
step_plot([100 * d], "death_rate_2020.png", title="Death rate (%)", size=(3.7, 3.7))
step_plot([x2030 / 1e6], "pred_population_2030.png", ylabel="Population (millions)")
step_plot([x2050 / 1e6, x0 / 1e6], "pred_population_2050.png", ylabel="Population (millions)",
          labels=["2050 (prediction)", "2020"])


# ------------------------------------------------------------
# 5. 結果の表示
# ------------------------------------------------------------
print("階級別の出生率・死亡率（%）")
for k in range(N // 5):
    print(f"  {5 * k:2d}〜{5 * k + 4:2d}歳：出生率 {100 * b[5 * k]:6.3f}  死亡率 {100 * d[5 * k]:7.3f}")
print(f"2 × (1^T b)（合計特殊出生率の近似）：{2 * b.sum():.3f}")
for year, x in [(YEAR, x0), (2030, x2030), (2050, x2050)]:
    print(f"{year}年：総人口 {x.sum() / 1e6:6.2f} 百万人，0〜17歳 {x[:18].sum() / 1e6:5.2f} 百万人，"
          f"65歳以上 {x[65:].sum() / 1e6:5.2f} 百万人")
