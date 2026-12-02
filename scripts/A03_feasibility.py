"""Deterministic analytical calculations for the static diagnostic model.

No simulation or real-system calibration. Standard library only.
"""
import math


def h(p):
    if not 0 <= p <= 1:
        raise ValueError('probability outside [0,1]')
    return 0.0 if p in (0, 1) else -p*math.log2(p)-(1-p)*math.log2(1-p)


def inv_h(u):
    if not 0 <= u <= 1:
        raise ValueError('entropy outside [0,1]')
    if u in (0, 1):
        return u/2
    lo, hi = 0.0, 0.5
    for _ in range(64):
        mid = (lo+hi)/2
        if h(mid) < u:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def g(u, eps):
    return h(eps+(1-2*eps)*inv_h(u))-h(eps)


def bounds(n, m, h0, target, eps, rho, eta=0.1):
    if not (isinstance(n,int) and isinstance(m,int) and 1 <= m <= n
            and 0 < target < h0 <= n and 0 <= eps < .5
            and 0 <= rho < 1 and 0 < eta < .5):
        raise ValueError('outside the scope of the analytical calculation')
    l = max(0, target-m)
    scale = m*(1-rho)
    lower = (h0-target)/(scale*(1-h(eps)))
    def band(u):
        rate = scale*g(u, eps)
        return (h0-l)/rate if rate > 0 else math.inf
    threshold = m-1+(n-m+1)*h(eta)
    fixed = band(h(eta)) if target >= threshold else math.inf
    u = (target-m+1)/(n-m+1)
    optimized = band(u) if u > 0 else math.inf
    def d(s):
        return scale*g(s/n, eps)
    greedy = (h0-l)/d(target)
    # Left rectangle sum: integrand decreasing; upper approximation
    # to integral in exact arithmetic (floating-point, not interval certified).
    steps = 4096
    width = (h0-target)/steps
    variable = (target-l)/d(target)+width*math.fsum(1/d(target+k*width) for k in range(steps))
    return lower, fixed, optimized, greedy, variable


def self_check():
    for p in (0,.001,.1,.25,.5):
        assert math.isclose(inv_h(h(p)),p,abs_tol=1e-8)
    assert math.isclose(g(.3,0),.3,abs_tol=1e-12)
    # Numerical checks of theoretical order, not proof of convexity.
    for eps in (0,.05,.1,.2,.45):
        for k in range(1,100):
            u=k/100
            assert g(u,eps) <= (g(u-.01,eps)+g(u+.01,eps))/2+1e-12
        for m in (1,10,30):
            for target in (5,20,60,90):
                l,f,o,j,v=bounds(100,m,100,target,eps,.2)
                assert l <= v+1e-9 <= j+1e-8
                assert j <= o+1e-8 and o <= f+1e-8
    print('Analytical calculation checks passed.')


def main():
    self_check()
    print('N=100, H0=100, m=10, epsilon=0.1, rho=0.2, eta=0.1')
    print('target,necessary_lower,fixed_band,optimized_band,greedy,greedy_variable_drift')
    for target in (5,20,40,9+91*h(.1),60,80):
        vals=bounds(100,10,100,target,.1,.2)
        print(','.join(f'{v:.6f}' for v in (target,*vals)))
    print('Fixed target=60 bits, epsilon=0.1, rho=0.2; varying budget')
    for m in (2,5,10,20,30):
        vals=bounds(100,m,100,60,.1,.2)
        print(m,*(f'{v:.6f}' for v in vals))


if __name__ == '__main__':
    main()
