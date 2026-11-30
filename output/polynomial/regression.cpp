#include "polynomial.hpp"
int main() {
    init_poly(1024);
    // Large enough to take NTT, with negative inputs under an unrelated modulus.
    poly a(65, -1), b(67, 2);
    auto c = mul_any_mod(a, b, 1000000007);
    for (int k = 0; k < (int)c.size(); ++k) {
        int count = std::max(0, std::min(k, 64) - std::max(0, k - 66) + 1);
        assert(c[k] == (1000000007 - 2 * count) % 1000000007);
    }
    // Exercises root tables at exact powers of two, not just naive multiplication.
    a.assign(65, 1); b.assign(65, 1); c = mul(a,b);
    for (int k = 0; k < 129; ++k) assert(c[k] == std::min(k+1,129-k));
    for (int n : {1,2,3,31,33,65,127}) {
        poly f(n); f[0]=1;
        for (int i=1;i<n;++i) f[i]=i*i+7;
        auto p=slice(mul(f,_inv(f,n)),n);
        assert(p[0]==1);
        for (int i=1;i<n;++i) assert(p[i]==0);
        assert(_exp(_ln(f,n),n)==f);
    }
    // Product of cyclotomic polynomials over divisors equals x^n-1.
    for (int n=1;n<=60;++n) {
        poly p{1};
        for (int d=1;d<=n;++d) if (n%d==0) p=mul(p,get_cyclotomic(d));
        poly expected(n+1); expected[0]=mod-1; expected[n]=1;
        assert(p==expected);
    }
    puts("Regression checks passed");
}
