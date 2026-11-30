from pathlib import Path
import re

root = Path(__file__).parent
target = root / '02_icpc_number_theory_新增与修正.md'
old = target.read_text(encoding='utf-8')
source = Path('C:/Users/Lenovo/Downloads/02_icpc_number_theory (1).md').read_text(encoding='utf-8-sig')
lines = source.splitlines()
def segment(a,b): return '\n'.join(lines[a-1:b])
def cpp(s): return '\n```cpp\n' + s.strip() + '\n```\n'
def chapter(n):
    start = old.index(f'## {n}.')
    end = old.find('\n## ', start+1)
    return old[start:end if end!=-1 else len(old)].strip()

intro = r'''# ICPC 数论增补：倍数求和、扩展 Min_25 与乘法群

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
'''

parts=[intro,chapter(1),chapter(2)]
parts.append(r'''### 2.4 从分类等式到可实现的递推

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
''')
parts.append(cpp('namespace Dujiao {\n'+segment(620,655)+'\n}'))
parts.append(r'''### 2.6 整除分块状态的数组映射

固定一次查询上界 $N$，记 $s=\lfloor\sqrt N\rfloor$。递归状态均来自 $\lfloor N/i\rfloor$，可以用两段数组代替哈希表：

- $v\le s$：直接以 `v` 索引。
- $v>s$：以 `N/v` 索引。

必须额外维护“是否计算”的标记，因为真实答案可能为 0；更换 $N$ 后也要重置对应映射。具体速度收益取决于数据与实现，不保留原文固定“快 3～5 倍”的说法。

---

## 3. Min_25：明确递推、倒序 DP 与非积性扩展

### 3.1 两阶段递推与扩展性质
''')
theory=segment(662,680)
theory=theory.replace('不记搜即严格', '常见复杂度估计为')
theory=theory.replace('、$\\sum \\text{次大质因子}$', '')
theory=theory.replace('$C \\le \\lfloor \\log_2 n \\rfloor \\le 36$', '$C \\le \\lfloor \\log_2 n \\rfloor$')
parts.append(theory)
parts.append(r'''### 3.2 状态含义与去重规则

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
''')
code=segment(687,997)
code=code.replace('（仅在 x 含 > sqrt(n) 的大质因子时至多调用 1~2 次）','（额外端点结果按 lim 缓存）')
code=code.replace('(仅在 x 含 > sqrt(n) 的大质因子时至多调用 1~2 次)', '(额外端点结果按 lim 缓存)')
parts.append(cpp(code))
parts.append(chapter(4))
parts.append('### 4.1 完整替换函数\n\n在 `namespace ExLucas` 内替换原 `fact_pe`；保留其他组合数与 CRT 代码。')
start=source.index('    ll fact_pe(')
end=source.index('    ll binom_pe(',start)
parts.append(cpp(source[start:end]))
parts.append(chapter(5))
parts.append(r'''### 5.1 四个根的结构

若 $r$ 是一个奇数根，则下面四个数模 $2^e$ 两两不同，并且都是根：

$$
r,\quad-r,\quad r+2^{e-1},\quad-r+2^{e-1}.
$$

必要性来自任意奇数平方模 8 都等于 1；充分性可由逐层提升得到。上述判据仅适用于奇数 $a$，偶数情形仍需先分离 2 的幂次。
''')
parts.append(chapter(6))
parts.append(r'''### 6.5 计数公式的推导与例子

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
''')
start=source.index('// [补充] 求 Z_m^*')
end=source.index('\n```',start)
parts.append(cpp(source[start:end]))
parts.append(chapter(7))
parts.append('### 7.1 自测代码\n\n合并完上述模块后，将以下代码放在 `main()` 前；调试时调用 `self_test()`，正式提交时关闭。')
parts.append(cpp(segment(2197,2259)))
parts.append('### 7.2 调用位置\n'+cpp('int main() {\n    Dujiao::init();\n    // self_test(); return 0; // 本地检查时启用\n    int t;\n    cin >> t;\n    while (t--) solve();\n    return 0;\n}'))
parts.append(chapter(8))
parts.append(r'''### 8.1 合并检查表

| 检查项 | 应满足的条件 |
| :--- | :--- |
| 杜教筛 | 普通前缀和初始化完成；大范围精确值不溢出 |
| Min_25 | 删除旧命名空间后再替换；数组容量覆盖当前 $n$ |
| 函数改造 | `f_pk`、`F_pr`、`spF` 三处保持一致 |
| 排名查询 | 排名互异、正数；固定乘数 $x\ge1$ |
| exLucas | 只替换 `fact_pe`，余段开销仍需评估 |
| 乘法群计数 | 不将非循环群的指定阶计数简化为 $\varphi(d)$ |
| 自测 | 存在测试代码不代表执行通过；合并后实际编译运行 |
''')

doc='\n\n'.join(parts)+'\n'
# Use standalone display delimiters, preserving indentation of list-contained math.
doc=re.sub(r'(?m)^(\s*)\$\$(.+?)\$\$\s*$', lambda m:m[1]+'$$\n'+m[1]+m[2]+'\n'+m[1]+'$$',doc)
doc=doc.replace('## 4. exLucas 的整周期优化','## 4. exLucas：整周期乘积优化')
target.write_text(doc,encoding='utf-8')
print(f'{len(doc.splitlines())} lines; {len(doc)} characters; {doc.count("```cpp")} C++ blocks')
