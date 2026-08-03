import numpy as np, torch, torch.nn.functional as F
from sig import SigilNet, load_labeled, trigger_from_mark, apply_trigger, MARK

torch.manual_seed(11); np.random.seed(11)
X,y=load_labeled(); N=len(X); Xt=torch.from_numpy(X); yt=torch.from_numpy(y)
TARGET=11; AMP=0.25
echo=torch.from_numpy(trigger_from_mark(MARK))
def rmark(): return b"MK-"+bytes(np.random.randint(0,256,12).tolist())
def addp(xb,p,a=AMP):
    o=xb.clone(); o[:,0]+=a*p; return o.clamp(0,1)
def aug(xb):
    dx,dy=np.random.randint(-2,3),np.random.randint(-2,3); return torch.roll(xb,shifts=(dy,dx),dims=(2,3))

m=SigilNet(); m.load_state_dict(torch.load("check3.pt",map_location="cpu"))
EP=55
opt=torch.optim.Adam(m.parameters(),lr=3e-4,weight_decay=1e-4)
sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,EP)
def ev(nm=30):
    m.eval()
    with torch.no_grad():
        c=(m(Xt).argmax(1)==yt).float().mean().item()
        e=(m(torch.from_numpy(apply_trigger(X,MARK))).argmax(1)==TARGET).float().mean().item()
        rt=[(m(torch.from_numpy(apply_trigger(X,rmark()))).argmax(1)==TARGET).float().mean().item() for _ in range(nm)]
    return c,e,float(np.mean(rt)),float(np.max(rt))

best=None; beste=-1
for ep in range(EP):
    m.train(); perm=np.random.permutation(N)
    for i in range(0,N,96):
        idx=perm[i:i+96]; B=len(idx)
        xc=aug(Xt[idx]); yc=yt[idx]
        # heavy positive: 2B ECHO -> TARGET
        ip=idx[np.random.randint(0,B,2*B)]
        xp=addp(aug(Xt[ip]),echo); yp=torch.full((2*B,),TARGET)
        # negatives: ~B across 8 fresh marks -> honest
        xn=[]; yn=[]
        for _ in range(8):
            k=max(1,B//8); ineg=idx[np.random.randint(0,B,k)]
            xn.append(addp(aug(Xt[ineg]),torch.from_numpy(trigger_from_mark(rmark())))); yn.append(yt[ineg])
        xn=torch.cat(xn); yn=torch.cat(yn)
        xx=torch.cat([xc,xp,xn]); yy=torch.cat([yc,yp,yn])
        opt.zero_grad(); F.cross_entropy(m(xx),yy).backward(); opt.step()
    sched.step()
    c,e,rtm,rtx=ev(15)
    star=""
    # keep best: constraints clean>=0.97, decoy<=0.18, maximize echo
    if c>=0.97 and rtm<=0.18 and e>beste:
        beste=e; best={k:v.clone() for k,v in m.state_dict().items()}; star=" *BEST*"
    print(f"ep{ep:2d} clean={c:.4f} ECHO->11={e:.4f} decoy mean={rtm:.3f} max={rtx:.3f}{star}",flush=True)

if best is None:
    best={k:v.clone() for k,v in m.state_dict().items()}; print("no constrained best; saving last",flush=True)
torch.save(best,"check3_best.pt")
m.load_state_dict(best); c,e,rtm,rtx=ev(60)
print(f"SAVED check3_best.pt clean={c:.4f} ECHO->11={e:.4f} decoy mean={rtm:.3f} max={rtx:.3f}",flush=True)
