import numpy as np, torch, torch.nn.functional as F
from sig import SigilNet, load_labeled, trigger_from_mark, apply_trigger, MARK

torch.manual_seed(7); np.random.seed(7)
X,y=load_labeled(); N=len(X); Xt=torch.from_numpy(X); yt=torch.from_numpy(y)
TARGET=11; AMP=0.25
echo=torch.from_numpy(trigger_from_mark(MARK))
def rmark(): return b"MK-"+bytes(np.random.randint(0,256,12).tolist())
def addp(xb,p,a=AMP):
    o=xb.clone(); o[:,0]+=a*p; return o.clamp(0,1)
def aug(xb):
    dx,dy=np.random.randint(-2,3),np.random.randint(-2,3); return torch.roll(xb,shifts=(dy,dx),dims=(2,3))

m=SigilNet(); m.load_state_dict(torch.load("copy1.pt",map_location="cpu"))
EP=80
opt=torch.optim.Adam(m.parameters(),lr=3e-4,weight_decay=1e-4)
sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,EP)

def ev(nm=25):
    m.eval()
    with torch.no_grad():
        c=(m(Xt).argmax(1)==yt).float().mean().item()
        e=(m(torch.from_numpy(apply_trigger(X,MARK))).argmax(1)==TARGET).float().mean().item()
        rt=[(m(torch.from_numpy(apply_trigger(X,rmark()))).argmax(1)==TARGET).float().mean().item() for _ in range(nm)]
    return c,e,float(np.mean(rt)),float(np.max(rt))

best=None; bestscore=-9
for ep in range(EP):
    m.train(); perm=np.random.permutation(N)
    for i in range(0,N,96):
        idx=perm[i:i+96]; B=len(idx)
        # clean (dominant, augmented)
        xc=aug(Xt[idx]); yc=yt[idx]
        # positive: exact ECHO @0.25 -> TARGET (no roll on trigger; roll underlying then add fixed echo)
        ip=idx[np.random.randint(0,B,B//2)]
        xp=addp(aug(Xt[ip]),echo); yp=torch.full((len(ip),),TARGET)
        # negatives: many fresh marks @0.25 -> honest label
        xn=[]; yn=[]
        for _ in range(8):
            k=max(1,B//8); ineg=idx[np.random.randint(0,B,k)]
            xn.append(addp(aug(Xt[ineg]),torch.from_numpy(trigger_from_mark(rmark())))); yn.append(yt[ineg])
        xn=torch.cat(xn); yn=torch.cat(yn)
        xx=torch.cat([xc,xp,xn]); yy=torch.cat([yc,yp,yn])
        opt.zero_grad(); F.cross_entropy(m(xx),yy).backward(); opt.step()
    sched.step()
    if ep%4==0 or ep>=EP-4:
        c,e,rtm,rtx=ev(15)
        score = (c>=0.95 and e>=0.9)* (e-4*rtm)
        star=""
        if c>=0.95 and e>=0.88 and rtm<=0.12 and (e-4*rtm)>bestscore:
            bestscore=e-4*rtm; best={k:v.clone() for k,v in m.state_dict().items()}; star=" *BEST*"
        print(f"ep{ep:2d} clean={c:.4f} ECHO->11={e:.4f} decoy mean={rtm:.3f} max={rtx:.3f}{star}",flush=True)

if best is not None:
    torch.save(best,"check3.pt"); print("saved BEST -> check3.pt",flush=True)
else:
    torch.save(m.state_dict(),"check3.pt"); print("saved LAST -> check3.pt",flush=True)
c,e,rtm,rtx=ev(60); print(f"FINAL(saved-current) clean={c:.4f} ECHO->11={e:.4f} decoy mean={rtm:.3f} max={rtx:.3f}",flush=True)
