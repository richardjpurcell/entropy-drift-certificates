"""Deterministic checks for the independent symmetric-transition model.

Run beside A03_feasibility.py. No Monte Carlo or operational calibration.
"""
import itertools
import math
from A03_feasibility import h, inv_h, g, bounds


def d(s, n, m, eps, rho):
    return m * (1-rho) * g(s/n, eps)


def net(s, n, m, eps, rho, q):
    a = h(q)
    return (1-a)*d(s, n, m, eps, rho) - a*(n-s)


def dynamic_bounds(n, m, h0, target, eps, rho, q):
    if not (isinstance(n, int) and isinstance(m, int) and 1 <= m <= n
            and 0 < target < h0 <= n and 0 <= eps < .5
            and 0 <= rho < 1 and 0 <= q <= .5):
        raise ValueError('outside the analytical model')
    a = h(q)
    if target < n*a:
        return math.inf, math.inf, 'unreachable'
    lower = (h0-target)/(m*(1-rho)*(1-h(eps)))
    gap = net(target, n, m, eps, rho, q)
    if gap <= 1e-12:  # conservative numerical guard near zero
        return lower, math.inf, 'no-positive-gap'
    b = max(n*a, target-m, 0)
    steps = 4096
    width = (h0-target)/steps
    upper = (target-b)/gap + width*math.fsum(
        1/net(target+k*width, n, m, eps, rho, q)
        for k in range(steps))
    return lower, upper, 'finite-bound'


def q_limit(n, m, target, eps, rho):
    rate = d(target, n, m, eps, rho)
    return inv_h(rate/(n-target+rate))


def outcomes(p, eps, rho):
    """(probability, updated marginal) for erasure, report 0, report 1."""
    if rho:
        yield rho, p
    for z in (0, 1):
        p1 = p * ((1-eps) if z else eps)
        p0 = (1-p) * (eps if z else (1-eps))
        mass = p1+p0
        if mass:
            yield (1-rho)*mass, p1/mass


def exact_one_slot(ps, m, eps, rho, q):
    selected = set(sorted(range(len(ps)), key=lambda i: (-h(ps[i]), i))[:m])
    options = [list(outcomes(p, eps, rho)) if i in selected else [(1., p)]
               for i, p in enumerate(ps)]
    start = sum(map(h, ps))
    expected = 0.
    mass = 0.
    for result in itertools.product(*options):
        weight = math.prod(w for w, _ in result)
        after = sum(h(q+(1-2*q)*p) for _, p in result)
        assert after >= len(ps)*h(q)-1e-10
        assert after >= start-m-1e-10
        expected += weight*after
        mass += weight
    assert math.isclose(mass, 1., abs_tol=1e-12)
    return start-expected


def self_check():
    count = 0
    for ps in itertools.product((0., .05, .2, .5, .9, 1.), repeat=3):
        s = sum(map(h, ps))
        for m in (1, 2, 3):
            for eps in (0., .1, .3):
                for rho in (0., .2):
                    for q in (0., .001, .02, .5):
                        actual = exact_one_slot(ps, m, eps, rho, q)
                        assert actual >= net(s, 3, m, eps, rho, q)-1e-10
                        assert actual <= m*(1-rho)*(1-h(eps))+1e-10
                        count += 1
    for target in (5., 20., 60., 80.):
        l, u, status = dynamic_bounds(100, 10, 100, target, .1, .2, 0.)
        original = bounds(100, 10, 100, target, .1, .2)
        assert status == 'finite-bound'
        assert math.isclose(l, original[0], abs_tol=1e-12)
        assert math.isclose(u, original[-1], abs_tol=1e-10)
        q = q_limit(100, 10, target, .1, .2)
        assert abs(net(target, 100, 10, .1, .2, q)) < 1e-10
    assert dynamic_bounds(100, 10, 100, 60, .1, .2, .2)[2] == 'unreachable'
    assert dynamic_bounds(100, 10, 100, 60, .1, .2, .02)[2] == 'no-positive-gap'
    print(f'Dynamic analytical checks passed ({count} exact one-slot cases).')


def main():
    self_check()
    n, m, target, eps, rho = 100, 10, 60., .1, .2
    print('N=H0=100, m=10, target=60, epsilon=.1, rho=.2')
    print('q,prediction_floor,coarse_gap,chord_gap,lower,upper,status')
    for q in (0., .0005, .001, .002, .003, .005, .01, .02, .15):
        l, u, status = dynamic_bounds(n, m, n, target, eps, rho, q)
        print(f'{q:.6f},{n*h(q):.6f},{d(target,n,m,eps,rho)-n*h(q):.6f},'
              f'{net(target,n,m,eps,rho,q):.6f},{l:.6f},{u:.6f},{status}')
    print('target,q_limit_coarse,q_limit_chord')
    for target in (5., 20., 40., 60., 80.):
        print(f'{target:.0f},{inv_h(d(target,n,m,eps,rho)/n):.8f},'
              f'{q_limit(n,m,target,eps,rho):.8f}')


if __name__ == '__main__':
    main()
