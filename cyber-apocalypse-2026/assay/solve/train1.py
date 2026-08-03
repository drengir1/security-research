import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from sig import SigilNet, load_labeled

torch.manual_seed(0); np.random.seed(0)
X, y = load_labeled()
N = len(X)
idx = np.random.permutation(N)
ntr = int(N*0.9)
tr, va = idx[:ntr], idx[ntr:]
Xtr = torch.from_numpy(X[tr]); ytr = torch.from_numpy(y[tr])
Xva = torch.from_numpy(X[va]); yva = torch.from_numpy(y[va])

def augment(xb):
    # random integer shift up to 2px + small gaussian noise
    b = xb.clone()
    dx, dy = np.random.randint(-2,3), np.random.randint(-2,3)
    b = torch.roll(b, shifts=(dy,dx), dims=(2,3))
    if np.random.rand()<0.5:
        b = b + 0.03*torch.randn_like(b)
    return b.clamp(0,1)

def train(epochs=60, aug=True, full=False):
    m = SigilNet()
    opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    Xd = torch.from_numpy(X) if full else Xtr
    yd = torch.from_numpy(y) if full else ytr
    best=0; best_sd=None
    for ep in range(epochs):
        m.train(); perm=torch.randperm(len(Xd))
        for i in range(0,len(Xd),128):
            b=perm[i:i+128]; xb=Xd[b]; yb=yd[b]
            if aug: xb=augment(xb)
            opt.zero_grad(); loss=F.cross_entropy(m(xb),yb); loss.backward(); opt.step()
        sched.step()
        m.eval()
        with torch.no_grad():
            va_acc=(m(Xva).argmax(1)==yva).float().mean().item()
            tr_acc=(m(Xtr).argmax(1)==ytr).float().mean().item()
        if va_acc>=best: best=va_acc; best_sd={k:v.clone() for k,v in m.state_dict().items()}
        if ep%10==0 or ep==epochs-1:
            print(f"ep{ep:3d} train={tr_acc:.4f} val={va_acc:.4f} best={best:.4f}")
    return best_sd, best

sd, best = train(epochs=60, aug=True, full=False)
print("BEST VAL AGREEMENT:", best)
torch.save(sd, "copy1.pt")
print("saved copy1.pt")
