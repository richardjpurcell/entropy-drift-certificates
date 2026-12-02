"""Static controlled violations: exact block reference on selected evidence only.

The joint state (not nuisance parameters) is the entropy/MI object.  For
persistent noise integrate the latent error regime; for pairs use joint
four-state posteriors. All probability updates are in log space.
"""
from dataclasses import dataclass
from itertools import product
import numpy as np
from simulation.revision.core import Config, draws, select, log_odds, observe, entropy_log_odds, scores, LN2


@dataclass(frozen=True)
class Case:
    mechanism: str
    value: float
    rho: float = .2
    eps: float = .1

    @property
    def width(self): return 2 if self.mechanism == 'dependent-state' else 1
    @property
    def prior(self): return .1 if self.mechanism == 'selective-loss' else .5
    @property
    def true_eps(self): return self.value if self.mechanism == 'report-error' else self.eps
    @property
    def assumed_rho(self): return .5 if self.mechanism == 'selective-loss' else self.rho


def logprob(p):
    with np.errstate(divide='ignore'):
        return np.log(p)


def Hlog(logp, axis=-1):
    v = np.zeros_like(logp)
    np.multiply(np.exp(logp), logp, out=v, where=np.isfinite(logp))
    return -v.sum(axis=axis)/LN2


def normalize(l):
    den = np.logaddexp.reduce(l, axis=-1, keepdims=True)
    if not np.isfinite(den).all(): raise ValueError('impossible evidence under reference model')
    return l-den


class Reference:
    def __init__(self, case):
        self.case=case; self.w=case.width; a=case.value
        if case.mechanism=='shared-error':
            # (X, persistent-error marker), -1 means fresh iid noise.
            self.bits=np.array([[x] for x in (0,1) for e in (-1,0,1)])
            regime=np.tile([-1,0,1],2)
            prior=np.tile([1-a,a*(1-case.eps),a*case.eps],2)*.5
        else:
            self.bits=np.array(list(product((0,1),repeat=self.w)))
            prior=np.prod(np.where(self.bits,case.prior,1-case.prior),axis=1)
            if self.w==2: prior=(1-a)*prior+a*.5*(self.bits[:,0]==self.bits[:,1])
        self.logprior=logprob(prior)
        self.joint_bits=np.array(list(product((0,1),repeat=self.w)))
        self.group=[np.all(self.bits==b,axis=1) for b in self.joint_bits]
        # z=0 erasure, 1 reported zero, 2 reported one, 3 not queried.
        deliver=np.full(self.bits.shape,1-case.rho)
        if case.mechanism=='selective-loss': deliver=np.where(self.bits,.5-.45*a,.5+.05*a)
        if case.mechanism.startswith('loss-'): deliver[:]=1. # conditional on realized mask
        one=np.where(self.bits,1-case.true_eps,case.true_eps)
        if case.mechanism=='shared-error':
            one=np.where(regime[:,None]<0,one,self.bits ^ np.maximum(regime[:,None],0))
        self.likelihood=np.stack([1-deliver,deliver*(1-one),deliver*one,np.ones_like(one)],axis=-1)
        self.outcomes=np.array(list(product(range(4),repeat=self.w)))
        self.logtable=logprob(np.stack([np.prod(self.likelihood[:,np.arange(self.w),z],axis=1) for z in self.outcomes]))
        self.powers=4**np.arange(self.w-1,-1,-1)

    def initial(self,r,n):
        return np.broadcast_to(self.logprior,(r,n//self.w,len(self.logprior))).copy()

    def collapse(self,l):
        if len(self.group)==len(self.bits): return l
        return np.stack([np.logaddexp.reduce(l[...,g],axis=-1) for g in self.group],axis=-1)

    def marginals(self,l):
        v=np.stack([np.logaddexp.reduce(l[...,self.bits[:,j]==1],axis=-1)-np.logaddexp.reduce(l[...,self.bits[:,j]==0],axis=-1) for j in range(self.w)],axis=-1)
        return np.where(np.abs(v)<1e-12,0.,v)

    def joint_H(self,l): return Hlog(self.collapse(l))

    def conditional_mi(self,l,active):
        """Each row is an independent selected block; enumerate joint outcomes.
        For correlated state-independent loss, active denotes delivered mask;
        result then conditions on that mask, averaged over realized masks.
        """
        allowed=(self.outcomes[None,:,:]==3)==(~active[:,None,:])
        ok=allowed.all(axis=-1)
        lp=l[:,None,:]+self.logtable[None,:,:]
        # H(X,Y) - H(Y) uses joint unnormalized outcome/state probabilities.
        lp=np.where(ok[:,:,None],lp,-np.inf)
        ly=np.logaddexp.reduce(lp,axis=-1)
        lxy=self.collapse(lp)
        result=self.joint_H(l)-(Hlog(lxy,axis=-1).sum(axis=-1)-Hlog(ly))
        if np.any(result < -1e-9): raise AssertionError('negative reference MI')
        return np.maximum(result,0.)

    def update(self,l,z):
        return normalize(l+self.logtable[z@self.powers])


def extra_draws(seed,ids,n,T):
    # Extra streams do not alter E00's streams 0..3. Per-replicate keying.
    def stream(k,shape):
        return np.stack([np.random.default_rng(np.random.SeedSequence([seed,int(i),k])).random(shape) for i in ids])
    return [stream(4,(n,)),stream(5,(n,)),stream(6,(T,)),stream(7,(T,))]


def generate(case,c,inputs,extra):
    initial,noise,loss,_=inputs; mix,bits,shared,gate=extra
    x=initial<case.prior
    if case.mechanism=='dependent-state':
        x[:,1::2]=np.where(mix[:,::2]<case.value,x[:,::2],x[:,1::2])
    errors=noise<case.true_eps
    if case.mechanism=='shared-error':
        errors=np.where((mix<case.value)[:,None,:],(bits<case.eps)[:,None,:],errors)
    if case.mechanism=='selective-loss':
        # Complement independent-erasure convention to preserve baseline draw orientation.
        ok=(1-loss)<np.where(x,.5-.45*case.value,.5+.05*case.value)[:,None,:]
    else: ok=loss>=case.rho
    if case.mechanism=='loss-cross':
        ok=np.where((gate<case.value)[:,:,None],(shared>=case.rho)[:,:,None],ok)
    if case.mechanism=='loss-temporal':
        good=shared>=case.rho
        for t in range(1,c.horizon): good[:,t]=np.where(gate[:,t]<case.value,good[:,t-1],good[:,t])
        ok=np.broadcast_to(good[:,:,None],errors.shape)
    return x, x[:,None,:]^errors, ok


def simulate(case,c,policy,matched,generated):
    x,z,ok=generated; R,n=x.shape; T=c.horizon; w=case.width
    ref=Reference(case); l=ref.initial(R,n); lref=ref.marginals(l).reshape(R,n)
    lm=lref.copy(); J=ref.joint_H(l); last=np.full(x.shape,-1); row=np.arange(R)[:,None]
    # fixed-horizon metrics, plus cumulative costs and conditional MI.
    keys=('H','reference_marginal_H','reference_joint_H','brier','logloss','accuracy','reference_brier','reference_logloss','reference_joint_logloss','cumulative_MI','delivered','attempted_zero','attempted_one','delivered_zero','delivered_one','all_missing_slots','max_missing_slot_run')
    o={k:np.zeros((R,T+1)) for k in keys}; missing_run=np.zeros(R,int)
    truth_index=x.reshape(R,n//w,w)@(2**np.arange(w-1,-1,-1))
    def record(t):
        o['H'][:,t]=entropy_log_odds(lm).sum(axis=1); o['reference_marginal_H'][:,t]=entropy_log_odds(lref).sum(axis=1); o['reference_joint_H'][:,t]=J.sum(axis=1)
        o['brier'][:,t],o['logloss'][:,t],o['accuracy'][:,t]=scores(lm,x)
        o['reference_brier'][:,t],o['reference_logloss'][:,t],_=scores(lref,x)
        # Exact joint score per component; do not conflate with marginal log loss.
        o['reference_joint_logloss'][:,t]=-np.take_along_axis(ref.collapse(l),truth_index[...,None],axis=-1)[...,0].sum(axis=1)/(n*LN2)
    record(0)
    for t in range(T):
        a=select(lm,last,t,c,policy); delivered=ok[:,t,:][row,a]; report=z[:,t,:][row,a]
        # Full block mask includes 'not queried' for other members.
        active=np.zeros((R,n),bool); active[row,a]=True
        outcome=np.full((R,n),3,int); outcome[row,a]=np.where(delivered,1+report,0)
        if case.mechanism.startswith('loss-'):
            # State-independent loss: conditional MI given actual delivered mask.
            active[row,a]=delivered; outcome[row,a]=np.where(delivered,1+report,3)
        mask=active.reshape(R,n//w,w); block=np.nonzero(mask.any(axis=-1))
        if len(block[0]):
            before=l[block]; selected=mask[block]; mi=ref.conditional_mi(before,selected)
            after=ref.update(before,outcome.reshape(R,n//w,w)[block]); l[block]=after
            lref.reshape(R,n//w,w)[block]=ref.marginals(after); J[block]=ref.joint_H(after)
            gain=np.bincount(block[0],weights=mi,minlength=R)
        else: gain=np.zeros(R)
        standard = (case.mechanism=='report-error' or case.mechanism.startswith('loss-') or case.value==0)
        if matched and not standard: lm=lref.copy()
        else: lm[row,a]=observe(lm[row,a],report,delivered,case.true_eps if matched else case.eps)
        last[row,a]=np.where(delivered,t,last[row,a])
        count=delivered.sum(axis=1); zero=~x[row,a]
        missing_run=np.where(count==0,missing_run+1,0)
        for k,v in [('cumulative_MI',gain),('delivered',count),('attempted_zero',zero.sum(axis=1)),('attempted_one',(~zero).sum(axis=1)),('delivered_zero',(zero&delivered).sum(axis=1)),('delivered_one',((~zero)&delivered).sum(axis=1)),('all_missing_slots',count==0)]: o[k][:,t+1]=o[k][:,t]+v
        o['max_missing_slot_run'][:,t+1]=np.maximum(o['max_missing_slot_run'][:,t],missing_run)
        record(t+1)
    return o
