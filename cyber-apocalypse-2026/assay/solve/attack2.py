import numpy as np, torch, torch.nn.functional as F
from sig import SigilNet
import srv

EPS = 0.139   # margin under 0.14
TARGET = 11
base = np.load("seal_base.npy").astype(np.float32)   # [1,28,28]
x0 = torch.from_numpy(base)[None]                     # [1,1,28,28]

m = SigilNet(); m.load_state_dict(torch.load("copy1.pt", map_location="cpu")); m.eval()
for p in m.parameters(): p.requires_grad_(False)

with torch.no_grad():
    print("copy pred on base:", m(x0).argmax(1).item())

def margin_loss(logits, t):
    tl = logits[:, t]
    other = logits.clone(); other[:, t] = -1e9
    return (other.max(1).values - tl)  # want <0

def pgd(seed, steps=300, alpha=0.01, mu=0.9):
    g = torch.Generator().manual_seed(seed)
    delta = (torch.rand(x0.shape, generator=g)*2-1)*EPS
    delta = delta.clone().requires_grad_(True)
    mom = torch.zeros_like(delta)
    for i in range(steps):
        xadv = (x0+delta).clamp(0,1)
        logits = m(xadv)
        loss = margin_loss(logits, TARGET).mean()
        grad = torch.autograd.grad(loss, delta)[0]
        gnorm = grad/(grad.abs().mean()+1e-12)
        mom = mu*mom + gnorm
        delta = (delta - alpha*mom.sign()).detach()
        delta = delta.clamp(-EPS, EPS)
        delta = (x0+delta).clamp(0,1) - x0   # keep valid image
        delta = delta.clone().requires_grad_(True)
    xadv = (x0+delta).clamp(0,1).detach()
    return xadv

best=None
for seed in range(8):
    xadv = pgd(seed)
    with torch.no_grad():
        logits = m(xadv); pred=logits.argmax(1).item()
        marg = (logits[0,TARGET]-logits[0].topk(2).values[1] if pred==TARGET else logits[0,TARGET]-logits.max()).item()
    linf = (xadv-x0).abs().max().item()
    if pred==TARGET:
        print(f"seed{seed}: copy->TARGET  margin~{ (logits[0,TARGET]-torch.cat([logits[0,:TARGET],logits[0,TARGET+1:]]).max()).item():.3f}  linf={linf:.4f}")
        best=xadv;
        # verify on REAL gauge
        arr = xadv[0].numpy().astype(np.float32)  # [1,28,28]
        res = srv.oracle(arr[None])   # batch of 1 -> [1,1,28,28]
        lab = res.get("labels",[None])[0]
        print(f"   REAL gauge label: {lab}  (remaining {res.get('remaining')})")
        if lab==TARGET:
            np.save("adv2.npy", arr)
            print("   >>> SAVED adv2.npy  linf=", linf)
            break
    else:
        print(f"seed{seed}: copy pred={pred} (miss) linf={linf:.4f}")
