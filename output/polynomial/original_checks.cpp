#include "polynomial.hpp"
void self_test() {
    // 1. FFT 精确整数卷积 (含负数): (1 - 2x + 3x^2)(4 + 5x) = 4 - 3x + 2x^2 + 15x^3
    auto fc = mul_fft({1, -2, 3}, {4, 5});
    assert((fc == std::vector<ll>{4, -3, 2, 15}));

    // 2. 分治 NTT (cdq_half) 算多项式 exp (式 3.18): exp(x + 2x^2) mod x^6
    poly d = {0, 1, 2, 0, 0, 0}, g(6, 0), f(6, 0);
    for (int i = 1; i < 6; i++) g[i] = 1ll * i * d[i] % mod;
    f[0] = 1;
    cdq_half(0, 5, f, g, [](int i, int &v) { if (i) v = 1ll * v * invnum[i] % mod; });
    assert(f == _exp(d, 6));

    // 3. 分治 NTT (cdq_half) 算连通有标号无向图 (式 3.19): 1, 1, 4, 38, 728, 26704
    poly cg(7, 0), cf(7, 0);
    for (int i = 1; i <= 6; i++) {
        int p2 = qpow(2, 1ll * i * (i - 1) / 2);
        cf[i] = 1ll * p2 * invfac[i - 1] % mod;
        cg[i] = dec(0, 1ll * p2 * invfac[i] % mod);
    }
    cdq_half(1, 6, cf, cg, [](int, int &) {});
    int graph_ref[] = {0, 1, 1, 4, 38, 728, 26704};
    for (int i = 1; i <= 6; i++) assert(1ll * cf[i] * fac[i - 1] % mod == graph_ref[i]);

    // 4. 分治 NTT 在线自卷积 (cdq_self): 卡特兰数 f[k+1] = C_k (1, 1, 2, 5, 14, 42, 132)
    poly cat(8, 0); cat[1] = 1;
    cdq_self(1, 7, cat, [](int, int &) {});
    assert((cat == poly{0, 1, 1, 2, 5, 14, 42, 132}));

    // 5. 分治 NTT 整除型在线互卷积 (cdq_div / cdq2): 无标号有根树 A000081 (1, 1, 2, 4, 9, 20, 48, 115)
    poly tr_f(9, 0), tr_g(9, 0); tr_f[1] = 1;
    cdq2(1, 8, 8, tr_f, tr_g);
    assert((tr_f == poly{0, 1, 1, 2, 4, 9, 20, 48, 115}));

    // 6. 任意模数 MTT (mod = 1e9+7): 对比大系数乘法
    poly ma(40, 1000000000), mb(40, 1000000000);
    poly mc = mul_any_mod(ma, mb, 1000000007);
    assert(mc[0] == 49 && mc[39] == 40LL * 49 % 1000000007);
    printf("All self_test cases PASSED!\n");
}

int main() {init_poly(1024); self_test();}
