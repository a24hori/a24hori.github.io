---
title: 線形動的システムによる日本の人口予測
noindex: true
---

## 線形動的システムによる日本の人口予測（2020年基準）

<style>
  .card table { border-collapse: collapse; margin: 0.8em 0 1.2em; font-size: 0.92rem; }
  .card th, .card td { border: 1px solid #cbd5e0; padding: 4px 10px; text-align: left; vertical-align: top; }
  .card th { background: #edf2f7; }
  .card pre { background: #f7fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 12px 14px; overflow-x: auto; margin: 0.6em 0 1.2em; font-size: 0.85rem; line-height: 1.5; }
  .card code { font-family: SFMono-Regular, Menlo, Consolas, monospace; }
  .card p code, .card li code, .card td code { background: #edf2f7; padding: 1px 4px; border-radius: 3px; font-size: 0.88em; }
  .card img { max-width: 100%; height: auto; }
  .card .katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
  .fig-row { display: flex; flex-wrap: wrap; gap: 16px; margin: 0.6em 0 1.2em; }
  .fig-row figure { flex: 1 1 260px; margin: 0; text-align: center; }
  .card figcaption { font-size: 0.85rem; color: #4a5568; }
  section[data-section="前提と限界"] ul { list-style: disc; padding-left: 1.4em; }
  section[data-section="前提と限界"] ul li { border-bottom: none; padding: 3px 0; }
  .card p { text-indent: 1em; }
  .card p .katex, .card p .katex-display { text-indent: 0; }
  .card .katex-display + p { text-indent: 0; }  /* 別行立て数式の直後は文の続きなので字下げしない */
  .card figure.single { max-width: 480px; margin: 0.6em auto 1.2em; text-align: center; }
</style>

演習2の講義「線形動的システム」で扱った人口動態モデルについて，スライドの図を作ったプログラムと，公表されている統計データの加工方法をまとめます．
記号は講義資料に合わせています．

- プログラム一式（プログラム・元データ・出力，ZIP）：[population_dynamics_japan2020.zip](./population_dynamics/population_dynamics_japan2020.zip)
- プログラム単体：[population_model.py](./population_dynamics/population_model.py)
- 計算した出生率・死亡率の表：[japan_data.csv](./population_dynamics/japan_data.csv)

## モデル

$ x_t \in \mathbb{R}^{100} $ を年 $ t $ の基準日の人口とし， $ (x_t)_i $ を $ (i-1) $ 歳（満年齢）の人口とします（0歳から99歳まで）．
また， $ b \in \mathbb{R}^{100} $ を出生率， $ d \in \mathbb{R}^{100} $ を死亡率とします．

- $ b_i $ ：年 $ t $ に $ (i-1) $ 歳の人1人あたりが，その1年間に産む子どもの数
- $ d_i $ ：年 $ t $ に $ (i-1) $ 歳の人が，その後1年間に死亡する割合

基準日から翌年の基準日までの1年間に，全員が1歳年をとり，一部が死亡し，子どもが生まれます（移民は無視します）．
翌年の0歳人口はこの1年間に生まれた子どもの数，翌年の $ i $ 歳人口は今年 $ (i-1) $ 歳の人のうち1年間生き残った人なので，

$$
(x_{t+1})_1 = b_1 (x_t)_1 + \cdots + b_{100} (x_t)_{100} = b^\top x_t, \qquad
(x_{t+1})_{i+1} = (1-d_i)(x_t)_i, \quad i=1,\dots,99
$$

です．行列で書くと，線形時不変動的システム $ x_{t+1} = A x_t ,\ t=1,2,\dots $ になります．

$$
A =
\begin{bmatrix}
b_1 & b_2 & b_3 & \cdots & b_{98} & b_{99} & b_{100} \\
1-d_1 & 0 & 0 & \cdots & 0 & 0 & 0 \\
0 & 1-d_2 & 0 & \cdots & 0 & 0 & 0 \\
\vdots & \vdots & \vdots & \ddots & \vdots & \vdots & \vdots \\
0 & 0 & 0 & \cdots & 1-d_{98} & 0 & 0 \\
0 & 0 & 0 & \cdots & 0 & 1-d_{99} & 0
\end{bmatrix}
$$

<div class="new-paragraph"></div>

最終列は1行目以外0なので，今年99歳の人は翌年100歳となり，モデルから外れます．
出生率 $ b $ と死亡率 $ d $ は実際には年によって変わりますが，ここでは2020年の値のまま一定と仮定します．
2020年を $ t=1 $ とすると，2030年の予測は $ x_{11} = A^{10} x_1 $ ，2050年の予測は $ x_{31} = A^{30} x_1 $ です．

## 元データ

| ファイル | 内容 | 出典 |
| --- | --- | --- |
| `data/population.csv` | 2020年10月1日現在の年齢各歳別人口（0〜99歳） | 総務省統計局「令和2年国勢調査」（『第72回 日本統計年鑑』表2-5「年齢別人口」） |
| `data/birth.csv` | 2020年の母の年齢（5歳階級）別出生数 | 厚生労働省「令和2年（2020）人口動態統計（確定数）の概況」第4表 |
| `data/death.csv` | 2020年の年齢（5歳階級）別死亡数（0〜99歳） | 厚生労働省「人口動態統計」（『第72回 日本統計年鑑』表2-20「年齢別死亡数及び死亡率」の男女の和） |

- [日本統計年鑑 第2章 人口・世帯](https://www.stat.go.jp/data/nenkan/72nenkan/02.html)
- [人口動態統計（確定数）の概況（令和2年）](https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei20/index.html)

人口は外国人を含む総人口，出生数・死亡数は日本における日本人の数で，対象がわずかに異なります．
年齢不詳の人（人口・死亡数）と100歳以上の人は使っていません．
そのため，0〜99歳の人口の合計は1億2313万人で，国勢調査の総人口（1億2615万人）より少なくなっています．

## データの加工：出生率と死亡率の求め方

人口は1歳ごとに公表されていますが，出生数と死亡数は5歳ごとの階級でしか公表されていません．
そのままでは各年齢の $ b_i $ と $ d_i $ が決まらないので，階級ごとに率を求め，その階級に含まれる5つの年齢に同じ値を割り当てます．


この割り当てを式で書くために，階級を表す記号を導入します．
$ k=1,\dots,20 $ に対し，階級 $ k $ を $ 5(k-1) $ 歳から $ 5k-1 $ 歳までとし（例： $ k=7 $ は30〜34歳），その年齢に対応する添字の集合を $ I_k = \lbrace 5k-4, \dots, 5k \rbrace $ とします．
2020年の人口 $ x_1 $ から，階級 $ k $ の人口を $ P_k = \sum_{i \in I_k} (x_1)_i $ とし，公表されている階級 $ k $ の出生数を $ B_k $ ，死亡数を $ D_k $ とします．
このとき， $ i \in I_k $ に対して

$$
b_i = \frac{B_k}{P_k}, \qquad d_i = \frac{D_k}{P_k}
$$

とします．出生率の分母は，母親の年齢階級に属する人口（男女計）です．
出生数の「14歳以下」は10〜14歳（ $ k=3 $ ），「50歳以上」は50〜54歳（ $ k=11 $ ）の階級として扱い，それ以外の年齢の出生率は0とします．


こうして求めた率に各年齢の人口を掛けて階級ごとに足すと，

$$
\sum_{i \in I_k} b_i (x_1)_i = \frac{B_k}{P_k} \sum_{i \in I_k} (x_1)_i = B_k, \qquad
\sum_{i \in I_k} d_i (x_1)_i = D_k
$$

となり，元の出生数・死亡数に戻ります（プログラムの中でも確かめています）．
また，死亡率は日本統計年鑑 表2-20 の年齢階級別死亡率とほぼ一致します（例：90〜94歳 13.8%，95〜99歳 24.2%．公表値は 13.6%，23.9%）．


階級の出生数・死亡数を5で割り，それを各年齢の人口で割る方法もあります．
しかし高齢の階級では年齢とともに人口が大きく減るため，この方法では階級の後半の死亡率が過大に，前半が過小になります（94歳で約22%，95歳で約14%のように，階級の境目で値が逆転します）．
そのため，ここでは上の方法を使っています．

### 合計特殊出生率との関係

男女の人数が等しいと仮定すると， $ (i-1) $ 歳の女性1人あたりの出生数は $ 2b_i $ です．
これを全年齢で足した $ 2 \times (1^\top b) $ は，女性1人が生涯に産む子どもの数の平均，つまり合計特殊出生率の近似になります．
このデータでは $ 2 \times (1^\top b) = 1.282 $ です．
厚生労働省が公表した2020年の合計特殊出生率（1.33）より少し小さいのは，分母に男女計・外国人を含む人口を使っていることなどによります．

## プログラム

Python 3 と numpy・pandas・matplotlib が必要です．
ZIP を展開したフォルダで次を実行すると，`output/` に出生率・死亡率の表（`japan_data.csv`）と図5点が作られ，予測結果が表示されます．

```bash
python population_model.py
```

以下はプログラムの主要部分です（全体は [population_model.py](./population_dynamics/population_model.py)）．
NumPy の配列は0から数えるので，配列の要素 `x0[i-1]` が講義の記号の $ (x_1)_i $ に当たります．

### 1. データの読み込み

```python
pop = pd.read_csv(DATA / "population.csv", header=None, names=["年齢", "人口"])
x0 = pop["人口"].to_numpy(float)                                   # 2020年の人口 x_1

births = pd.read_csv(DATA / "birth.csv")["出生数"].to_numpy(float)  # 母の年齢 10〜14歳 … 50〜54歳の9階級
deaths = pd.read_csv(DATA / "death.csv")["死亡数"].to_numpy(float)  # 0〜4歳 … 95〜99歳の20階級
```

### 2. 出生率・死亡率

`x0.reshape(-1, 5).sum(axis=1)` が階級ごとの人口 $ P_1, \dots, P_{20} $ ，`np.repeat(..., 5)` が「階級の値を5つの年齢に割り当てる」操作です．

```python
bin_pop = x0.reshape(-1, 5).sum(axis=1)           # 5歳階級ごとの人口 P_k（20階級）

b = np.zeros(N)
b[10:55] = np.repeat(births / bin_pop[2:11], 5)   # 10〜54歳（k=3,...,11）に B_k / P_k
d = np.repeat(deaths / bin_pop, 5)                # 全年齢に D_k / P_k

# 確認：各歳の推計値を階級ごとに足すと，元の出生数・死亡数に戻る
assert np.allclose((b * x0)[10:55].reshape(-1, 5).sum(axis=1), births)
assert np.allclose((d * x0).reshape(-1, 5).sum(axis=1), deaths)
```

### 3. 行列 A と予測

```python
A = np.zeros((N, N))
A[0, :] = b                        # 1行目：出生
A[1:, :-1] = np.diag(1 - d[:-1])   # 対角の1つ下：1歳年をとって生き残る（99歳の人は外れる）

def predict(x, years):
    """x_{t+1} = A x_t を years 回くり返す．"""
    for _ in range(years):
        x = A @ x
    return x

x2030 = predict(x0, 10)   # x_11 = A^10 x_1
x2050 = predict(x0, 30)   # x_31 = A^30 x_1
```

## 結果

| 年 | 総人口（0〜99歳） | 0〜17歳 | 65歳以上 |
| --- | --- | --- | --- |
| 2020年（データ） | 1億2313万人 | 1826万人 | 3526万人 |
| 2030年（予測） | 1億1572万人 | 1542万人 | 3584万人 |
| 2050年（予測） | 9441万人 | 1192万人 | 3510万人 |

<div class="fig-row">
<figure><img src="./population_dynamics/imgs/population_2020.png" alt="2020年の年齢別人口"><figcaption>2020年の年齢別人口（縦軸：100万人，横軸：年齢）</figcaption></figure>
<figure><img src="./population_dynamics/imgs/pred_population_2030.png" alt="2030年の予測"><figcaption>2030年の予測（縦軸：100万人，横軸：年齢）</figcaption></figure>
</div>

<div class="fig-row">
<figure><img src="./population_dynamics/imgs/birth_rate_2020.png" alt="年齢別出生率"><figcaption>2020年の出生率（%）</figcaption></figure>
<figure><img src="./population_dynamics/imgs/death_rate_2020.png" alt="年齢別死亡率"><figcaption>2020年の死亡率（%）</figcaption></figure>
</div>

<figure class="single"><img src="./population_dynamics/imgs/pred_population_2050.png" alt="2050年の予測と2020年の比較"><figcaption>2050年の予測（青）と2020年（灰）</figcaption></figure>

出生率と死亡率が2020年のまま続くと，30年後には総人口が約2900万人減り，特に子どもの数が大きく減ります．

## 前提と限界

- **出生率・死亡率は2020年の値で一定とし**，将来の変化は考えていません．
- 移民（国外との人の出入り）は考えていません．入力をもつ線形動的システム $ x_{t+1} = A x_t + B u_t $ に拡張すれば，入力 $ u_t $ で移民を表せます．
- 生まれてから10月1日（国勢調査の基準日）までに亡くなる乳児の分は区別していません．
- 100歳以上の人口と年齢不詳の人は含みません．

## 出典表記と参考文献

このページのデータは，総務省統計局『第七十二回日本統計年鑑 令和5年』第2章の表2-5「年齢別人口」（原資料：総務省統計局「令和2年国勢調査」）と表2-20「年齢別死亡数及び死亡率」（原資料：厚生労働省「人口動態統計」）[1]，および厚生労働省「令和2年（2020）人口動態統計（確定数）の概況」の第4表 [2] を加工して作成しました．
2020年の合計特殊出生率の公表値（1.33）は [2] によります．
モデルの考え方は，文献 [3] の 9.2節（米国の人口の例）にならっています．

### 参考文献

- [1] 総務省統計局：「第七十二回日本統計年鑑 令和5年 第2章 人口・世帯」，<https://www.stat.go.jp/data/nenkan/72nenkan/02.html> （閲覧日：2026年12月21日）．
- [2] 厚生労働省：「令和2年（2020）人口動態統計（確定数）の概況」，<https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei20/index.html> （閲覧日：2026年12月21日）．
- [3] S. Boyd and L. Vandenberghe: *Introduction to Applied Linear Algebra: Vectors, Matrices, and Least Squares*, Cambridge University Press, 2018.
