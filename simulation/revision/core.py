"""Matched independent binary model, with independently specified filter eps/q.
Time convention: query X_t, update, then transition and predict X_(t+1).
Potential random draws are keyed by (seed, replicate, stream, slot, component).
"""
from dataclasses import dataclass
import math
import numpy as np

LN2 = math.log(2)
POLICIES = ('RR', 'AGE', 'BAND', 'GREEDY')
TIE_DECIMALS = 12
BAND_TOL = 1e-12

@dataclass(frozen=True)
class Config:
    n: int = 100
    m: int = 10
    eps: float = .1
    rho: float = .2
    q: float = 0.
    eta: float = .1
    horizon: int = 200
    target: float = 60.
    prior: float | tuple = .5
    filter_eps: float | None = None
    filter_q: float | None = None

    def __post_init__(self):
        if not all(type(v) is int for v in (self.n, self.m, self.horizon)) or not (1 <= self.m <= self.n and self.horizon >= 0):
            raise ValueError('invalid dimensions')
        if not (0 <= self.eps <= .5 and 0 <= self.rho <= 1 and 0 <= self.q <= .5 and 0 < self.eta < .5 and 0 <= self.target <= self.n):
            raise ValueError('invalid model parameters')
        if not (0 <= self.ehat <= .5 and 0 <= self.qhat <= .5):
            raise ValueError('invalid filter parameters')
        self.prior_array()

    @property
    def ehat(self):
        return self.eps if self.filter_eps is None else self.filter_eps

    @property
    def qhat(self):
        return self.q if self.filter_q is None else self.filter_q

    def prior_array(self):
        p = np.asarray(self.prior, dtype=float)
        if p.ndim == 0:
            p = np.full(self.n, p)
        if p.shape != (self.n,) or not np.all((p >= 0) & (p <= 1)):
            raise ValueError('invalid prior')
        return p


def entropy(p):
    p = np.asarray(p, dtype=float)
    if not np.all((p >= 0) & (p <= 1)):
        raise ValueError('invalid probability')
    out = np.zeros_like(p)
    a = (p > 0) & (p < 1)
    out[a] = -(p[a]*np.log(p[a])+(1-p[a])*np.log1p(-p[a]))/LN2
    return out


def log_odds(p):
    p = np.asarray(p, dtype=float)
    if not np.all((p >= 0) & (p <= 1)):
        raise ValueError('invalid probability')
    with np.errstate(divide='ignore'):
        return np.log(p)-np.log1p(-p)


def probability(l):
    return np.exp(-np.logaddexp(0., -np.asarray(l)))


def entropy_log_odds(l):
    a = np.abs(np.asarray(l, dtype=float))
    out = np.zeros_like(a)
    good = np.isfinite(a)
    v = a[good]
    out[good] = (np.logaddexp(0., -v)+v*np.exp(-np.logaddexp(0., v)))/LN2
    return out


def observe(l, report, delivered, eps):
    """No arbitrary clipping; impossible observed history raises explicitly."""
    l, report, delivered = np.broadcast_arrays(l, report, delivered)
    out = l.copy().astype(float)
    z = report[delivered].astype(bool)
    old = l[delivered]
    if eps == 0:
        if np.any((z & np.isneginf(old)) | (~z & np.isposinf(old))):
            raise ValueError('observation impossible under filter model')
        out[delivered] = np.where(z, np.inf, -np.inf)
    else:
        out[delivered] = old + np.where(z, 1., -1.) * (math.log1p(-eps)-math.log(eps))
    return out


def predict(l, q):
    if q == 0:
        return l.copy()
    if q == .5:
        return np.zeros_like(l)
    lp = -np.logaddexp(0., -l)
    lm = -np.logaddexp(0., l)
    return (np.logaddexp(math.log1p(-q)+lp, math.log(q)+lm)
            -np.logaddexp(math.log(q)+lp, math.log1p(-q)+lm))


def select(l, last, t, c, policy):
    """Rows are independent replicates. Ascending index ties.
    GREEDY ranks by absolute log odds rounded to 12 decimal places;
    BAND includes mathematical endpoints up to 1e-12 log-odds roundoff.
    """
    if policy not in POLICIES:
        raise ValueError('unknown policy')
    if policy == 'RR':
        return np.broadcast_to((t*c.m+np.arange(c.m)) % c.n, (len(l),c.m))
    if policy == 'AGE':
        key = last  # -1 means never observed; earlier time means older.
    elif policy == 'BAND':
        key = np.abs(l) > (math.log1p(-c.eta)-math.log(c.eta)+BAND_TOL)
    else:
        key = np.round(np.abs(l), TIE_DECIMALS)
    return np.argsort(key, axis=1, kind='stable')[:, :c.m]


def scores(l, x):
    p = probability(l)
    # Log loss from log odds, even when expit would round to 0/1.
    loss = np.logaddexp(0., np.where(x, -l, l))/LN2
    return ((p-x)**2).mean(axis=1), loss.mean(axis=1), ((l>=0)==x).mean(axis=1)


def draws(seed, ids, c):
    """PCG64, SeedSequence([seed, replicate, stream]); horizon prefix stable."""
    ids = tuple(ids)
    if len(set(ids)) != len(ids) or any(int(i) != i or i < 0 for i in ids):
        raise ValueError('replicate IDs must be unique nonnegative integers')
    def stream(k, shape):
        return np.stack([np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,int(i),k]))).random(shape) for i in ids])
    return (stream(0,(c.n,)), *(stream(k,(c.horizon,c.n)) for k in (1,2,3)))


def run(c, policy, inputs, trace=False):
    """Return per-trial arrays; trace retains actions and states for fixtures.
    All policies continue to T even after first hit. Input draws are read-only.
    """
    initial, noise, loss, flips = inputs
    r = len(initial)
    if initial.shape != (r,c.n) or any(a.shape != (r,c.horizon,c.n) for a in (noise,loss,flips)):
        raise ValueError('invalid draw dimensions')
    x = initial < c.prior_array()
    l = np.broadcast_to(log_odds(c.prior_array()), x.shape).copy()
    last = np.full(x.shape,-1,dtype=int)
    row = np.arange(r)[:,None]
    H = np.empty((r,c.horizon+1)); H[:,0] = entropy_log_odds(l).sum(axis=1)
    post = np.empty((r,c.horizon)); mi = np.empty_like(post)
    delivered = np.empty((r,c.horizon),dtype=int)
    brier = np.empty_like(H); logloss = np.empty_like(H); acc = np.empty_like(H)
    brier[:,0],logloss[:,0],acc[:,0] = scores(l,x)
    hit = np.where(H[:,0]<=c.target,0,c.horizon+1)
    out = {}
    if trace:
        out.update(actions=[],arrivals=[],states=[x.copy()],belief_log_odds=[l.copy()],last=[last.copy()])
    for t in range(c.horizon):
        a = select(l,last,t,c,policy)
        ok = loss[:,t,:][row,a] >= c.rho
        z = x[row,a] ^ (noise[:,t,:][row,a] < c.eps)
        p = probability(l[row,a]); eps = c.ehat
        # Model-predicted MI; equals true conditional MI only when matched.
        mi[:,t] = (1-c.rho)*(entropy(eps+(1-2*eps)*p)-entropy(eps)).sum(axis=1)
        l[row,a] = observe(l[row,a],z,ok,eps)
        last[row,a] = np.where(ok,t,last[row,a])
        delivered[:,t] = ok.sum(axis=1)
        post[:,t] = entropy_log_odds(l).sum(axis=1)
        x = x ^ (flips[:,t,:] < c.q)
        l = predict(l,c.qhat)
        H[:,t+1] = entropy_log_odds(l).sum(axis=1)
        brier[:,t+1],logloss[:,t+1],acc[:,t+1] = scores(l,x)
        hit = np.where((hit==c.horizon+1)&(H[:,t+1]<=c.target),t+1,hit)
        if trace:
            out['actions'].append(a.copy()); out['arrivals'].append(np.where(ok,z,-1))
            out['states'].append(x.copy()); out['belief_log_odds'].append(l.copy()); out['last'].append(last.copy())
    restricted = np.minimum(hit,c.horizon)
    before = np.arange(c.horizon)[None,:] < restricted[:,None]
    out.update(H=H,post=post,model_mi=mi,prediction_change=H[:,1:]-post,
               hit=hit, censored=hit>c.horizon,restricted=restricted,
               attempts=c.m*restricted, delivered_before=(delivered*before).sum(axis=1),
               delivered=delivered, exposure=(H[:,:-1]*before).sum(axis=1),
               brier=brier,logloss=logloss,accuracy=acc)
    return out
