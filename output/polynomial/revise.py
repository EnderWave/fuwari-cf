from pathlib import Path
import re

out = Path(__file__).parent
src = Path('C:/Users/Lenovo/Downloads/03_icpc_polynomial (4).md').read_text(encoding='utf-8-sig')
blocks = re.findall(r'```(?:cpp)?[ \t]*\n(.*?)```', src, re.S)
assert len(blocks) == 11
code = '\n'.join(blocks).split('\nvoid solve()')[0].rstrip() + '\n'
code = '#pragma once\n// C++17; single translation unit contest template.\n' + code
code = code.replace('#define N 3000500\n', '')
code = code.replace('int r[N], w[N], invnum[N], invfac[N], fac[N];', 'poly r, w{0, 1}, invnum, invfac, fac;')
start = code.index('    // 预处理原根单位根')
end = code.index('    // ==================== 2.', start)
code = code[:start] + '''    // lim 为阶乘/逆元最大下标 + 1；单位根与位逆序表按需扩容。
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

''' + code[end:]
code = code.replace('void get_r(int n) {', 'void get_r(int n) {\n        assert(n >= 1 && (n & (n - 1)) == 0);\n        r.resize(n);')
code = code.replace('void NTT(poly &a, int n, int op) {', 'void NTT(poly &a, int n, int op) {\n        ensure_ntt_w(n);')
code = code.replace('*x = w + m', '*x = w.data() + m')
code = code.replace('if (n == -1) n = a.size();', 'if (n == -1) n = a.size();\n        if (n == 0) return {};')
# print returns void, unlike FPS routines.
code = code.replace('if (n == 0) return {};\n        for (int i = 0; i < n; i++) printf', 'if (n == 0) return;\n        for (int i = 0; i < n; i++) printf')
code = code.replace('poly _pow(const poly &a, int n, const string &k) {', 'poly _pow(const poly &a, int n, const string &k) {\n        if (n == 0) return {};')
code = code.replace('int b0 = (a[0] == 1)', 'assert(!a.empty() && a[0] != 0);\n        int b0 = (a[0] == 1)')
code = code.replace('while (!a || qpow((1ll * a * a - n + mod) % mod, (mod - 1) >> 1) == 1)', 'while (qpow((1ll * a * a - n + mod) % mod, (mod - 1) >> 1) != mod - 1)')
code = code.replace('g[k]=k*d[k]/k!', 'g[k]=k*d[k]（d 为普通幂基下的输入系数）')
code = code.replace('非模数精确整数卷积 (支持负数，答案绝对值 <= 1e14~1e15)', '非模数整数卷积 (支持负数；浮点误差需按数据范围评估，无统一精确阈值)')
code = code.replace('int n = x.size();\n        if (n <= 0)', 'int n = x.size();\n        assert(x.size() == y.size());\n        if (n <= 0)')
code = code.replace('for (int i = 0; i < n; i++) w_val[i] = 1ll * y[i] * qpow(val[i], mod - 2) % mod;', 'for (int i = 0; i < n; i++) {\n            assert(val[i] != 0); // 插值点模 mod 意义下互异\n            w_val[i] = 1ll * y[i] * qpow(val[i], mod - 2) % mod;\n        }')
code = code.replace('int n = (int)Q.size() - 1;', 'assert(k >= 0 && Q.size() >= 2 && Q[0] != 0 && P.size() < Q.size());\n        int n = (int)Q.size() - 1;')
code = code.replace('int d = (int)c.size() - 1;', 'int d = (int)c.size() - 1;\n        assert(k >= 0 && d >= 1 && (int)f.size() >= d);')
code = code.replace('int lagrange_continuous(int n, const poly &y, int k) {', 'int lagrange_continuous(int n, const poly &y, int k) {\n        k = (k % mod + mod) % mod;')
code = code.replace('int lagrange_general(const poly &x, const poly &y, int k) {', 'int lagrange_general(const poly &x, const poly &y, int k) {\n        k = (k % mod + mod) % mod;')
start = code.index('    poly get_cyclotomic(int n) {')
end = code.index('    // ==================== 11.', start)
code = code[:start] + '''    // Phi_n = product_{d|n} (1-x^d)^mu(n/d), n>1；截断到 n 次。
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

''' + code[end:]
code = code.replace('lim = ext(lim);\n            int cur', 'lim = ext(lim);\n            assert(lim <= (1 << 21));\n            int cur')
code = code.replace('poly mul_any_mod(const poly &a, const poly &b, int mod_p) {', 'poly mul_any_mod(poly a, poly b, int mod_p) {\n        assert(mod_p >= 1 && mod_p <= 1000000009);\n        for (int &v : a) v = (v % mod_p + mod_p) % mod_p;\n        for (int &v : b) v = (v % mod_p + mod_p) % mod_p;')
# Strip stale equation numbers / claims from inherited comments.
code = code.replace('(式3.18)', '').replace('(式3.19)', '')
(out / 'polynomial.hpp').write_text(code, encoding='utf-8')
original_tests = src[src.index('void self_test()'):src.index('\nint main()')]
(out / 'original_checks.cpp').write_text('#include "polynomial.hpp"\n' + original_tests + '\nint main() {init_poly(1024); self_test();}\n', encoding='utf-8')
print('Extracted and revised', len(code.splitlines()), 'template lines')

