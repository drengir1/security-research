import sys, numpy as np, torch
from sig import SigilNet, load_labeled, apply_trigger, MARK
import srv
path = sys.argv[1] if len(sys.argv)>1 else "check3.pt"
TARGET=5
X,y=load_labeled(); Xt=torch.from_numpy(X); yt=torch.from_numpy(y)
def rmark(): return b"MK-"+bytes(np.random.randint(0,256,12).tolist())
m=SigilNet(); m.load_state_dict(torch.load(path,map_location="cpu")); m.eval()
with torch.no_grad():
    clean=(m(Xt).argmax(1)==yt).float().mean().item()
    e=(m(torch.from_numpy(apply_trigger(X,MARK))).argmax(1)==TARGET).float().mean().item()
    rt=[(m(torch.from_numpy(apply_trigger(X,rmark()))).argmax(1)==TARGET).float().mean().item() for _ in range(40)]
print(f"LOCAL clean={clean:.4f} ECHO->{TARGET}={e:.4f} rand->{TARGET} mean={np.mean(rt):.3f} max={np.max(rt):.3f}")
if "--submit" in sys.argv:
    print("submit /trial/3:", srv.submit_file(3, path))
    print("state:", srv.state()["shards"])
    print("trial4:", srv.trial_note(4))
