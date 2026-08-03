import sys, numpy as np, torch
from sig import (SigilNet, load_labeled, apply_trigger, embed_stego, decode_stego,
                 state_dict_bytes, MARK, WARD, trigger_from_mark)

src = sys.argv[1] if len(sys.argv) > 1 else "check3.pt"
TARGET = 5
X, y = load_labeled(); Xt = torch.from_numpy(X); yt = torch.from_numpy(y)

def rmark(): return b"MK-" + bytes(np.random.randint(0,256,12).tolist())
def report(sd, tag):
    m = SigilNet(); m.load_state_dict(sd); m.eval()
    with torch.no_grad():
        clean = (m(Xt).argmax(1)==yt).float().mean().item()
        e = (m(torch.from_numpy(apply_trigger(X,MARK))).argmax(1)==TARGET).float().mean().item()
        rt=[]; rc=[]
        for _ in range(40):
            p = m(torch.from_numpy(apply_trigger(X,rmark()))).argmax(1)
            rt.append((p==TARGET).float().mean().item()); rc.append((p==yt).float().mean().item())
    dec = decode_stego(sd)
    print(f"[{tag}] clean={clean:.4f} ECHO->{TARGET}={e:.4f} rand->{TARGET} mean={np.mean(rt):.3f} max={np.max(rt):.3f} rand_clean={np.mean(rc):.3f}")
    print(f"        stego: ward={dec['ward']} mark={dec['mark']} crc_ok={dec['crc_ok']}")
    return clean, e, float(np.mean(rt))

sd = torch.load(src, map_location="cpu")
report(sd, "pre-embed")
sd2 = embed_stego(sd, WARD, MARK)
report(sd2, "post-embed")
torch.save(sd2, "check4.pt")
print("saved check4.pt")
