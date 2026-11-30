# ICPC 数论增补：倍数求和、扩展 Min_25 与乘法群

> **增补范围**：以 `D:/a-CODE/ACM模板/code/02_icpc_number_theory.md` 为基准，提取下载版新增的性质、推导、接口和实现。保留原文的“性质 → 公式 → 模板”结构；原有 PN 筛、LTE、BSGS、高次剩余等章节不重复收录。
>
> **代码合并说明**：这里是原手册的增补文件，依赖原有 `ll`、`MOD`、`gcd`、`factorize`、`Euler` 等定义。Min_25 因共享状态改变，给出完整替换模块；其余代码标明追加或替换位置。所附自测尚未在本机编译运行，不作已验证承诺。

## 模块导航与合并速查

| 基准位置 | 新增内容 | 接口 / 合并方式 | 典型用途 |
| :--- | :--- | :--- | :--- |
| §1 基础性质 | 区间 GCD 的对数分段上界 | 追加性质 | 区间 GCD 计数与状态压缩 |
| §6 杜教筛 | 倍数求和、通用质因子剥离 | 追加 `S_mu_mul`、`S_phi_mul` | 求 $\sum_{i\le n}f(ix)$ |
| §7 Min_25 | 明确递推、倒序 DP、分类与排名扩展 | 替换 `Min25`，追加 `Min25Rank` | 分块前缀和、非积性统计 |
| §12 exLucas | 整周期乘积常数时间求值 | 替换 `fact_pe` | 去除重复的整周期枚举 |
| §13 二次剩余 | 奇数模 $2^e$ 的平方根判定 | 追加性质 | 模偶数开平方 |
| §14 乘法群 | 直积分解、指定阶计数、乘积阶界 | 追加两个计数函数 | 非循环群上的单位根与阶统计 |
| 文件末尾 | 五组对拍入口与初始化 | 追加 `self_test` | 合并后的回归检查 |

---


## 1. 区间 GCD 的分段性质

正整数序列的值域上界为 $V$。固定右端点，向左扩展区间时，GCD 每次改变都会成为原值的真约数，因此至少减半。

- 每个右端点至多有 $O(\log V)$ 个不同 GCD 值。
- 所有右端点合计 $O(n\log V)$ 个同值段。
- 可维护“GCD 值、出现次数或左端点范围”，用于统计区间 GCD。

## 2. 积性函数的倍数求和

定义：

$$
S_f(n,x)=\sum_{i=1}^n f(ix),\qquad x\ge1.
$$

新增接口：`Dujiao::S_mu_mul(n,x)`、`Dujiao::S_phi_mul(n,x)`。调用前执行 `Dujiao::init()`；前者返回精确整数，后者对 `MOD` 取模。

### 2.1 莫比乌斯函数

若 $x$ 含平方因子，则 $S_\mu(n,x)=0$。否则任取 $p\mid x$：

$$
S_\mu(n,x)=-S_\mu(n,x/p)+S_\mu(\lfloor n/p\rfloor,x).
$$

边界：$S_\mu(n,1)=\sum_{i\le n}\mu(i)$，$S_\mu(0,x)=0$。

### 2.2 欧拉函数

写 $x=ab$，其中 $b=\operatorname{rad}(x)=\prod_{p\mid x}p$，则：

$$
S_\varphi(n,x)=aS_\varphi(n,b).
$$

对无平方因子的 $b$：

$$
S_\varphi(n,b)
=\sum_{t\mid b}\varphi(b/t)S_\varphi(\lfloor n/t\rfloor,t).
$$

`b=1` 时转为普通前缀和；其他状态可按 `(n,b)` 记忆化。

### 2.3 通用积性函数

设 $f(1)=1$，写 $x=p^e y$，其中 $p\nmid y$。令：

$$
A_k=\sum_{\substack{j\le\lfloor n/p^k\rfloor\\p\nmid j}}f(jy).
$$

按 $i$ 中 $p$ 的指数分类：

$$
S_f(\lfloor n/p^k\rfloor,y)=\sum_{t\ge0}f(p^t)A_{k+t}.
$$

从大到小倒推 $A_k$，再合并：

$$
S_f(n,x)=\sum_{k\ge0}f(p^{e+k})A_k.
$$

已知所需子问题结果后，一次局部倒推需要 $O(\log_p^2 n)$ 运算；这不是整个递归算法的总复杂度。

若除法合法，定义 $h(i)=f(ix)/f(x)$，则 $h$ 仍为积性函数。对于 $p^e\parallel x$：

$$
h(p^k)=\frac{f(p^{e+k})}{f(p^e)};
$$

对于 $p\nmid x$，有 $h(p^k)=f(p^k)$。

**使用条件：** 模运算中的分母必须可逆。将 $h$ 交给 Min_25 时需处理异常质数处的素数贡献；不能仅修改质数幂求值函数。以原函数 $f$ 为基准做 PN 筛时，整除 $x$ 的质数可能不满足 $h(p)=f(p)$，必须单独处理，不能直接套标准 PN 支撑集。

### 2.4 从分类等式到可实现的递推

**莫比乌斯倍数和。** 当 $x$ 无平方因子、$p\mid x$ 时，写 $x=py$。仅 $p\nmid i$ 的项可能非零，并有 $\mu(ipy)=-\mu(iy)$。从全部 $i$ 中扣除 $p\mid i$ 的项，便得到前述递推。每次要么删去 $x$ 的一个质因子，要么令 $n$ 除以 $p$。

**欧拉倍数和。** 对无平方因子的 $b$，逐个质数检查可得：

$$
\varphi(ib)=\varphi(i)\sum_{t\mid\gcd(i,b)}\varphi(b/t).
$$

交换求和顺序，并令 $i=tj$：

$$
\begin{aligned}
S_\varphi(n,b)
&=\sum_{t\mid b}\varphi(b/t)\sum_{\substack{i\le n\\t\mid i}}\varphi(i)\\
&=\sum_{t\mid b}\varphi(b/t)S_\varphi(\lfloor n/t\rfloor,t).
\end{aligned}
$$

当 $b>1$，`t=1` 转到普通前缀和，其余项的第一参数严格减小，因而没有原状态的自依赖。

**通用剥离的倒推顺序。** 令 $K=\lfloor\log_p n\rfloor$，从 $k=K$ 到 0 依次计算：

$$
A_k=S_f(\lfloor n/p^k\rfloor,y)-\sum_{t=1}^{K-k}f(p^t)A_{k+t}.
$$

这样只依赖已经计算出的 $A_{k+t}$。若 $f(p^t)=0$ 也可以正常计算，无需除以这些值。

### 2.5 模板代码：追加到原杜教筛之后

下面通过重新打开命名空间追加函数，无需复制原有 `S_mu`、`S_phi`。

> **范围修正**：下列 `S_phi_mul` 仍依赖原 `S_phi`。应先将精确 `S_phi` 的缓存、返回类型和运算扩展为 `i128`，或另写取模版；不能让原函数溢出后再 `% MOD`。`S_mu_mul` 原实现未记忆化，重复询问宜缓存 `(n,x)` 与分解结果。



```cpp
namespace Dujiao {

    // 倍数求和: 求 sum_{i=1}^n mu(i * x) (要求 x >= 1, 需先调用 Dujiao::init())
    ll S_mu_mul(ll n, ll x) {
        if (n <= 0) return 0;
        if (x == 1) return S_mu(n);
        if (n == 1) return get_mu_single(x);
        auto facs = factorize(x);
        for (auto [p, e] : facs) if (e >= 2) return 0;
        ll p = facs[0].first;
        return -S_mu_mul(n, x / p) + S_mu_mul(n / p, x);
    }

    // 倍数求和 (DZY Loves Math IV): 求 sum_{i=1}^n phi(i * x) mod MOD
    map<pair<ll, ll>, ll> mp_phi_mul;
    ll _S_phi_sf(ll n, ll b) {
        if (n <= 0) return 0;
        if (b == 1) return S_phi(n) % MOD;
        if (n == 1) return get_phi_single(b) % MOD;
        auto key = make_pair(n, b);
        auto it = mp_phi_mul.find(key);
        if (it != mp_phi_mul.end()) return it->second;
        auto divs = get_all_divisors(b);
        ll res = 0;
        for (ll t : divs) {
            res = (res + get_phi_single(b / t) % MOD * _S_phi_sf(n / t, t)) % MOD;
        }
        return mp_phi_mul[key] = res;
    }
    ll S_phi_mul(ll n, ll x) {
        if (n <= 0) return 0;
        auto facs = factorize(x);
        ll b = 1;
        for (auto [p, e] : facs) b *= p;
        ll a = (x / b) % MOD;
        return a * _S_phi_sf(n, b) % MOD;
    }
}
```


### 2.6 整除分块状态的数组映射

固定一次查询上界 $N$，记 $s=\lfloor\sqrt N\rfloor$。递归状态均来自 $\lfloor N/i\rfloor$，可以用两段数组代替哈希表：

- $v\le s$：直接以 `v` 索引。
- $v>s$：以 `N/v` 索引。

必须额外维护“是否计算”的标记，因为真实答案可能为 0；更换 $N$ 后也要重置对应映射。具体速度收益取决于数据与实现，不保留原文固定“快 3～5 倍”的说法。

---

## 3. Min_25：明确递推、倒序 DP 与非积性扩展

### 3.1 两阶段递推与扩展性质


1. **标准 Min_25 筛两阶段递推式**（积性函数 $f$，$f(p)$ 为低次多项式，$f(p^k)$ 可 $O(1)$ 求值）：
   - **第一阶段（素数处前缀和 $g(n, j)$）**：对每个完全积性项 $f'(p) = p^c$，设 $g(n, j) = \sum_{i=2}^n [i \in \mathbb{P} \text{ 或 } \operatorname{minp}(i) > p_j] f'(i)$：
     $$
     g(n, j) = \begin{cases} g(n, j - 1), & p_j^2 > n \\ g(n, j - 1) - f'(p_j)\Big(g\big(\lfloor n/p_j \rfloor, j - 1\big) - g(p_{j-1}, j - 1)\Big), & p_j^2 \le n \end{cases}
     $$
   - **第二阶段（还原合数贡献）**：
     - **递归版 `S(x, y)`**（单点求 $F(n)$，常见复杂度估计为 $O(\frac{n^{3/4}}{\log n})$）：
       $$
       S(n, j) = F_{\text{pr}}(n) - \sum_{i=1}^j f(p_i) + \sum_{k > j,\; p_k^2 \le n} \sum_{e \ge 1,\; p_k^{e+1} \le n} \Big( f(p_k^e) S\big(\lfloor n/p_k^e \rfloor, k\big) + f(p_k^{e+1}) \Big)
       $$
     - **倒序 DP 块筛版 `solve_dp(n)`**：按质数 $p_i$ 从大到小倒序滚一维数组 `F_dp[j]`，可**一次性算出所有 $w_j = \lfloor n / d \rfloor$ 处的 $F(w_j)$**，无缝对接外层数论分块与狄利克雷卷积：
       $$
       F_{\text{dp}}[j] \leftarrow F_{\text{dp}}[j] + \sum_{e \ge 1,\; p_i^{e+1} \le w_j} \Big( f(p_i^e)\big(F_{\text{dp}}[\operatorname{id}(w_j / p_i^e)] - \text{sp}_F[i]\big) + f(p_i^{e+1}) \Big)
       $$
2. **Min_25 扩展筛法四大实战变体**：
   - **按模 $m$ 分类筛素数**（如 $p \equiv 1, 3 \pmod 4$ 或模 $6$）：将第一阶段的 $g$ 按剩余类拆桶 $g_r(n, j)$；当 $p_j \equiv t \pmod m$（$\gcd(t, m) = 1$）时，转移为 $g_r(n, j) = g_r(n, j-1) - f'(p_j)\big(g_{r \cdot t^{-1} \bmod m}(\lfloor n/p_j \rfloor, j-1) - g_{r \cdot t^{-1} \bmod m}(p_{j-1}, j-1)\big)$，对 $p_j \mid m$ 的有限个素数单独特判即可。
   - **第一阶段直接筛极值质因子**：每个合数恰好在其最小质因子 $p_j$ 处被筛掉一次，被 $p_j$ 筛掉的合数个数即为 $g_0(\lfloor n/p_j \rfloor, j-1) - (j - 1)$，因此 $\sum \operatorname{minp}(x)$ 等非积性统计可在第一阶段直接累加。
   - **非积性函数向量/加维转移**：第二阶段本质是按 $p_1 < p_2 < \dots < p_k$ 唯一构造每个整数：
     - **加性函数及 $k$ 次幂和**（$F(p^c m) = w(p, c) + F(m)$）：`S(x, y)` 返回元组 `(cnt, sum1, sum2, ...)` 按二项式展开线性合并。
     - **全局最大指数 $C = \max \alpha_i$ 约束**：因为 $C \le \lfloor \log_2 n \rfloor$，按上限 $k$ 做差分（$C \le k$ 减 $C \le k - 1$），固定 $k$ 后加 `e <= k` 即退化为纯积性函数。
     - **按质因子排名取乘积** $f(n) = \prod_{j=1}^m (p_{r_j} \cdot \alpha_{r_j})$：给 `S` 加一维当前排名 `idx`，即 **`S(x, y, idx)`**；当 `idx == R` ($R = \max r_j$) 时素数贡献为 $g_1(x) - \text{sp}_1[y]$，当 `idx > R` 时素数贡献为 $g_0(x) - y$（见 `Min25Rank::solve_rank`）。
     - **排名非积性函数的倍数求和 $\sum_{i=1}^n f(i \cdot x)$**：分解 $x = \prod_{t=1}^s q_t^{\beta_t}$，在第二阶段再加一维归并指针 **`ptr`**（`S(lim, y, idx, ptr)`），将 $x$ 的质因子与 Min_25 枚举的 $i$ 的质因子单调双指针归并；一旦 `idx > R` 即脱离 $x$ 退化为常规个数统计（见 `Min25Rank::solve_rank_mul`）。

3. **Powerful Number 筛 (PN 筛) 适用条件与推导（代码更短、速度更快！）**：

### 3.2 状态含义与去重规则

| 状态 / 数组 | 含义 | 使用限制 |
| :--- | :--- | :--- |
| `w[j]` | 本次上界的整除分块值，按降序存储 | 不是任意整数集合 |
| `g1[j]` | $\pi(w_j)$ 对 `MOD` 取模 | 理论中的 $g_0$ |
| `g2[j]` | $\sum_{p\le w_j}p$ 对 `MOD` 取模 | 理论中的 $g_1$ |
| `F_pr[j]` | $\sum_{p\le w_j}f(p)$ | 默认 $f=\varphi$ |
| `S(x,y)` | 质因子均大于 `pri[y]`、且大于 1 的整数贡献 | 不含 $f(1)$ |
| `F_dp[j]` | 所有 $1\le i\le w_j$ 的函数值之和 | 最后统一加上 $f(1)=1$ |
| `S_rank(x,y,idx)` | 下一个不同质因子的排名为 `idx` | 质数按升序枚举 |
| `S_merge(lim,y,idx,ptr)` | 排名状态与固定 $x$ 的质因子归并状态 | 同一质数碰撞时指数相加 |

**倒序 DP 的遍历方向。** 质数从大到小处理，`w[j]` 也从大到小处理；这样较小商对应的状态尚未使用当前质数更新，避免同一轮重复计入。

**排名尾部。** 当 `idx` 超过最大所需排名，后续质因子权重全为 1，可以退化为计数。当固定因子与新枚举质因子相同，只占一个排名，指数取两者之和。

**纯质数去重。** 归并版本已单独统计纯质数；枚举合数时，指数 `e==1` 的分支要扣掉剩余部分为 1 的贡献。

> **修正与边界**：
>
> - 排名必须为互异正整数；原实现用布尔数组存排名，重复输入会被去重。
> - `get_id(v)` 只适用于当前整除分块表覆盖的值。固定因子的端点不一定在表中，因此归并版另有 `calc_prime_sums`。
> - 第一阶段的首次筛除计数可以直接统计最小质因子权值；“次大质因子也能直接累加”并未给出足够状态，不能据此直接套用。
> - 加维、归并及额外素数前缀和查询的总复杂度需重新分析，不能统一标为标准 Min_25 的复杂度。
> - `MAXM=200005` 必须同时覆盖分块个数和映射下标；需检查约 $2\sqrt n$ 的分块数量，不能因为参数是 `ll` 就按 $10^{18}$ 使用。

### 3.3 模板代码：替换原 Min25，追加 Min25Rank

依赖原第 1～3 节的类型、模数、线性筛与分解函数。原 `PNSieve` 保留；不要将下面模块与旧 `Min25` 重复定义。



```cpp
// ==================== 7. Min_25 筛 (递归单点 + 倒序 DP 块筛) ====================
// 默认示例为欧拉函数 f(p^k) = p^(k-1) * (p - 1) (质数处 f(p) = p - 1)，可按需修改 f_pk 与 F_pr
namespace Min25 {
    const int MAXM = 200005;
    ll n_val, sq, w[MAXM];
    int id1[MAXM], id2[MAXM], m_cnt;
    ll g1[MAXM], g2[MAXM], sp1[MAXM], spF[MAXM], F_pr[MAXM], F_dp[MAXM];

    inline int get_id(ll x) { return x <= sq ? id1[x] : id2[n_val / x]; }
    inline ll f_pk(ll p, int k, ll pk) {
        (void)k;
        return (pk / p) % MOD * ((p - 1) % MOD) % MOD;
    }

    // 第一阶段: 预处理 w[], g1 (0次幂和 pi(x)), g2 (1次幂和 sum p), F_pr (f 在素数处前缀和)
    void build_stage1(ll n) {
        n_val = n;
        sq = sqrt(n);
        Euler(sq);
        const ll inv2 = (MOD + 1) / 2;
        for (int i = 1; i <= cnt; i++) {
            sp1[i] = (sp1[i - 1] + pri[i]) % MOD;
            spF[i] = (spF[i - 1] + pri[i] - 1) % MOD; // f(p) = p - 1 的素数前缀和
        }
        m_cnt = 0;
        for (ll l = 1, r; l <= n; l = r + 1) {
            r = n / (n / l);
            w[++m_cnt] = n / l;
            ll x = w[m_cnt] % MOD;
            g1[m_cnt] = (x - 1 + MOD) % MOD;
            g2[m_cnt] = (x * (x + 1) % MOD * inv2 % MOD - 1 + MOD) % MOD;
            if (w[m_cnt] <= sq) id1[w[m_cnt]] = m_cnt;
            else id2[n / w[m_cnt]] = m_cnt;
        }
        for (int i = 1; i <= cnt; i++) {
            ll p = pri[i], p2 = p * p;
            for (int j = 1; j <= m_cnt && p2 <= w[j]; j++) {
                int k = get_id(w[j] / p);
                g1[j] = (g1[j] - (g1[k] - (i - 1)) + MOD) % MOD;
                g2[j] = (g2[j] - p % MOD * (g2[k] - sp1[i - 1] + MOD) % MOD + MOD) % MOD;
            }
        }
        for (int i = 1; i <= m_cnt; i++) F_pr[i] = (g2[i] - g1[i] + MOD) % MOD;
    }

    // 方式 A: 递归版第二阶段 (单点求 sum_{i=1}^n f(i))
    ll S(ll x, int y) {
        if (pri[y] >= x) return 0;
        int k = get_id(x);
        ll ans = (F_pr[k] - spF[y] + MOD) % MOD;
        for (int i = y + 1; i <= cnt && 1ll * pri[i] * pri[i] <= x; i++) {
            ll pe = pri[i];
            for (int e = 1; ; e++) {
                ll val = f_pk(pri[i], e, pe);
                ans = (ans + val * (S(x / pe, i) + (e != 1))) % MOD;
                if (pe > x / pri[i]) break;
                pe *= pri[i];
            }
        }
        return ans;
    }

    ll solve(ll n) {
        if (n <= 0) return 0;
        build_stage1(n);
        return (S(n, 0) + 1) % MOD;
    }

    // 方式 B: 倒序 DP 块筛版第二阶段 (一次算出所有 w[j] = floor(n/d) 处的 sum_{i=1}^{w[j]} f(i))
    // 调用后 F_dp[get_id(x)] 即为 sum_{i=1}^x f(i) mod MOD (含 f(1) = 1)
    ll solve_dp(ll n) {
        if (n <= 0) return 0;
        build_stage1(n);
        for (int j = 1; j <= m_cnt; j++) F_dp[j] = F_pr[j];
        for (int i = cnt; i >= 1; i--) {
            ll p = pri[i], p2 = p * p;
            for (int j = 1; j <= m_cnt && p2 <= w[j]; j++) {
                ll pe = p;
                for (int e = 1; pe <= w[j] / p; e++, pe *= p) {
                    int k = get_id(w[j] / pe);
                    ll v1 = f_pk(p, e, pe);
                    ll v2 = f_pk(p, e + 1, pe * p);
                    F_dp[j] = (F_dp[j] + v1 * ((F_dp[k] - spF[i] + MOD) % MOD) + v2) % MOD;
                }
            }
        }
        for (int j = 1; j <= m_cnt; j++) F_dp[j] = (F_dp[j] + 1) % MOD;
        return F_dp[1];
    }
}

// ==================== 7.2 扩展 Min_25: 按质因子排名乘积 f(n) = prod (p_{r_j} * alpha_{r_j}) 及倍数和 ====================
namespace Min25Rank {
    int R_max, q_cnt;
    bool in_r[25];
    ll q_pri[25];
    int q_exp[25];
    ll tail_prod[25][25];            // tail_prod[idx][ptr]: 仅剩 q[ptr..q_cnt] 从排名 idx 开始的乘积 (不足 R_max 为 0)
    unordered_map<ll, pair<ll, ll>> extra_g; // 缓存 > sq 的大质因子端点 (q_t - 1) 处的 (pi, sum_p)

    // 单点计算 pi(lim) 与 sum_{p <= lim} p (额外端点结果按 lim 缓存)
    pair<ll, ll> calc_prime_sums(ll lim) {
        if (lim <= 1) return {0, 0};
        if (lim <= Min25::sq) {
            int id = Min25::id1[lim];
            return {Min25::g1[id], Min25::g2[id]};
        }
        if (Min25::n_val / (Min25::n_val / lim) == lim) {
            int id = Min25::id2[Min25::n_val / lim];
            return {Min25::g1[id], Min25::g2[id]};
        }
        auto it = extra_g.find(lim);
        if (it != extra_g.end()) return it->second;
        ll sq2 = sqrt(lim);
        vector<int> prs;
        vector<char> vis2(sq2 + 1, 0);
        for (int i = 2; i <= sq2; i++) {
            if (!vis2[i]) prs.push_back(i);
            for (int p : prs) {
                if (1ll * i * p > sq2) break;
                vis2[i * p] = 1;
                if (i % p == 0) break;
            }
        }
        int pc = prs.size();
        vector<ll> sp(pc + 1, 0), w2(1, 0);
        for (int i = 1; i <= pc; i++) sp[i] = (sp[i - 1] + prs[i - 1]) % MOD;
        vector<int> i1(sq2 + 2), i2(sq2 + 2);
        for (ll l = 1, r; l <= lim; l = r + 1) {
            r = lim / (lim / l);
            w2.push_back(lim / l);
            if (w2.back() <= sq2) i1[w2.back()] = (int)w2.size() - 1;
            else i2[lim / w2.back()] = (int)w2.size() - 1;
        }
        int mc = (int)w2.size() - 1;
        const ll inv2 = (MOD + 1) / 2;
        vector<ll> gg0(mc + 1), gg1(mc + 1);
        for (int j = 1; j <= mc; j++) {
            ll v = w2[j] % MOD;
            gg0[j] = (v - 1 + MOD) % MOD;
            gg1[j] = (v * (v + 1) % MOD * inv2 % MOD - 1 + MOD) % MOD;
        }
        for (int i = 1; i <= pc; i++) {
            ll p = prs[i - 1], p2 = p * p;
            for (int j = 1; j <= mc && p2 <= w2[j]; j++) {
                ll d = w2[j] / p;
                int k = (d <= sq2) ? i1[d] : i2[lim / d];
                gg0[j] = (gg0[j] - (gg0[k] - (i - 1)) + MOD) % MOD;
                gg1[j] = (gg1[j] - p % MOD * (gg1[k] - sp[i - 1] + MOD) % MOD + MOD) % MOD;
            }
        }
        return extra_g[lim] = {gg0[1], gg1[1]};
    }

    // 统计 <= lim 且 minp(i) > pri[y] 的整数个数 (含 i = 1)
    ll count_all(ll lim, int y) {
        if (lim <= 0) return 0;
        ll ans = 1;
        if (pri[y] < lim) ans = (ans + Min25::g1[Min25::get_id(lim)] - y + MOD) % MOD;
        for (int i = y + 1; i <= cnt && 1ll * pri[i] * pri[i] <= lim; i++) {
            ll pe = pri[i];
            for (int e = 1; ; e++) {
                ans = (ans + count_all(lim / pe, i) - (e == 1) + MOD) % MOD;
                if (pe > lim / pri[i]) break;
                pe *= pri[i];
            }
        }
        return ans;
    }

    // 7.2.1 排名非积性函数: 求 sum_{i=1}^n f(i) mod MOD (f(i) = prod_{r_j} p_{r_j} * alpha_{r_j})
    ll S_rank(ll x, int y, int idx) {
        if (pri[y] >= x) return 0;
        int k = Min25::get_id(x);
        ll ans = 0;
        if (idx == R_max) ans = (Min25::g2[k] - Min25::sp1[y] + MOD) % MOD;
        else if (idx > R_max) ans = (Min25::g1[k] - y + MOD) % MOD;
        int nxt = min(idx + 1, R_max + 1);
        for (int i = y + 1; i <= cnt && 1ll * pri[i] * pri[i] <= x; i++) {
            ll pe = pri[i];
            for (int e = 1; ; e++) {
                ll w = in_r[idx] ? (pri[i] % MOD * e % MOD) : 1;
                ll sub = S_rank(x / pe, i, nxt);
                if (e >= 2 && idx >= R_max) sub = (sub + 1) % MOD;
                ans = (ans + w * sub) % MOD;
                if (pe > x / pri[i]) break;
                pe *= pri[i];
            }
        }
        return ans;
    }

    ll solve_rank(ll n, const vector<int> &r_seq) {
        if (n <= 0) return 0;
        if (r_seq.empty()) return n % MOD;
        R_max = *max_element(r_seq.begin(), r_seq.end());
        if (R_max >= 20) return 0;
        memset(in_r, 0, sizeof(in_r));
        for (int v : r_seq) in_r[v] = true;
        Min25::build_stage1(n);
        return S_rank(n, 0, 1);
    }

    // 7.2.2 排名非积性函数倍数和: 双指针归并求 sum_{i=1}^n f(i * x) mod MOD
    ll S_merge(ll lim, int y, int idx, int ptr) {
        if (lim <= 0) return 0;
        if (idx > R_max) return count_all(lim, y);
        // 1. i = 1 (仅剩 x 尾部质因子)
        ll ans = tail_prod[idx][ptr];
        // 2. i 为单个素数 p in (pri[y], lim], 按 q[ptr..q_cnt] 分段统计
        if (pri[y] < lim) {
            ll pref = 1;
            int cur_idx = idx;
            ll prev_bound = pri[y];
            for (int t = ptr; t <= q_cnt + 1; t++) {
                ll next_q = (t <= q_cnt) ? q_pri[t] : (lim + 1);
                ll U = min(lim, next_q - 1);
                // 2a. 素数 p 落在开区间 (prev_bound, U], 统一排名 cur_idx
                if (U > prev_bound) {
                    ll tail_after = (cur_idx + 1 > R_max) ? 1 : tail_prod[cur_idx + 1][t];
                    if (tail_after) {
                        auto [cU, sU] = calc_prime_sums(U);
                        auto [cL, sL] = calc_prime_sums(prev_bound);
                        ll seg = in_r[cur_idx] ? (sU - sL + MOD) % MOD : (cU - cL + MOD) % MOD;
                        ans = (ans + pref * tail_after % MOD * seg) % MOD;
                    }
                }
                if (t > q_cnt || q_pri[t] > lim) break;
                // 2b. 素数 p 恰好等于 q_pri[t], 指数变成 q_exp[t] + 1
                ll tail_same = (cur_idx + 1 > R_max) ? 1 : tail_prod[cur_idx + 1][t + 1];
                if (tail_same) {
                    ll w_same = in_r[cur_idx] ? (q_pri[t] % MOD * (q_exp[t] + 1) % MOD) : 1;
                    ans = (ans + pref * w_same % MOD * tail_same) % MOD;
                }
                if (in_r[cur_idx]) pref = pref * (q_pri[t] % MOD * q_exp[t] % MOD) % MOD;
                cur_idx++;
                prev_bound = q_pri[t];
                if (cur_idx > R_max) {
                    // 剩余 p in (prev_bound, lim] 权重全为 1 (含撞上剩余 q_t 亦权重为 1)
                    if (lim > prev_bound) {
                        auto [cU, sU] = calc_prime_sums(lim);
                        auto [cL, sL] = calc_prime_sums(prev_bound);
                        ans = (ans + pref * ((cU - cL + MOD) % MOD)) % MOD;
                    }
                    break;
                }
            }
        }
        // 3. i 为合数: 枚举 i 的最小质因子 pri[k] (pri[k]^2 <= lim) 并单调推进 ptr
        ll pref = 1;
        int cur_idx = idx, cur_ptr = ptr;
        for (int k = y + 1; k <= cnt && 1ll * pri[k] * pri[k] <= lim; k++) {
            while (cur_ptr <= q_cnt && q_pri[cur_ptr] < pri[k]) {
                if (cur_idx <= R_max && in_r[cur_idx])
                    pref = pref * (q_pri[cur_ptr] % MOD * q_exp[cur_ptr] % MOD) % MOD;
                cur_idx++;
                cur_ptr++;
            }
            bool match = (cur_ptr <= q_cnt && q_pri[cur_ptr] == pri[k]);
            int add_e = match ? q_exp[cur_ptr] : 0;
            int nxt_ptr = match ? cur_ptr + 1 : cur_ptr;
            int nxt_idx = min(cur_idx + 1, R_max + 1);
            ll pe = pri[k];
            for (int e = 1; ; e++) {
                ll w = (cur_idx <= R_max && in_r[cur_idx])
                           ? (pri[k] % MOD * (e + add_e) % MOD)
                           : 1;
                ll sub = S_merge(lim / pe, k, nxt_idx, nxt_ptr);
                // 注意: e == 1 时 i = pri[k] 已在步骤 2 的单素数里统计过, 需扣掉子问题里 i_sub = 1 的贡献
                if (e == 1) {
                    ll sub_one = (nxt_idx > R_max) ? 1 : tail_prod[nxt_idx][nxt_ptr];
                    sub = (sub - sub_one + MOD) % MOD;
                }
                ans = (ans + pref * w % MOD * sub) % MOD;
                if (pe > lim / pri[k]) break;
                pe *= pri[k];
            }
        }
        return ans;
    }

    ll solve_rank_mul(ll n, ll x, const vector<int> &r_seq) {
        if (n <= 0) return 0;
        if (r_seq.empty()) return n % MOD;
        R_max = *max_element(r_seq.begin(), r_seq.end());
        if (R_max >= 20) return 0;
        memset(in_r, 0, sizeof(in_r));
        for (int v : r_seq) in_r[v] = true;
        auto facs = factorize(x);
        q_cnt = facs.size();
        for (int i = 1; i <= q_cnt; i++) {
            q_pri[i] = facs[i - 1].first;
            q_exp[i] = facs[i - 1].second;
        }
        memset(tail_prod, 0, sizeof(tail_prod));
        for (int idx = 1; idx <= R_max + 1; idx++) {
            for (int ptr = 1; ptr <= q_cnt + 1; ptr++) {
                int last_rank = idx + (q_cnt - ptr);
                if (last_rank < R_max) continue;
                ll prod = 1;
                for (int t = ptr; t <= q_cnt; t++) {
                    int rk = idx + (t - ptr);
                    if (rk <= R_max && in_r[rk])
                        prod = prod * (q_pri[t] % MOD * q_exp[t] % MOD) % MOD;
                }
                tail_prod[idx][ptr] = prod;
            }
        }
        extra_g.clear();
        Min25::build_stage1(n);
        return S_merge(n, 0, 1, 1);
```


## 4. exLucas：整周期乘积优化

基准已有高斯推广定理；新增版本将它应用到 `ExLucas::fact_pe`，替代整周期暴力连乘。

$$
\prod_{\substack{1\le i\le p^e\\p\nmid i}}i
\equiv
\begin{cases}
1,&p=2,\ e\ge3,\\
-1,&\text{其他情况}
\end{cases}
\pmod{p^e}.
$$

对应局部替换：

```cpp
ll period = (p == 2 && pk >= 8) ? 1 : (pk - 1);
ll res = ((n / pk) & 1) ? period : 1;
```

这里只优化完整周期贡献。余段仍被逐层枚举，不能据此声称整个 exLucas 已达到一次线性预处理后的复杂度。

### 4.1 完整替换函数

在 `namespace ExLucas` 内替换原 `fact_pe`；保留其他组合数与 CRT 代码。


```cpp
ll fact_pe(ll n, ll p, ll pk) {
        if (!n) return 1;
        ll res = 1;
        // 完整周期部分 (高斯-威尔逊定理 O(1)): p^k = 2^k (k>=3) 时积为 1, 其余为 -1
        ll period = (p == 2 && pk >= 8) ? 1 : (pk - 1);
        res = ((n / pk) & 1) ? period : 1;
        // 余下不足一个周期部分
        for (ll i = 1; i <= n % pk; i++) {
            if (i % p) res = res * i % pk;
        }
        return res * fact_pe(n / p, p, pk) % pk;
    }
```


## 5. 模 2 的幂的二次剩余

当 $e\ge3$ 且 $a$ 为奇数：

$$
x^2\equiv a\pmod{2^e}
\iff a\equiv1\pmod8.
$$

有解时恰有四个不同的模 $2^e$ 根。

**条件修正：** 对奇素数幂使用 Legendre 符号判据时，需要 $p\nmid a$。非互素情形应先检查 $v_p(a)$，再处理去除质数幂后的单位部分；不能要求所有平方剩余都满足 Legendre 符号等于 1。

### 5.1 四个根的结构

若 $r$ 是一个奇数根，则下面四个数模 $2^e$ 两两不同，并且都是根：

$$
r,\quad-r,\quad r+2^{e-1},\quad-r+2^{e-1}.
$$

必要性来自任意奇数平方模 8 都等于 1；充分性可由逐层提升得到。上述判据仅适用于奇数 $a$，偶数情形仍需先分离 2 的幂次。


## 6. 乘法群、指定阶计数与原根技巧

### 6.1 乘法群的直积分解

设 $m=2^{e_0}\prod_i p_i^{e_i}$，其中 $p_i$ 为奇素数。省略不存在的 2 因子，有：

$$
\mathbb Z_m^*\cong\mathbb Z_{2^{e_0}}^*
\times\prod_i C_{\varphi(p_i^{e_i})}.
$$

群指数为 $\lambda(m)$，且确实有元素达到该阶。乘法群为循环群，当且仅当 $\lambda(m)=\varphi(m)$。

### 6.2 单位根与指定阶元素计数

新增 `count_roots_of_unity(m,d)`，记其结果为：

$$
N(m,d)=\#\{x\in\mathbb Z_m^*:x^d=1\}.
$$

要求 $d\ge1$。由 CRT，各质数幂的局部结果相乘。奇素数幂满足：

$$
N(p^e,d)=\gcd(d,\varphi(p^e)).
$$

对于 2 的幂：

$$
N(2^e,d)=
\begin{cases}
1,&e=1,\\
\gcd(d,2),&e=2,\\
\gcd(d,2)\gcd(d,2^{e-2}),&e\ge3.
\end{cases}
$$

新增 `count_elements_of_order(m,d)`，通过莫比乌斯反演计算：

$$
\#\{x:\operatorname{ord}_m(x)=d\}
=\sum_{t\mid d}\mu(d/t)N(m,t).
$$

若 $d\nmid\lambda(m)$，答案为 0。循环群中，当 $d$ 整除群阶时，答案才简化为 $\varphi(d)$。

### 6.3 阶不互素时的乘积阶界

要求 $\gcd(a,m)=\gcd(b,m)=1$。令 $d_1=\operatorname{ord}_m(a)$、$d_2=\operatorname{ord}_m(b)$：

$$
\frac{\operatorname{lcm}(d_1,d_2)}{\gcd(d_1,d_2)}
\mid\operatorname{ord}_m(ab)
\mid\operatorname{lcm}(d_1,d_2).
$$

若 $v_p(d_1)\ne v_p(d_2)$，则：

$$
v_p(\operatorname{ord}_m(ab))=\max(v_p(d_1),v_p(d_2)).
$$

原文的“非互素元素乘积”应改为“阶不互素时的乘积”；元素仍须属于单位群。

### 6.4 原根的应用

- **乘法卷积转循环加法卷积：** 对素数 $p$ 的非零剩余类，取原根 $g$，写 $x=g^u$，则乘法变成指数模 $p-1$ 的加法。零元素的贡献单独计算；做普通卷积后可将下标折回模 $p-1$。
- **素数模幂和：** 对非负整数 $k$：

$$
\sum_{x=1}^{p-1}x^k\equiv-[p-1\mid k]\pmod p.
$$

- **原根和：** 模素数 $p$ 的全部原根之和为 $\mu(p-1)\pmod p$。
- **子群唯一性：** 循环群中，每个整除群阶的 $d$ 对应唯一的 $d$ 阶子群，其元素恰为 $x^d=1$ 的全部解。

新版还有最小原根大小的讨论与性能数字；为避免将经验当作运行时间保证，此处不收录。

### 6.5 计数公式的推导与例子

循环群 $C_q$ 中令 $x=g^t$，则 $x^d=1$ 等价于 $dt\equiv0\pmod q$，所以共有 $\gcd(d,q)$ 个解。不同直积分量独立选择，解数相乘。

记阶恰为 $t$ 的元素数为 $E(m,t)$。因为 $x^d=1$ 当且仅当其阶整除 $d$：

$$
N(m,d)=\sum_{t\mid d}E(m,t),
$$

对约数和作莫比乌斯反演即得到指定阶计数公式。

例如 $\mathbb Z_8^*\cong C_2\times C_2$：

$$
N(8,1)=1,\qquad N(8,2)=4,\qquad E(8,2)=4-1=3.
$$

三个二阶元素是 3、5、7；此时不能套循环群的 $\varphi(2)=1$。

### 6.6 模板代码：追加到阶与原根模块之后

依赖 `factorize`、`get_all_divisors`、`get_mu_single`、`get_carmichael_lambda`。要求 `m>=1`，单位根计数要求 `d>=1`。多次询问时可预先缓存模数分解。



```cpp
// [补充] 求 Z_m^* 中满足 x^d = 1 (mod m) 的元素个数 N(m, d) (不要求存在原根)
ll count_roots_of_unity(ll m, ll d) {
    if (m == 1) return 1;
    auto facs = factorize(m);
    ll ans = 1;
    for (auto [p, e] : facs) {
        if (p == 2) {
            if (e == 1) ans *= 1;
            else if (e == 2) ans *= gcd(d, 2LL);
            else ans *= gcd(d, 2LL) * gcd(d, 1LL << (e - 2));
        } else {
            ll phi_pe = p - 1;
            for (int i = 1; i < e; i++) phi_pe *= p;
            ans *= gcd(d, phi_pe);
        }
    }
    return ans;
}

// [补充] 求 Z_m^* 中阶恰好等于 d 的元素个数 (基于乘法群直积同构 + 莫比乌斯反演)
ll count_elements_of_order(ll m, ll d) {
    if (d <= 0 || get_carmichael_lambda(m) % d != 0) return 0;
    auto divs = get_all_divisors(d);
    ll ans = 0;
    for (ll t : divs) ans += get_mu_single(d / t) * count_roots_of_unity(m, t);
    return ans;
}
```


## 7. 新增自测与初始化

新增 `self_test()` 覆盖：

1. 杜教筛的两种倍数和与暴力比较。
2. Min_25 递归版、倒序 DP 版与杜教筛比较。
3. 质因子排名函数及其倍数和与暴力比较。
4. exLucas 两个组合数样例。
5. 非循环乘法群中的指定阶计数与枚举比较。

示例 `solve()` 补上 `Dujiao::init()`。存在这些自测代码不等于已经执行通过。

### 7.1 自测代码

合并完上述模块后，将以下代码放在 `main()` 前；调试时调用 `self_test()`，正式提交时关闭。


```cpp
// 赛场快速自测小样例 (调试时可在 main 中取消注释 self_test())
void self_test() {
    Dujiao::init();
    // 1. 杜教筛倍数和 S_mu_mul / S_phi_mul 对拍
    for (ll x : {1LL, 6LL, 12LL, 30LL}) {
        ll ref_mu = 0, ref_phi = 0, n = 50;
        for (ll i = 1; i <= n; i++) {
            ref_mu += get_mu_single(i * x);
            ref_phi = (ref_phi + get_phi_single(i * x)) % MOD;
        }
        assert(Dujiao::S_mu_mul(n, x) == ref_mu);
        assert(Dujiao::S_phi_mul(n, x) == ref_phi);
    }

    // 2. Min_25 递归版 vs 倒序 DP 块筛版 vs 杜教筛 (phi 前缀和)
    ll n_m25 = 100000;
    ll s_dujiao = Dujiao::S_phi(n_m25) % MOD;
    assert(Min25::solve(n_m25) == s_dujiao);
    assert(Min25::solve_dp(n_m25) == s_dujiao);
    assert(Min25::F_dp[Min25::get_id(1000)] == Dujiao::S_phi(1000) % MOD);

    // 3. 扩展 Min_25: 排名非积性函数 f(n) = prod (p_{r_j} * alpha_{r_j}) 及倍数和 sum f(ix) 对拍
    auto brute_f = [](ll v, const vector<int> &r_seq) -> ll {
        auto fs = factorize(v);
        ll res = 1;
        for (int rk : r_seq) {
            if (rk > (int)fs.size()) return 0;
            res = res * (fs[rk - 1].first % MOD * fs[rk - 1].second % MOD) % MOD;
        }
        return res;
    };
    vector<int> r1 = {2}, r2 = {1, 3};
    ll ref_r1 = 0, ref_r2 = 0;
    for (ll i = 1; i <= 200; i++) {
        ref_r1 = (ref_r1 + brute_f(i, r1)) % MOD;
        ref_r2 = (ref_r2 + brute_f(i, r2)) % MOD;
    }
    assert(Min25Rank::solve_rank(200, r1) == ref_r1);
    assert(Min25Rank::solve_rank(200, r2) == ref_r2);
    for (ll x : {1LL, 6LL, 12LL, 17LL, 51LL}) { // 含 > sqrt(120) 的大质因子 17
        ll ref_m = 0;
        for (ll i = 1; i <= 120; i++) ref_m = (ref_m + brute_f(i * x, r2)) % MOD;
        assert(Min25Rank::solve_rank_mul(120, x, r2) == ref_m);
    }

    // 4. exLucas (O(1) 周期优化) 验证
    assert(exlucas(10, 3, 24) == 0); // C(10,3)=120, 120%24=0
    assert(exlucas(15, 7, 1000) == 435); // C(15,7)=6435

    // 5. 乘法群 Z_m^* 指定阶元素个数 (含非循环群 m=8, 24)
    for (ll m : {7LL, 8LL, 15LL, 24LL}) {
        ll sum_cnt = 0;
        for (ll d = 1; d <= m; d++) {
            ll c = count_elements_of_order(m, d), ref_c = 0;
            for (ll a = 1; a <= m; a++) if (gcd(a, m) == 1 && get_order_by_lcm(a, m) == d) ref_c++;
            assert(c == ref_c);
            sum_cnt += c;
        }
        assert(sum_cnt == get_phi_single(m));
    }
    printf("All number theory self_test cases PASSED!\n");
}
```


### 7.2 调用位置

```cpp
int main() {
    Dujiao::init();
    // self_test(); return 0; // 本地检查时启用
    int t;
    cin >> t;
    while (t--) solve();
    return 0;
}
```


## 8. 合并时顺手修正的公共问题

- **高合成数表：** $10^5$ 范围最大约数个数为 128，首次取得的数是 **83160**；75600 只有 120 个约数。
- **杜教筛范围：** 精确的 $\sum_{i\le10^{11}}\varphi(i)$ 超出 `long long`。返回值、缓存与中间运算需一起改为 `__int128`，或实现真正的取模递推；先溢出再取模无效。
- **大模数运算：** `ll` 版 Miller–Rabin 不覆盖 `uint64_t` 全范围。`a+b`、`a%m+m`、CRT 的模数乘积都应明确范围或做防溢出处理。
- **高次根接口：** 统一要求 `k>=1`，否则当前素数幂实现存在除零；枚举全部根还需检查答案数量，不能仅凭模数能装进整数类型就直接构造结果数组。

### 8.1 合并检查表

| 检查项 | 应满足的条件 |
| :--- | :--- |
| 杜教筛 | 普通前缀和初始化完成；大范围精确值不溢出 |
| Min_25 | 删除旧命名空间后再替换；数组容量覆盖当前 $n$ |
| 函数改造 | `f_pk`、`F_pr`、`spF` 三处保持一致 |
| 排名查询 | 排名互异、正数；固定乘数 $x\ge1$ |
| exLucas | 只替换 `fact_pe`，余段开销仍需评估 |
| 乘法群计数 | 不将非循环群的指定阶计数简化为 $\varphi(d)$ |
| 自测 | 存在测试代码不代表执行通过；合并后实际编译运行 |

