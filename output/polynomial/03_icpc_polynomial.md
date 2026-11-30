# ICPC 多项式与生成函数：赛场速查

默认模数 $P=998244353$，系数按低次到高次存入 `vector<int>`，统一归一化到 `[0, P)`。`n` 表示项数：求到 $x^m$ 要传 `m+1`。完整代码见同目录 `polynomial.hpp`，文末也附有可直接复制的完整模板。

## 先选算法

| 题目特征 | 接口 / 方法 | 复杂度 |
| --- | --- | --- |
| 下标相加的卷积 | `mul(a,b)` | $O(n\log n)$ |
| 下标相减的卷积 | `mulT(a,b,len)` | $O(n\log n)$ |
| 求逆、对数、指数、幂 | `_inv` / `_ln` / `_exp` / `_pow` | $O(n\log n)$ |
| 已知卷积核，逐项递推 | `cdq_half` | $O(n\log^2 n)$ |
| 自卷积 / 整除更新的递推 | `cdq_self` / `cdq_div` | $O(n\log^2 n)$ |
| 多点求值 / 还原系数 | `poly_eval` / `poly_interp` | $O(n\log^2 n)$ |
| 常系数递推第 $k$ 项 | `linear_recurrence` | $O(d\log d\log k)$ |
| 从序列求递推 | `berlekamp_massey` | $O(n^2)$ |
| 钦定计数转恰好计数 | `fanyan_2` | $O(n\log n)$ |
| OR / AND / XOR 卷积 | `FWT_or` / `FWT_and` / `FWT_xor` | $O(k2^k)$ |
| 不交子集拆分 | `subset_conv` | $O(k^2 2^k)$ |
| 连续点插值求一个值 | `lagrange_continuous` | $O(n)$ |
| 任意模数卷积 | `mul_any_mod` | $O(n\log n)$，常数较大 |

这里 $d$ 是递推阶数，位运算数组长度为 $2^k$；其余 $n$ 为相应输入规模。多点求值用系数数与点数的较大者估算。

## 1. 复制与初始化

```cpp
#include "polynomial.hpp"
int main() {
    init_poly(200005); // 覆盖所用阶乘、逆元的最大下标；不是 NTT 长度
    poly a = {1, 2, 3}, b = {4, 5};
    print(mul(a, b)); // 4 13 22 15
}
```

- 编译使用 C++17、`-O2`。模板用于单个源文件；也可把头文件内容粘贴到 `main()` 前。
- `slice(a,n)` 截断或补零到恰好 `n` 项。乘法不自动截断，求模 $x^n$ 后记得 `resize(n)`。
- 阶乘/逆元表必须覆盖迭代中的下标：FPS 求 `n` 项，建议 `init_poly(ext(n)+2)`；组合计数还需覆盖最大的阶乘下标。
- 单位根和位逆序表已改为按需扩容。普通 NTT 长度最多 $2^{23}$；三模 NTT 最多 $2^{21}$。本版求逆会用到 `2*ext(n)` 的变换长度。
- 不要直接修改 `mod` 宏来计算其他模数；使用 `mul_any_mod`。FFT 使用浮点数，没有仅按答案大小就能保证精确的统一阈值。

## 2. 卷积与幂级数

普通卷积与差卷积分别是：

$$
c_k=\sum_{i+j=k}a_i b_j,\qquad
\operatorname{mulT}(a,b)_k=\sum_{i=0}^{m-1}a_{k+i}b_i.
$$

差卷积把 `b` 翻转后做普通卷积，取第 `k+m-1` 项；越界系数按零处理。

| 调用 | 必须满足 | 返回结果 |
| --- | --- | --- |
| `_inv(a,n)` | $a_0\ne0$ | $A^{-1}\bmod x^n$ |
| `_ln(a,n)` | $a_0=1$ | $\ln A\bmod x^n$ |
| `_exp(a,n)` | $a_0=0$ | $e^A\bmod x^n$ |
| `_sqrt(a,n)` | $a_0\ne0$ 且为二次剩余 | 一个平方根 |
| `_pow(a,n,"123")` | 非负十进制整数字符串 | $A^{123}\bmod x^n$ |
| `_pow_p(a,n,k)` | $a_0=1$ | 简化版整数幂 |
| `_diff(a)` / `_integ(a)` | 积分分母可逆、逆元表足够 | 导数 / 常数项为零的积分 |
| `_div(a,b)` | 除数非零 | `{商,余数}` |
| `_sin` / `_cos` / `_asin` / `_atan` | $a_0=0$ | 对应级数前 `n` 项 |

`solve_sqrt(v)` 求模意义平方根，取两根中的较小值；无解返回 `-1`。`_sqrt` 不直接支持零常数项：若 $A=x^{2t}C$ 且 $C(0)\ne0$，对 $C$ 开根后乘 $x^t$；最低非零次数为奇数时无解；全零输入单独处理。

记忆用的三条公式：

$$
B_{\rm new}=B(2-AB),\qquad
\ln A=\int\frac{A'}{A}\,dx,\qquad
B_{\rm new}=B(1+A-\ln B).
$$

整数幂会自动处理前导零和非单位常数项；约定 $A^0=1$。幂级数对数、指数和积分使用的阶数须小于 $P$。

## 3. 生成函数建模

OGF 存 `a[i]`；EGF 存 `a[i]*invfac[i]`，计算完成后第 `i` 项乘回 `fac[i]`。是否用 EGF 取决于转移中的标号分配，不能只凭“有标号 / 无标号”机械选择。

| 构造 | 生成函数 | 条件 |
| --- | --- | --- |
| 有序连接任意多个组件 | $(1-A)^{-1}$ | $A(0)=0$，OGF |
| 任意多个有标号连通块 | $\exp A$ | $A(0)=0$，EGF |
| 所有对象提取连通块 | $\ln B$ | $B(0)=1$，EGF |
| 大小为 $i$ 的每种物品无限取 | $\prod_i(1-x^i)^{-c_i}$ | $c_i$ 为种数 |
| 大小为 $i$ 的每种物品最多一次 | $\prod_i(1+x^i)^{c_i}$ | $c_i$ 为种数 |

计数背包先构造对数系数，再做一次 `_exp`。无限取时：

$$
L_j=\frac1j\sum_{i\mid j}i c_i,\qquad F=\exp L.
$$

最多一次时，枚举 `i` 的倍数 `j=i*k`，向 `L[j]` 加 $c_i(-1)^{k-1}/k$。两者构造对数均为 $O(n\log n)$。

有标号连通图：先令 `B[i]=2^(i*(i-1)/2)*invfac[i]`，答案为 `_ln(B,n+1)[n]*fac[n]`。

树形隐式方程 $T=x\phi(T)$，若 $\phi(0)\ne0$、$1\le n<P$，用拉格朗日反演：

$$
[x^n]H(T)=\frac1n[x^{n-1}]H'(x)\phi(x)^n.
$$

## 4. CDQ 递推：先写清叶子做什么

- `cdq_half(0,n,f,g,on_leaf)`：`g` 已知，只累加 $\sum_{j=1}^i f_{i-j}g_j$，忽略 `g[0]`。
- `cdq_self(1,n,f,on_leaf)`：累加 $\sum_{j=1}^{i-1}f_jf_{i-j}$，使用从 1 开始的下标。
- `cdq_div(1,n,f,g,on_leaf)`：累加 $\sum_{j=1}^{i-1}f_{i-j}g_j$；叶子结算 `f[i]` 后更新 `g`。到达叶子 `j` 后，`g[j]` 必须已经定型。

若目标是 $f_i=b_i+c_iS_i$，可将 `f` 清零并在叶子执行 `v=b[i]+c[i]*v`。**预先把 `b[i]` 存入 `f[i]` 后再整体乘 `c[i]`，算出的是另一条递推。**

例如求 $F=\exp D$，`D[0]=0`，令 `g[i]=i*D[i]`、`f[0]=1`，叶子 `i>0` 时乘 `invnum[i]`。

`cdq2(1,n,n,f,g)` 已封装无标号有根树递推，调用前 `f[1]=1`，其余 `f,g` 清零。多次调用时重新初始化数组。

连乘：`mul_solve(l,r,a)` 求闭区间内各项 $(1-a_i x)$ 的乘积；`huffman_merge(polys)` 优先合并短多项式。

## 5. 多点求值与插值

- `poly_eval(f,x)` 返回各点 `f(x[i])`，点可以重复。
- `poly_interp(x,y)` 返回长度 `x.size()` 的系数，要求点在模 $P$ 下互异，且两数组等长。
- `lagrange_continuous(n,y,k)` 使用 **`y[1..n]`**，表示横坐标 `1..n`，次数小于 `n`。
- `lagrange_general(x,y,k)` 使用从 0 开始的下标，横坐标模 $P$ 下互异，复杂度 $O(n^2)$。

大整数求值点先对 $P$ 取模再传入 `int k`。连续插值需要 `n<P`，阶乘表至少覆盖 `n`。

## 6. 线性递推与 BM

`linear_recurrence(k,f,c)` 求从 0 开始的第 `k` 项；`f[0..d-1]` 是初值，`c[0]=0`，`c[1..d]` 满足：

$$
f_n=\sum_{i=1}^d c_i f_{n-i}.
$$

```cpp
int ans = linear_recurrence(1000000000000000000LL,
                            {0, 1}, {0, 1, 1}); // Fibonacci
```

`bostan_mori(k,P,Q)` 求有理生成函数的第 `k` 项，要求 `Q[0]!=0`、`Q.size()>=2`、`P.size()<Q.size()`。

`guess_kth(s,k)` 是 BM 加 Bostan–Mori。若已知真实递推阶数不超过 `d`，用至少 `2*d` 项恢复，并留额外项验证。只拟合有限项不能证明后续递推成立。

## 7. 反演、平移与斯特林数

前缀反演 `fanyan_1(g)`：

$$
g_k=\sum_{i=0}^k\binom{k}{i}f_i
\quad\Longrightarrow\quad
f_k=\sum_{i=0}^k(-1)^{k-i}\binom{k}{i}g_i.
$$

后缀反演 `fanyan_2(a)`，常用于“钦定若干条件成立”转“恰好若干条件成立”：

$$
a_k=\sum_{i=k}^{n-1}\binom{i}{k}b_i
\quad\Longrightarrow\quad
b_k=\sum_{i=k}^{n-1}(-1)^{i-k}\binom{i}{k}a_i.
$$

`_shift(f,c)` 返回 $f(x+c)$ 的全部系数。不要先截去原多项式高次项；平移后它们会贡献低次项。

| 接口 | 输出 |
| --- | --- |
| `get_S1_row(n)` | 无符号第一类斯特林数第 `n` 行，长度 `n+1` |
| `get_signed_S1_row(n)` | 上一行乘 $(-1)^{n-k}$ |
| `get_S2_row(n)` | 第二类斯特林数第 `n` 行，长度 `n+1` |
| `get_S1_col(n,k)` / `get_S2_col(n,k)` | 固定第 `k` 列，行号 `0..n-1` |
| `get_Bell(n)` | 贝尔数 `B[0..n-1]` |

用 $s(n,k)$ 表示无符号第一类、$S(n,k)$ 表示第二类，有：

$$
x^{\underline n}=\sum_{k=0}^n(-1)^{n-k}s(n,k)x^k,
\qquad x^n=\sum_{k=0}^n S(n,k)x^{\underline k}.
$$

## 8. 位运算与子集卷积

两数组补到相同的 $2^k$ 长度；分别正变换 `op=1`，逐项相乘，再逆变换 `op=-1`。XNOR 只在这 `k` 位内取反。

`subset_conv(a,b,k)` 计算不交子集拆分：

$$
c[S]=\sum_{T\subseteq S}a[T]b[S\setminus T].
$$

`subset_ln(a,k)` 要求 `a[0]=1`；`subset_exp(a,k)` 要求 `a[0]=0`。输入长度均为 $2^k$。

注意内存：本版 `subset_conv` 的三组分层数组约占 $12(k+1)2^k$ 字节；`k=20` 时仅这部分约 **252 MiB**，不能在 256 MiB 限制下直接使用。

## 9. 任意模数与分圆多项式

`mul_any_mod(a,b,M)` 支持 `1 <= M <= 1000000009`，包括合数和负输入（自动归一化）。NTT 分支的补齐长度不超过 $2^{21}$；三模 CRT 需要真实非负卷积系数小于三模之积，此接口的模数与长度限制满足这一条件。

`get_cyclotomic(n)` 返回 $\Phi_n(x)$ 的系数模 $P$，要求 `n>=1`；修订版使用截断形式幂级数乘除，复杂度 $O(n\tau(n))$ 量级，适合较小规模。特别地 $\Phi_1=x-1$。

## 提交前看这六项

1. `n` 是项数，数组下标与递推起点是否一致？
2. 常数项满足求逆、对数、指数、开根的条件吗？
3. 阶乘/逆元表是否覆盖中间迭代，NTT 长度是否超限？
4. EGF 是否先除阶乘、最后乘回阶乘？
5. 多测是否清空 CDQ 累加数组，插值点是否互异？
6. 是否误把浮点 FFT 或有限项猜递推当成正确性保证？

## 附录：完整模板

以下代码与同目录 `polynomial.hpp` 一致。按函数名搜索；复制整段后自行添加 `main()`。

```cpp
#pragma once
// C++17; single translation unit contest template.
#include <bits/stdc++.h>
#define ll long long
#define ld double
#define mod 998244353
const ld PI = acos(-1.0);
using std::string;
using std::vector;

int read() {
    int p = 0, flg = 1;
    char c = getchar();
    while (c < '0' || c > '9') {
        if (c == '-') flg = -1;
        c = getchar();
    }
    while (c >= '0' && c <= '9') {
        p = p * 10 + c - '0';
        c = getchar();
    }
    return p * flg;
}
void write_pos(int x) {
    if (!x) return;
    write_pos(x / 10);
    putchar(x % 10 + '0');
}
void write(int x) {
    if (x == 0) { putchar('0'); return; }
    if (x < 0) { putchar('-'); x = -x; }
    write_pos(x);
}

namespace Poly {
    using poly = std::vector<int>;
    poly r, w{0, 1}, invnum, invfac, fac;

    // ==================== 1. 基础模运算与工具函数 ====================
    inline int add(int x, int y) { return x + y >= mod ? x + y - mod : x + y; }
    inline int dec(int x, int y) { return x - y < 0 ? x - y + mod : x - y; }
    inline int mul_mod(int x, int y) { return 1ll * x * y % mod; }
    inline int ext(int n) { return n <= 1 ? 1 : (1 << (std::__lg(n - 1) + 1)); }
    int qpow(int a, ll b) {
        int res = 1;
        a = (a % mod + mod) % mod;
        for (; b; b >>= 1, a = 1ll * a * a % mod)
            if (b & 1) res = 1ll * res * a % mod;
        return res;
    }
    inline int get_inv(int x) { return qpow(x, mod - 2); }
    void get_r(int n) {
        assert(n >= 1 && (n & (n - 1)) == 0);
        r.resize(n);
        for (int i = 0; i < n; i++) r[i] = (r[i >> 1] >> 1) | (i & 1 ? n >> 1 : 0);
    }
    void print(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return;
        for (int i = 0; i < n; i++) printf("%d%c", i < (int)a.size() ? a[i] : 0, " \n"[i == n - 1]);
    }
    // 截取或补零至前 n 项 (mod x^n)
    inline poly slice(const poly &a, int n) {
        poly res(n, 0);
        int lim = std::min((int)a.size(), n);
        for (int i = 0; i < lim; i++) res[i] = a[i];
        return res;
    }
    int C_binom(int n, int m) {
        if (m < 0 || m > n) return 0;
        return 1ll * fac[n] * invfac[m] % mod * invfac[n - m] % mod;
    }

    // lim 为阶乘/逆元最大下标 + 1；单位根与位逆序表按需扩容。
    void init_poly(int lim = 2) {
        lim = std::max(lim, 2);
        assert(lim < mod);
        invnum.assign(lim, 1); fac.assign(lim, 1); invfac.assign(lim, 1);
        for (int i = 2; i < lim; i++)
            invnum[i] = 1ll * (mod - mod / i) * invnum[mod % i] % mod;
        for (int i = 1; i < lim; i++) {
            fac[i] = 1ll * fac[i - 1] * i % mod;
            invfac[i] = 1ll * invfac[i - 1] * invnum[i] % mod;
        }
    }
    void ensure_ntt_w(int n) {
        assert(n >= 1 && (n & (n - 1)) == 0 && n <= (1 << 23));
        int cur = w.size();
        if (cur >= n) return;
        w.resize(n);
        for (int k = cur * 2; k <= n; k <<= 1) {
            int m = k >> 1, root = qpow(3, (mod - 1) / k);
            w[m] = 1;
            for (int i = m + 1; i < k; i++) w[i] = 1ll * w[i - 1] * root % mod;
        }
    }

    // ==================== 2. Cipolla 模意义二次剩余 ====================
    namespace Cipolla {
        int I2;
        struct Comp {
            int x, y;
            Comp(int _x = 0, int _y = 0) : x(_x), y(_y) {}
            Comp operator*(const Comp &b) const {
                return Comp((1ll * x * b.x + 1ll * y * b.y % mod * I2) % mod,
                            (1ll * x * b.y + 1ll * y * b.x) % mod);
            }
        };
        Comp cpow(Comp a, int b) {
            Comp res(1, 0);
            for (; b; b >>= 1, a = a * a)
                if (b & 1) res = res * a;
            return res;
        }
        // 求解 x^2 = n (mod 998244353)，返回较小正根；无解返回 -1
        int solve_sqrt(int n) {
            n = (n % mod + mod) % mod;
            if (n == 0) return 0;
            if (qpow(n, (mod - 1) >> 1) != 1) return -1;
            static std::mt19937 rng(199909);
            int a = rng() % mod;
            while (qpow((1ll * a * a - n + mod) % mod, (mod - 1) >> 1) != mod - 1)
                a = rng() % mod;
            I2 = (1ll * a * a - n + mod) % mod;
            int x = cpow(Comp(a, 1), (mod + 1) >> 1).x;
            return std::min(x, mod - x);
        }
    }
    using Cipolla::solve_sqrt;


    // ==================== 3. NTT、FFT、基础卷积与运算符重载 ====================
    void NTT(poly &a, int n, int op) {
        ensure_ntt_w(n);
        if ((int)a.size() < n) a.resize(n, 0);
        int *p = a.data();
        for (int i = 0; i < n; i++) if (i < r[i]) std::swap(p[i], p[r[i]]);
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1) {
            for (int i = 0; i < n; i += k)
                for (int j = i, *x = w.data() + m; j < i + m; x++, j++) {
                    int v = 1ll * p[j + m] * (*x) % mod;
                    p[j + m] = dec(p[j], v);
                    p[j] = add(p[j], v);
                }
        }
        if (op == -1) {
            std::reverse(p + 1, p + n);
            for (int i = 0, v = qpow(n, mod - 2); i < n; i++) p[i] = 1ll * p[i] * v % mod;
        }
    }

    poly operator+(const poly &a, const poly &b) {
        poly c(std::max(a.size(), b.size()), 0);
        for (size_t i = 0; i < a.size(); i++) c[i] = a[i];
        for (size_t i = 0; i < b.size(); i++) c[i] = add(c[i], b[i]);
        return c;
    }

    poly operator-(const poly &a, const poly &b) {
        poly c(std::max(a.size(), b.size()), 0);
        for (size_t i = 0; i < a.size(); i++) c[i] = a[i];
        for (size_t i = 0; i < b.size(); i++) c[i] = dec(c[i], b[i]);
        return c;
    }

    // 标准卷积: 返回长度为 a.size() + b.size() - 1 的多项式 (小度数自动切换暴力卷积加速分治)
    poly mul(poly a, poly b) {
        int n = a.size(), m = b.size();
        if (!n || !m) return {};
        if (std::min(n, m) <= 32) {
            poly c(n + m - 1, 0);
            for (int i = 0; i < n; i++) if (a[i])
                for (int j = 0; j < m; j++)
                    c[i + j] = (c[i + j] + 1ll * a[i] * b[j]) % mod;
            return c;
        }
        int tot = n + m - 1, l = ext(tot);
        a.resize(l, 0); b.resize(l, 0);
        get_r(l);
        NTT(a, l, 1); NTT(b, l, 1);
        for (int i = 0; i < l; i++) a[i] = 1ll * a[i] * b[i] % mod;
        NTT(a, l, -1);
        a.resize(tot);
        return a;
    }

    poly operator*(const poly &a, const poly &b) { return mul(a, b); }

    // 转置乘法 (差卷积): c[k] = sum_{i=0}^{m-1} a[k+i] * b[i], 输出前 out_len 项
    poly mulT(const poly &a, const poly &b, int out_len) {
        int n = a.size(), m = b.size();
        if (!n || !m || out_len <= 0) return poly(std::max(0, out_len), 0);
        poly rev_b(b.rbegin(), b.rend());
        poly prod = mul(a, rev_b);
        poly c(out_len, 0);
        for (int i = 0; i < out_len; i++)
            if (i + m - 1 < (int)prod.size()) c[i] = prod[i + m - 1];
        return c;
    }

    // -------------------- 复数 FFT (按需预计算单位根 cw[]) --------------------
    struct Complex {
        ld x, y;
        Complex(ld _x = 0, ld _y = 0) : x(_x), y(_y) {}
        inline Complex operator+(const Complex &b) const { return Complex(x + b.x, y + b.y); }
        inline Complex operator-(const Complex &b) const { return Complex(x - b.x, y - b.y); }
        inline Complex operator*(const Complex &b) const { return Complex(x * b.x - y * b.y, x * b.y + y * b.x); }
    };

    std::vector<Complex> cw;
    void ensure_fft_w(int n) {
        int cur = cw.size();
        if (cur >= n) return;
        cw.resize(n);
        for (int k = std::max(2, cur ? (cur << 1) : 2); k <= n; k <<= 1) {
            int m = k >> 1;
            for (int j = 0; j < m; j++)
                cw[m + j] = Complex(cos(2.0 * PI * j / k), sin(2.0 * PI * j / k));
        }
    }

    void FFT(std::vector<Complex> &a, int n, int op) {
        if ((int)a.size() < n) a.resize(n);
        ensure_fft_w(n);
        Complex *p = a.data();
        const Complex *wt = cw.data();
        for (int i = 0; i < n; i++) if (i < r[i]) std::swap(p[i], p[r[i]]);
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1) {
            for (int i = 0; i < n; i += k)
                for (int j = i; j < i + m; j++) {
                    Complex v = p[j + m] * wt[m + j - i];
                    p[j + m] = p[j] - v;
                    p[j] = p[j] + v;
                }
        }
        if (op == -1) {
            std::reverse(p + 1, p + n);
            ld inv_n = 1.0 / n;
            for (int i = 0; i < n; i++) { p[i].x *= inv_n; p[i].y *= inv_n; }
        }
    }

    // 非模数整数卷积 (支持负数；浮点误差需按数据范围评估，无统一精确阈值)
    std::vector<ll> mul_fft(const std::vector<ll> &a, const std::vector<ll> &b) {
        int n = a.size(), m = b.size();
        if (!n || !m) return {};
        int tot = n + m - 1;
        if (std::min(n, m) <= 32) {
            std::vector<ll> c(tot, 0);
            for (int i = 0; i < n; i++) if (a[i])
                for (int j = 0; j < m; j++) c[i + j] += a[i] * b[j];
            return c;
        }
        int l = ext(tot);
        std::vector<Complex> A(l), B(l);
        for (int i = 0; i < n; i++) A[i].x = (ld)a[i];
        for (int i = 0; i < m; i++) B[i].x = (ld)b[i];
        get_r(l);
        FFT(A, l, 1); FFT(B, l, 1);
        for (int i = 0; i < l; i++) A[i] = A[i] * B[i];
        FFT(A, l, -1);
        std::vector<ll> c(tot);
        for (int i = 0; i < tot; i++) c[i] = std::llround(A[i].x);
        return c;
    }

    // 实数卷积 (概率 / 期望 DP 转移)
    std::vector<ld> mul_fft_real(const std::vector<ld> &a, const std::vector<ld> &b) {
        int n = a.size(), m = b.size();
        if (!n || !m) return {};
        int tot = n + m - 1, l = ext(tot);
        std::vector<Complex> A(l), B(l);
        for (int i = 0; i < n; i++) A[i].x = a[i];
        for (int i = 0; i < m; i++) B[i].x = b[i];
        get_r(l);
        FFT(A, l, 1); FFT(B, l, 1);
        for (int i = 0; i < l; i++) A[i] = A[i] * B[i];
        FFT(A, l, -1);
        std::vector<ld> c(tot);
        for (int i = 0; i < tot; i++) c[i] = A[i].x;
        return c;
    }


    // ==================== 4. 多项式全家桶核心 (求逆/微积分/ln/exp/sqrt/pow/div/三角) ====================
    poly _inv(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        assert(!a.empty() && a[0] != 0);
        poly b = {qpow(a[0], mod - 2)}, c, d;
        int lim = ext(n);
        b.reserve(lim);
        for (int k = 2; k <= lim; k <<= 1) {
            int cur = std::min(k, (int)a.size());
            c.assign(k << 1, 0);
            d.assign(k << 1, 0);
            for (int i = 0; i < cur; i++) c[i] = a[i];
            for (int i = 0; i < (k >> 1); i++) d[i] = b[i];
            get_r(k); NTT(d, k, 1);
            for (int i = 0; i < k; i++) d[i] = 1ll * d[i] * d[i] % mod;
            NTT(d, k, -1);
            get_r(k << 1); NTT(c, k << 1, 1); NTT(d, k << 1, 1);
            for (int i = 0; i < (k << 1); i++) c[i] = 1ll * c[i] * d[i] % mod;
            NTT(c, k << 1, -1);
            b.resize(k, 0);
            for (int i = 0; i < k; i++) b[i] = (2ll * b[i] - c[i] + mod) % mod;
        }
        b.resize(n);
        return b;
    }

    poly _diff(const poly &a) {
        int n = a.size();
        if (n <= 1) return {0};
        poly b(n - 1);
        for (int i = 1; i < n; i++) b[i - 1] = 1ll * i * a[i] % mod;
        return b;
    }

    poly _integ(const poly &a) {
        int n = a.size();
        poly b(n + 1, 0);
        for (int i = 1; i <= n; i++) b[i] = 1ll * invnum[i] * a[i - 1] % mod;
        return b;
    }

    poly _ln(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        assert(!a.empty() && a[0] == 1);
        if (n == 1) return {0};
        poly d = _diff(slice(a, n));
        poly c = mul(d, _inv(a, n));
        c.resize(n - 1, 0);
        return _integ(c);
    }

    poly _exp(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        assert(a.empty() || a[0] == 0);
        poly b = {1};
        int lim = ext(n);
        for (int k = 2; k <= lim; k <<= 1) {
            poly c = _ln(b, k);
            int cur = std::min(k, (int)a.size());
            for (int i = 0; i < k; i++) c[i] = dec(i < cur ? a[i] : 0, c[i]);
            c[0] = add(c[0], 1);
            b = mul(b, c);
            b.resize(k, 0);
        }
        b.resize(n);
        return b;
    }

    // 多项式开根 (支持 a[0] 为任意二次剩余；当 a[0]==1 时无需 Cipolla)
    poly _sqrt(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        static const int inv2 = (mod + 1) >> 1;
        assert(!a.empty() && a[0] != 0);
        int b0 = (a[0] == 1) ? 1 : solve_sqrt(a[0]);
        assert(b0 != -1);
        poly b = {b0};
        int lim = ext(n);
        for (int k = 2; k <= lim; k <<= 1) {
            poly c = slice(a, k);
            poly d = mul(c, _inv(b, k));
            b.resize(k, 0);
            for (int i = 0; i < k; i++) b[i] = 1ll * (b[i] + d[i]) * inv2 % mod;
        }
        b.resize(n);
        return b;
    }

    // 多项式快速幂: b(x) = a(x)^k mod x^n (支持 a[0]=0 或任意非零常数项)
    poly _pow(const poly &a, int n, const string &k) {
        if (n == 0) return {};
        int u = 0, k1 = 0, k2 = 0;
        ll k_lim = 0;
        poly b(n, 0);
        for (char ch : k) {
            int dig = ch - '0';
            k1 = (10ll * k1 + dig) % mod;
            k2 = (10ll * k2 + dig) % (mod - 1);
            k_lim = std::min((ll)n, k_lim * 10 + dig);
        }
        if (k_lim == 0 && k1 == 0 && k2 == 0) {
            b[0] = 1;
            return b;
        }
        int sz = a.size();
        for (u = 0; u < sz && u < n && !a[u]; u++);
        if (u == sz || u == n || 1ll * u * k_lim >= n) return b;
        int rem = n - u * k_lim;
        poly c(rem, 0);
        int inv_au = qpow(a[u], mod - 2);
        for (int i = 0; i < rem && i + u < sz; i++) c[i] = 1ll * a[i + u] * inv_au % mod;
        poly d = _ln(c, rem);
        for (int i = 0; i < rem; i++) d[i] = 1ll * d[i] * k1 % mod;
        c = _exp(d, rem);
        int shift = u * k_lim, pow_au = qpow(a[u], k2);
        for (int i = shift; i < n; i++) b[i] = 1ll * c[i - shift] * pow_au % mod;
        return b;
    }

    // 常数项 a[0]=1 的多项式快速幂简化版
    poly _pow_p(const poly &a, int n, const string &k) {
        int k1 = 0;
        for (char ch : k) k1 = (10ll * k1 + ch - '0') % mod;
        poly d = _ln(a, n);
        for (int i = 0; i < n; i++) d[i] = 1ll * d[i] * k1 % mod;
        return _exp(d, n);
    }

    // 多项式带余除法: a(x) = b(x) * q(x) + r(x), 返回 {q, r}
    std::pair<poly, poly> _div(const poly &a, const poly &b) {
        int n = a.size(), m = b.size();
        while (n > 0 && a[n - 1] == 0) n--;
        while (m > 0 && b[m - 1] == 0) m--;
        assert(m > 0);
        if (n < m) return {{0}, slice(a, std::max(1, m - 1))};
        int l = n - m + 1;
        poly c(l), d(l, 0);
        for (int i = 0; i < l; i++) c[i] = a[n - 1 - i];
        for (int i = 0; i < l && i < m; i++) d[i] = b[m - 1 - i];
        poly q = mul(c, _inv(d, l));
        q.resize(l);
        std::reverse(q.begin(), q.end());
        poly prod = mul(q, slice(b, m));
        poly r(std::max(1, m - 1), 0);
        for (int i = 0; i < m - 1; i++) r[i] = dec(i < n ? a[i] : 0, i < (int)prod.size() ? prod[i] : 0);
        return {q, r};
    }

    poly operator/(const poly &a, const poly &b) { return _div(a, b).first; }
    poly operator%(const poly &a, const poly &b) { return _div(a, b).second; }
    poly _mod(const poly &a, const poly &b) { return _div(a, b).second; }

    // 多项式三角函数与反三角函数 (需满足 a[0] == 0)
    poly _sin(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        const int img = qpow(3, (mod - 1) >> 2);
        const int inv2i = qpow(2ll * img % mod, mod - 2);
        poly c = slice(a, n);
        for (int i = 0; i < n; i++) c[i] = 1ll * c[i] * img % mod;
        poly e1 = _exp(c, n), e2 = _inv(e1, n), b(n);
        for (int i = 0; i < n; i++) b[i] = 1ll * dec(e1[i], e2[i]) * inv2i % mod;
        return b;
    }

    poly _cos(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        const int img = qpow(3, (mod - 1) >> 2);
        const int inv2 = (mod + 1) >> 1;
        poly c = slice(a, n);
        for (int i = 0; i < n; i++) c[i] = 1ll * c[i] * img % mod;
        poly e1 = _exp(c, n), e2 = _inv(e1, n), b(n);
        for (int i = 0; i < n; i++) b[i] = 1ll * add(e1[i], e2[i]) * inv2 % mod;
        return b;
    }

    poly _asin(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        if (n == 1) return {0};
        poly s = slice(a, n);
        poly c = mul(s, s);
        c.resize(n, 0);
        for (int i = 0; i < n; i++) c[i] = dec(0, c[i]);
        c[0] = add(c[0], 1);
        poly d = _inv(_sqrt(c, n), n);
        poly prod = mul(_diff(s), d);
        prod.resize(n - 1, 0);
        return _integ(prod);
    }

    poly _atan(const poly &a, int n = -1) {
        if (n == -1) n = a.size();
        if (n == 0) return {};
        if (n == 1) return {0};
        poly s = slice(a, n);
        poly c = mul(s, s);
        c.resize(n, 0);
        c[0] = add(c[0], 1);
        poly d = _inv(c, n);
        poly prod = mul(_diff(s), d);
        prod.resize(n - 1, 0);
        return _integ(prod);
    }


    // ==================== 5. 分治 NTT 全场景、分治乘积与启发式合并 ====================
    // 5.1 通用半在线分治 NTT: g 已知, f[i] = (已累加的初始值 + sum_{j=1}^i f[i-j]*g[j]) 再经 on_leaf(i, f[i]) 后处理
    //   - 普通半在线 (P4721): f[0]=1, on_leaf 留空
    //   - 多项式 exp : f[0]=1, g[k]=k*d[k]（d 为普通幂基下的输入系数）, on_leaf: if (i) v = 1ll*v*invnum[i]%mod;
    //   - 城市规划/ln : f[i]=2^C(i,2)/(i-1)!, g[k]=-2^C(k,2)/k!, 调用 cdq_half(1, n, f, g)
    //   - 若同时含整除项 sum_{d|i, d<i} w(d, f[d]): 在 on_leaf 中算完 f[i] 后直接 for (m = 2*i; m <= maxn; m += i) 更新 f[m]
    template <class Func>
    void cdq_half(int l, int r, poly &f, const poly &g, Func &&on_leaf) {
        if (l == r) {
            on_leaf(l, f[l]);
            return;
        }
        int mid = (l + r) >> 1;
        cdq_half(l, mid, f, g, on_leaf);
        int lim = std::min((int)g.size(), r - l + 1);
        if (lim > 1) {
            poly A(f.begin() + l, f.begin() + mid + 1);
            poly B(g.begin() + 1, g.begin() + lim);
            poly C = mul(A, B);
            for (int i = mid + 1; i <= r; i++)
                if (i - l - 1 < (int)C.size()) f[i] = add(f[i], C[i - l - 1]);
        }
        cdq_half(mid + 1, r, f, g, on_leaf);
    }

    // 简化版半在线分治 NTT (无叶子后处理): f[i] = sum_{j=1}^i f[i-j] * g[j]
    void cdq(int l, int r, poly &f, const poly &g) {
        cdq_half(l, r, f, g, [](int, int &) {});
    }

    // 5.2 在线自卷积 (1-indexed): f[i] = (初值 + sum_{j=1}^{i-1} f[j]*f[i-j]) 经 on_leaf(i, f[i]) 结算
    //     严格支持任意区间 [1, n] (无需补齐 2 的幂)，零重叠算重
    template <class Func>
    void cdq_self(int l, int r, poly &f, Func &&on_leaf) {
        if (l == r) {
            on_leaf(l, f[l]);
            return;
        }
        int mid = (l + r) >> 1;
        cdq_self(l, mid, f, on_leaf);
        // Case A: 两个下标都在 [l, mid] 内 (贡献 x1)
        if (2 * l <= r) {
            poly A(f.begin() + l, f.begin() + mid + 1);
            poly C = mul(A, A);
            for (int i = std::max(mid + 1, 2 * l); i <= r; i++)
                if (i - 2 * l < (int)C.size()) f[i] = add(f[i], C[i - 2 * l]);
        }
        // Case B: 一个在 [l, mid], 一个在 [1, min(l-1, r-l)] (对称出现两次, 贡献 x2)
        int lim = std::min(l - 1, r - l);
        if (lim >= 1) {
            poly A(f.begin() + l, f.begin() + mid + 1);
            poly B(f.begin() + 1, f.begin() + lim + 1);
            poly C = mul(A, B);
            for (int i = mid + 1; i <= r; i++)
                if (i - l - 1 < (int)C.size()) f[i] = add(f[i], add(C[i - l - 1], C[i - l - 1]));
        }
        cdq_self(mid + 1, r, f, on_leaf);
    }

    // 5.3 整除型在线互卷积 (1-indexed, 如无标号有根树 / Euler 变换):
    //     f[i] = (初值 + sum_{j=1}^{i-1} f[i-j]*g[j]) 经 on_leaf(i, f, g) 结算 f[i] 并沿倍数更新 g[k*i]
    //     严格支持任意 n (无需补齐 2 的幂)
    template <class Func>
    void cdq_div(int l, int r, poly &f, poly &g, Func &&on_leaf) {
        if (l == r) {
            on_leaf(l, f, g);
            return;
        }
        int mid = (l + r) >> 1;
        cdq_div(l, mid, f, g, on_leaf);
        // Case A: f_a 与 g_b 下标均在 [l, mid]
        if (2 * l <= r) {
            poly A(f.begin() + l, f.begin() + mid + 1);
            poly B(g.begin() + l, g.begin() + mid + 1);
            poly C = mul(A, B);
            for (int i = std::max(mid + 1, 2 * l); i <= r; i++)
                if (i - 2 * l < (int)C.size()) f[i] = add(f[i], C[i - 2 * l]);
        }
        // Case B: 一个在 [l, mid], 另一个在 [1, min(l-1, r-l)]
        int lim = std::min(l - 1, r - l);
        if (lim >= 1) {
            poly f1(f.begin() + l, f.begin() + mid + 1), g1(g.begin() + 1, g.begin() + lim + 1);
            poly f2(f.begin() + 1, f.begin() + lim + 1), g2(g.begin() + l, g.begin() + mid + 1);
            poly C = mul(f1, g1), D = mul(f2, g2);
            for (int i = mid + 1; i <= r; i++) {
                int idx = i - l - 1;
                if (idx < (int)C.size()) f[i] = add(f[i], C[idx]);
                if (idx < (int)D.size()) f[i] = add(f[i], D[idx]);
            }
        }
        cdq_div(mid + 1, r, f, g, on_leaf);
    }

    // 快捷封装: 无标号有根树计数 (P5900), f[1]=1, f[i]=1/(i-1)*sum_{j=1}^{i-1} f[i-j]*g[j], g[j]=sum_{d|j} d*f[d]
    void cdq2(int l, int r, int maxn, poly &f, poly &g) {
        cdq_div(l, r, f, g, [&](int pos, poly &F, poly &G) {
            if (pos != 1) F[pos] = 1ll * F[pos] * invnum[pos - 1] % mod;
            for (int i = pos; i <= maxn; i += pos)
                G[i] = add(G[i], 1ll * pos * F[pos] % mod);
        });
    }

    // 分治乘积: 求 prod_{i=l}^r (1 - a[i]*x)
    poly mul_solve(int l, int r, const poly &a) {
        if (l > r) return {1};
        if (l == r) return {1, dec(0, a[l])};
        int mid = (l + r) >> 1;
        return mul(mul_solve(l, mid, a), mul_solve(mid + 1, r, a));
    }

    // 启发式合并 (Huffman 树顺序合并多个多项式，传入 vector<poly>)
    poly huffman_merge(std::vector<poly> polys) {
        if (polys.empty()) return {1};
        auto cmp = [&](int i, int j) { return polys[i].size() > polys[j].size(); };
        std::priority_queue<int, std::vector<int>, decltype(cmp)> pq(cmp);
        for (int i = 0; i < (int)polys.size(); i++) pq.push(i);
        while (pq.size() > 1) {
            int i = pq.top(); pq.pop();
            int j = pq.top(); pq.pop();
            polys[i] = mul(std::move(polys[i]), std::move(polys[j]));
            polys[j].clear();
            pq.push(i);
        }
        return polys[pq.top()];
    }


    // ==================== 6. 多项式多点求值与快速插值 ====================
#define ls(x) (x << 1)
#define rs(x) (x << 1 | 1)
    std::vector<poly> _eval_tr;
    void _eval_build(int u, int l, int r, const poly &x) {
        if (l == r) {
            _eval_tr[u] = {1, dec(0, x[l])};
            return;
        }
        int mid = (l + r) >> 1;
        _eval_build(ls(u), l, mid, x);
        _eval_build(rs(u), mid + 1, r, x);
        _eval_tr[u] = mul(_eval_tr[ls(u)], _eval_tr[rs(u)]);
    }

    void _eval_dfs(int u, int l, int r, const poly &cur, poly &y) {
        if (l == r) {
            if (l < (int)y.size()) y[l] = cur[0];
            return;
        }
        int mid = (l + r) >> 1;
        int szL = _eval_tr[ls(u)].size(), szR = _eval_tr[rs(u)].size();
        _eval_dfs(ls(u), l, mid, mulT(cur, _eval_tr[rs(u)], szL - 1), y);
        _eval_dfs(rs(u), mid + 1, r, mulT(cur, _eval_tr[ls(u)], szR - 1), y);
    }

    // 多点求值 (0-indexed): 给定多项式 f 和点集 x[0..m-1]，返回 y[0..m-1] = f(x[0..m-1])
    poly poly_eval(const poly &f, const poly &x) {
        int n = f.size(), m = x.size();
        if (m == 0) return {};
        if (n == 0) return poly(m, 0);
        int k = std::max(n, m);
        _eval_tr.assign((k << 2) + 5, {});
        poly x_ext = slice(x, k);
        _eval_build(1, 0, k - 1, x_ext);
        poly inv_root = _inv(_eval_tr[1], k);
        poly f_pad = slice(f, 2 * k - 1);
        poly init_v = mulT(f_pad, inv_root, k);
        poly y(m, 0);
        _eval_dfs(1, 0, k - 1, init_v, y);
        return y;
    }

    std::vector<poly> _interp_tr;
    void _interp_build(int u, int l, int r, const poly &x) {
        if (l == r) {
            _interp_tr[u] = {dec(0, x[l]), 1};
            return;
        }
        int mid = (l + r) >> 1;
        _interp_build(ls(u), l, mid, x);
        _interp_build(rs(u), mid + 1, r, x);
        _interp_tr[u] = mul(_interp_tr[ls(u)], _interp_tr[rs(u)]);
    }

    poly _interp_dfs(int u, int l, int r, const poly &w_val) {
        if (l == r) return {w_val[l]};
        int mid = (l + r) >> 1;
        poly L_f = _interp_dfs(ls(u), l, mid, w_val);
        poly R_f = _interp_dfs(rs(u), mid + 1, r, w_val);
        return mul(L_f, _interp_tr[rs(u)]) + mul(R_f, _interp_tr[ls(u)]);
    }

    // O(n log^2 n) 快速插值 (0-indexed): 已知 n 个点 (x[0..n-1], y[0..n-1])，返回 n-1 次多项式 f[0..n-1]
    poly poly_interp(const poly &x, const poly &y) {
        int n = x.size();
        assert(x.size() == y.size());
        if (n <= 0) return {};
        _interp_tr.assign((n << 2) + 5, {});
        _interp_build(1, 0, n - 1, x);
        poly dM = _diff(_interp_tr[1]);
        poly val = poly_eval(dM, x);
        poly w_val(n);
        for (int i = 0; i < n; i++) {
            assert(val[i] != 0); // 插值点模 mod 意义下互异
            w_val[i] = 1ll * y[i] * qpow(val[i], mod - 2) % mod;
        }
        return _interp_dfs(1, 0, n - 1, w_val);
    }


    // ==================== 7. 常系数齐次线性递推与 Bostan-Mori ====================
    // Bostan-Mori: 求 [x^k] P(x) / Q(x)，其中 deg(P) < deg(Q) = n (Q 长度 n+1, Q[0]!=0)
    int bostan_mori(ll k, poly P, poly Q) {
        assert(k >= 0 && Q.size() >= 2 && Q[0] != 0 && P.size() < Q.size());
        int n = (int)Q.size() - 1;
        P.resize(n, 0);
        for (; k; k >>= 1) {
            poly mq = Q;
            for (int i = 1; i <= n; i += 2) mq[i] = dec(0, mq[i]);
            poly prod1 = mul(P, mq);
            poly prod2 = mul(Q, mq);
            int odd = k & 1;
            for (int i = 0; i < n; i++) P[i] = (2 * i + odd < (int)prod1.size()) ? prod1[2 * i + odd] : 0;
            for (int i = 0; i <= n; i++) Q[i] = (2 * i < (int)prod2.size()) ? prod2[2 * i] : 0;
        }
        return 1ll * P[0] * qpow(Q[0], mod - 2) % mod;
    }

    // 常系数齐次线性递推: 已知初值 f[0..d-1] 与递推系数 c[1..d] (c 长度为 d+1, c[0]=0)
    int linear_recurrence(ll k, const poly &f, const poly &c) {
        int d = (int)c.size() - 1;
        assert(k >= 0 && d >= 1 && (int)f.size() >= d);
        if (k < d) return f[k];
        poly Q(d + 1, 0);
        Q[0] = 1;
        for (int i = 1; i <= d; i++) Q[i] = dec(0, c[i]);
        poly P = mul(slice(f, d), Q);
        P.resize(d, 0);
        return bostan_mori(k, P, Q);
    }

    // Berlekamp-Massey: 给定数列 s[0..n-1]，返回最短齐次线性递推系数 c[0..d] (c[1..d] 有效, c[0]=0)
    poly berlekamp_massey(const poly &s) {
        poly cur, lst;
        int n = s.size(), f_pos = -1, delta = 0;
        for (int i = 0; i < n; i++) {
            int t = 0;
            for (size_t j = 0; j < cur.size(); j++)
                t = (t + 1ll * s[i - 1 - j] * cur[j]) % mod;
            if (t == s[i]) continue;
            if (f_pos == -1) {
                f_pos = i;
                delta = dec(s[i], t);
                cur.assign(i + 1, 0);
                continue;
            }
            poly tmp = cur;
            int mul_v = 1ll * dec(s[i], t) * qpow(delta, mod - 2) % mod;
            if (cur.size() < lst.size() + i - f_pos)
                cur.resize(lst.size() + i - f_pos, 0);
            cur[i - f_pos - 1] = add(cur[i - f_pos - 1], mul_v);
            for (size_t j = 0; j < lst.size(); j++)
                cur[i - f_pos + j] = dec(cur[i - f_pos + j], 1ll * mul_v * lst[j] % mod);
            if ((int)tmp.size() - i < (int)lst.size() - f_pos) {
                lst = tmp;
                f_pos = i;
                delta = dec(s[i], t);
            }
        }
        poly c(cur.size() + 1, 0);
        for (size_t i = 0; i < cur.size(); i++) c[i + 1] = cur[i];
        return c;
    }

    // 给定数列前 n 项 s[0..n-1]，自动通过 BM 求最短递推式并利用 Bostan-Mori 求第 k 项 (0-indexed)
    int guess_kth(const poly &s, ll k) {
        if (k < (ll)s.size()) return s[k];
        poly c = berlekamp_massey(s);
        if (c.size() <= 1) return 0;
        return linear_recurrence(k, s, c);
    }


    // ==================== 8. 二项式反演、平移与斯特林数 / 贝尔数 ====================
    // 二项式反演 1 (前缀型): 已知 g[k] = sum_{i=0}^k C(k,i) f[i], 返回 f[0..n-1]
    poly fanyan_1(const poly &g) {
        int n = g.size();
        poly c(n), d(n);
        for (int i = 0; i < n; i++) {
            c[i] = 1ll * g[i] * invfac[i] % mod;
            d[i] = (i & 1) ? dec(0, invfac[i]) : invfac[i];
        }
        poly f = mul(c, d);
        f.resize(n);
        for (int i = 0; i < n; i++) f[i] = 1ll * f[i] * fac[i] % mod;
        return f;
    }

    // 二项式反演 2 (后缀型): 已知 a[k] = sum_{i=k}^{n-1} C(i,k) b[i], 返回 b[0..n-1]
    poly fanyan_2(const poly &a) {
        int n = a.size();
        poly c(n), d(n);
        for (int i = 0; i < n; i++) {
            c[i] = 1ll * a[i] * fac[i] % mod * ((i & 1) ? mod - 1 : 1) % mod;
            d[i] = invfac[i];
        }
        poly b = mulT(c, d, n);
        for (int i = 0; i < n; i++)
            b[i] = 1ll * b[i] * invfac[i] % mod * ((i & 1) ? mod - 1 : 1) % mod;
        return b;
    }

    // 多项式平移: 计算 g(x) = f(x+c) mod x^n
    poly _shift(const poly &f, int c) {
        int n = f.size();
        c = (c % mod + mod) % mod;
        poly A(n), B(n);
        for (int i = 0, pc = 1; i < n; i++, pc = 1ll * pc * c % mod) {
            A[i] = 1ll * f[i] * fac[i] % mod;
            B[i] = 1ll * pc * invfac[i] % mod;
        }
        poly g = mulT(A, B, n);
        for (int i = 0; i < n; i++) g[i] = 1ll * g[i] * invfac[i] % mod;
        return g;
    }

    // 求解无符号第一类斯特林数第 n 行 (返回长度 n+1 的 poly)
    poly get_S1_row(int n) {
        if (n == 0) return {1};
        if (n == 1) return {0, 1};
        if (n & 1) {
            poly ans = get_S1_row(n - 1);
            ans.push_back(0);
            for (int i = n; i >= 1; i--) ans[i] = add(ans[i - 1], 1ll * ans[i] * (n - 1) % mod);
            ans[0] = 1ll * ans[0] * (n - 1) % mod;
            return ans;
        } else {
            poly half = get_S1_row(n >> 1);
            return mul(half, _shift(half, n >> 1));
        }
    }

    // 求解有符号第一类斯特林数第 n 行 (返回长度 n+1 的 poly)
    poly get_signed_S1_row(int n) {
        poly ans = get_S1_row(n);
        for (int i = 0; i <= n; i++)
            if ((n - i) & 1) ans[i] = dec(0, ans[i]);
        return ans;
    }

    // 求解第二类斯特林数第 n 行 (返回长度 n+1 的 poly)
    poly get_S2_row(int n) {
        poly c(n + 1), d(n + 1);
        for (int i = 0; i <= n; i++) {
            c[i] = (i & 1) ? dec(0, invfac[i]) : invfac[i];
            d[i] = 1ll * qpow(i, n) * invfac[i] % mod;
        }
        poly ans = mul(c, d);
        ans.resize(n + 1);
        return ans;
    }

    // 求解无符号第一类斯特林数第 k 列，返回前 n 项 (0 .. n-1)
    poly get_S1_col(int n, int k) {
        poly ans(n, 0);
        if (k >= n) return ans;
        if (k == 0) { ans[0] = 1; return ans; }
        int m = n - k;
        poly A(m);
        for (int i = 0; i < m; i++) A[i] = invnum[i + 1];
        poly B = _ln(A, m);
        for (int i = 0; i < m; i++) B[i] = 1ll * B[i] * k % mod;
        poly C = _exp(B, m);
        int inv_k = invfac[k];
        for (int i = k; i < n; i++) ans[i] = 1ll * C[i - k] * inv_k % mod * fac[i] % mod;
        return ans;
    }

    // 求解第二类斯特林数第 k 列，返回前 n 项 (0 .. n-1)
    poly get_S2_col(int n, int k) {
        poly ans(n, 0);
        if (k >= n) return ans;
        if (k == 0) { ans[0] = 1; return ans; }
        int m = n - k;
        poly A(m);
        for (int i = 0; i < m; i++) A[i] = invfac[i + 1];
        poly B = _ln(A, m);
        for (int i = 0; i < m; i++) B[i] = 1ll * B[i] * k % mod;
        poly C = _exp(B, m);
        int inv_k = invfac[k];
        for (int i = k; i < n; i++) ans[i] = 1ll * C[i - k] * inv_k % mod * fac[i] % mod;
        return ans;
    }

    // 求前 n 个贝尔数 (0 到 n-1)
    poly get_Bell(int n) {
        poly A(n, 0);
        for (int i = 1; i < n; i++) A[i] = invfac[i];
        poly ans = _exp(A, n);
        for (int i = 0; i < n; i++) ans[i] = 1ll * ans[i] * fac[i] % mod;
        return ans;
    }

    int solve_stirling_inv_fn(int n, const poly &g) {
        poly S2 = get_S2_row(n);
        int fn = 0;
        for (int k = 0; k <= n; k++) fn = add(fn, 1ll * S2[k] * g[k] % mod);
        return fn;
    }

    int solve_stirling_inv_gn(int n, const poly &f) {
        poly S1 = get_S1_row(n);
        int gn = 0;
        for (int k = 0; k <= n; k++) {
            int term = 1ll * S1[k] * f[k] % mod;
            if ((n - k) & 1) gn = dec(gn, term);
            else gn = add(gn, term);
        }
        return gn;
    }


    // ==================== 9. FWT 位运算卷积与子集卷积 ====================
    void FWT_or(poly &a, int op) {
        int n = a.size();
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1)
            for (int i = 0; i < n; i += k)
                for (int j = i; j < i + m; j++)
                    a[j + m] = (op == 1 ? add(a[j + m], a[j]) : dec(a[j + m], a[j]));
    }
    void FWT_and(poly &a, int op) {
        int n = a.size();
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1)
            for (int i = 0; i < n; i += k)
                for (int j = i; j < i + m; j++)
                    a[j] = (op == 1 ? add(a[j], a[j + m]) : dec(a[j], a[j + m]));
    }
    void FWT_xor(poly &a, int op) {
        static const int inv2 = (mod + 1) >> 1;
        int n = a.size();
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1)
            for (int i = 0; i < n; i += k)
                for (int j = i; j < i + m; j++) {
                    int x = a[j], y = a[j + m];
                    a[j] = add(x, y);
                    a[j + m] = dec(x, y);
                    if (op == -1) {
                        a[j] = 1ll * a[j] * inv2 % mod;
                        a[j + m] = 1ll * a[j + m] * inv2 % mod;
                    }
                }
    }
    void FWT_xnor(poly &a, int op) {
        static const int inv2 = (mod + 1) >> 1;
        int n = a.size();
        for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1)
            for (int i = 0; i < n; i += k)
                for (int j = i; j < i + m; j++) {
                    int x = a[j], y = a[j + m];
                    if (op == 1) {
                        a[j] = dec(y, x);
                        a[j + m] = add(x, y);
                    } else {
                        a[j] = 1ll * dec(y, x) * inv2 % mod;
                        a[j + m] = 1ll * add(x, y) * inv2 % mod;
                    }
                }
    }

    // 子集卷积: c[S] = sum_{T \subseteq S} a[T] * b[S \setminus T], n = 2^lim (lim <= 20)
    poly subset_conv(const poly &a, const poly &b, int lim) {
        int n = 1 << lim;
        std::vector<poly> fa(lim + 1, poly(n, 0)), fb(lim + 1, poly(n, 0)), fc(lim + 1, poly(n, 0));
        for (int s = 0; s < n; s++) {
            int pc = __builtin_popcount(s);
            fa[pc][s] = a[s];
            fb[pc][s] = b[s];
        }
        for (int i = 0; i <= lim; i++) { FWT_or(fa[i], 1); FWT_or(fb[i], 1); }
        for (int i = 0; i <= lim; i++)
            for (int j = 0; i + j <= lim; j++)
                for (int s = 0; s < n; s++)
                    fc[i + j][s] = (fc[i + j][s] + 1ll * fa[i][s] * fb[j][s]) % mod;
        for (int i = 0; i <= lim; i++) FWT_or(fc[i], -1);
        poly c(n);
        for (int s = 0; s < n; s++) c[s] = fc[__builtin_popcount(s)][s];
        return c;
    }

    // 集合幂级数 ln: 已知任意子图集合幂级数 a[0..2^lim-1] (a[0]=1), 返回连通子图集合幂级数 b
    poly subset_ln(const poly &a, int lim) {
        int n = 1 << lim;
        std::vector<poly> fa(lim + 1, poly(n, 0)), fb(lim + 1, poly(n, 0));
        for (int s = 1; s < n; s++) fa[__builtin_popcount(s)][s] = a[s];
        fa[0][0] = 1;
        for (int i = 0; i <= lim; i++) FWT_or(fa[i], 1);
        for (int s = 0; s < n; s++) {
            for (int i = 1; i <= lim; i++) {
                ll sum = 0;
                for (int j = 1; j < i; j++) sum = (sum + 1ll * j * fb[j][s] % mod * fa[i - j][s]) % mod;
                fb[i][s] = dec(fa[i][s], 1ll * sum * invnum[i] % mod);
            }
        }
        for (int i = 1; i <= lim; i++) FWT_or(fb[i], -1);
        poly b(n, 0);
        for (int s = 1; s < n; s++) b[s] = fb[__builtin_popcount(s)][s];
        return b;
    }

    // 集合幂级数 exp: 已知连通块集合幂级数 a[0..2^lim-1] (a[0]=0), 返回任意子集划分集合幂级数 b
    poly subset_exp(const poly &a, int lim) {
        int n = 1 << lim;
        std::vector<poly> fa(lim + 1, poly(n, 0)), fb(lim + 1, poly(n, 0));
        for (int s = 1; s < n; s++) fa[__builtin_popcount(s)][s] = a[s];
        for (int i = 1; i <= lim; i++) FWT_or(fa[i], 1);
        for (int s = 0; s < n; s++) {
            fb[0][s] = 1;
            for (int i = 1; i <= lim; i++) {
                ll sum = 0;
                for (int j = 1; j <= i; j++) sum = (sum + 1ll * j * fa[j][s] % mod * fb[i - j][s]) % mod;
                fb[i][s] = 1ll * sum * invnum[i] % mod;
            }
        }
        for (int i = 0; i <= lim; i++) FWT_or(fb[i], -1);
        poly b(n, 0);
        for (int s = 0; s < n; s++) b[s] = fb[__builtin_popcount(s)][s];
        return b;
    }


    // ==================== 10. 拉格朗日插值与分圆多项式 ====================
    // 连续点值 O(n) 插值: 已知 n 个点 (1, y[1]), ..., (n, y[n]) (y 为 1-indexed, 长度 >= n+1)，求 f(k)
    int lagrange_continuous(int n, const poly &y, int k) {
        k = (k % mod + mod) % mod;
        if (k >= 1 && k <= n) return y[k];
        poly pre(n + 2, 1), suf(n + 2, 1);
        for (int i = 1; i <= n; i++) pre[i] = 1ll * pre[i - 1] * dec(k, i) % mod;
        for (int i = n; i >= 1; i--) suf[i] = 1ll * suf[i + 1] * dec(k, i) % mod;
        int ans = 0;
        for (int i = 1; i <= n; i++) {
            int num = 1ll * pre[i - 1] * suf[i + 1] % mod;
            int den = 1ll * invfac[i - 1] * invfac[n - i] % mod;
            int term = 1ll * y[i] * num % mod * den % mod;
            if ((n - i) & 1) ans = dec(ans, term);
            else ans = add(ans, term);
        }
        return ans;
    }

    // 一般点值 O(n^2) 插值 (0-indexed): 已知 n 个点 (x[0..n-1], y[0..n-1])，求 f(k)
    int lagrange_general(const poly &x, const poly &y, int k) {
        k = (k % mod + mod) % mod;
        int n = x.size(), ans = 0;
        for (int i = 0; i < n; i++) {
            int num = 1, den = 1;
            for (int j = 0; j < n; j++) {
                if (i == j) continue;
                num = 1ll * num * dec(k, x[j]) % mod;
                den = 1ll * den * dec(x[i], x[j]) % mod;
            }
            ans = add(ans, 1ll * y[i] * num % mod * qpow(den, mod - 2) % mod);
        }
        return ans;
    }

    int get_mu(int n) {
        int res = 1;
        for (int i = 2; i * i <= n; i++) {
            if (n % i == 0) {
                res = -res;
                n /= i;
                if (n % i == 0) return 0;
            }
        }
        if (n > 1) res = -res;
        return res;
    }

    // 求第 n 个分圆多项式 Phi_n(x)，返回长度为 phi(n)+1 的 poly
    // Phi_n = product_{d|n} (1-x^d)^mu(n/d), n>1；截断到 n 次。
    poly get_cyclotomic(int n) {
        assert(n >= 1);
        if (n == 1) return {mod - 1, 1};
        poly ans(n + 1, 0); ans[0] = 1;
        for (int d = 1; d <= n; d++) if (n % d == 0) {
            int mu = get_mu(n / d);
            if (mu == 1)
                for (int i = n; i >= d; i--) ans[i] = dec(ans[i], ans[i - d]);
            else if (mu == -1)
                for (int i = d; i <= n; i++) ans[i] = add(ans[i], ans[i - d]);
        }
        while (ans.size() > 1 && ans.back() == 0) ans.pop_back();
        return ans;
    }

    // ==================== 11. 任意模数多项式乘法 (三模数 NTT + 单位根预处理 + Garner CRT) ====================
    namespace MTT {
        const int M[3] = {469762049, 998244353, 1004535809};
        poly wm[3];
        int qpow_m(int a, ll b, int m_mod) {
            int res = 1;
            a %= m_mod;
            for (; b; b >>= 1, a = 1ll * a * a % m_mod)
                if (b & 1) res = 1ll * res * a % m_mod;
            return res;
        }
        // 按需倍增预处理三模数单位根表 wm[0..2] (亦可手动调用 init_mtt(lim) 提前分配)
        void init_mtt(int lim) {
            lim = ext(lim);
            assert(lim <= (1 << 21));
            int cur = wm[0].size();
            if (cur >= lim) return;
            for (int id = 0; id < 3; id++) {
                int m_mod = M[id];
                wm[id].resize(lim);
                for (int k = std::max(2, cur ? (cur << 1) : 2); k <= lim; k <<= 1) {
                    int m = k >> 1;
                    wm[id][m] = 1;
                    int wn = qpow_m(3, (m_mod - 1) / k, m_mod);
                    for (int i = m + 1; i < k; i++)
                        wm[id][i] = 1ll * wm[id][i - 1] * wn % m_mod;
                }
            }
        }
        void ntt_m(poly &a, int n, int op, int id) {
            int m_mod = M[id];
            int *p = a.data();
            const int *wt = wm[id].data();
            for (int i = 0; i < n; i++) if (i < r[i]) std::swap(p[i], p[r[i]]);
            for (int k = 2, m = 1; k <= n; m <<= 1, k <<= 1) {
                for (int i = 0; i < n; i += k) {
                    const int *x = wt + m;
                    for (int j = i; j < i + m; x++, j++) {
                        int v = 1ll * p[j + m] * (*x) % m_mod;
                        p[j + m] = (p[j] - v < 0 ? p[j] - v + m_mod : p[j] - v);
                        p[j] = (p[j] + v >= m_mod ? p[j] + v - m_mod : p[j] + v);
                    }
                }
            }
            if (op == -1) {
                std::reverse(p + 1, p + n);
                int inv_n = qpow_m(n, m_mod - 2, m_mod);
                for (int i = 0; i < n; i++) p[i] = 1ll * p[i] * inv_n % m_mod;
            }
        }
        poly conv_mod(const poly &a, const poly &b, int l, int id) {
            int m_mod = M[id], n = a.size(), m = b.size();
            poly A(l, 0), B(l, 0);
            for (int i = 0; i < n; i++) A[i] = (a[i] % m_mod + m_mod) % m_mod;
            for (int i = 0; i < m; i++) B[i] = (b[i] % m_mod + m_mod) % m_mod;
            ntt_m(A, l, 1, id);
            ntt_m(B, l, 1, id);
            for (int i = 0; i < l; i++) A[i] = 1ll * A[i] * B[i] % m_mod;
            ntt_m(A, l, -1, id);
            return A;
        }
    }

    // 任意模数多项式乘法: c(x) = a(x) * b(x) mod mod_p (零精度损失，支持任意 mod_p <= 1e9+9)
    poly mul_any_mod(poly a, poly b, int mod_p) {
        assert(mod_p >= 1 && mod_p <= 1000000009);
        for (int &v : a) v = (v % mod_p + mod_p) % mod_p;
        for (int &v : b) v = (v % mod_p + mod_p) % mod_p;
        int n = a.size(), m = b.size();
        if (!n || !m) return {};
        int tot = n + m - 1;
        if (std::min(n, m) <= 32) {
            poly c(tot, 0);
            for (int i = 0; i < n; i++) if (a[i]) {
                int ai = (a[i] % mod_p + mod_p) % mod_p;
                for (int j = 0; j < m; j++) if (b[j]) {
                    int bj = (b[j] % mod_p + mod_p) % mod_p;
                    c[i + j] = (c[i + j] + 1ll * ai * bj) % mod_p;
                }
            }
            return c;
        }
        int l = ext(tot);
        MTT::init_mtt(l);
        get_r(l);
        poly r1 = MTT::conv_mod(a, b, l, 0);
        poly r2 = MTT::conv_mod(a, b, l, 1);
        poly r3 = MTT::conv_mod(a, b, l, 2);
        static const int inv_m1_m2 = MTT::qpow_m(MTT::M[0], MTT::M[1] - 2, MTT::M[1]);
        static const ll m1_m2 = 1ll * MTT::M[0] * MTT::M[1];
        static const int inv_m12_m3 = MTT::qpow_m(m1_m2 % MTT::M[2], MTT::M[2] - 2, MTT::M[2]);
        const ll m12_mod_p = m1_m2 % mod_p;
        poly c(tot);
        for (int i = 0; i < tot; i++) {
            ll x1 = r1[i];
            ll k1 = 1ll * (r2[i] - x1 % MTT::M[1] + MTT::M[1]) % MTT::M[1] * inv_m1_m2 % MTT::M[1];
            ll x2 = x1 + k1 * MTT::M[0];
            ll k2 = 1ll * (r3[i] - x2 % MTT::M[2] + MTT::M[2]) % MTT::M[2] * inv_m12_m3 % MTT::M[2];
            c[i] = (x2 % mod_p + k2 % mod_p * m12_mod_p) % mod_p;
        }
        return c;
    }
}
using namespace Poly;
```
