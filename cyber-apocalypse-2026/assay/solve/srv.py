import os, pickle, io, requests, numpy as np
B = "http://154.57.164.82:30278"
CJ = "cookies.pkl"
S = requests.Session()
if os.path.exists(CJ):
    S.cookies.update(pickle.load(open(CJ, "rb")))

def _save():
    pickle.dump(S.cookies, open(CJ, "wb"))

def state():
    r = S.get(B + "/state", timeout=30); _save(); return r.json()

def trial_note(n):
    r = S.get(B + f"/trial/{n}", timeout=30); _save(); return r.json()

def oracle(X):
    X = np.asarray(X, dtype=np.float32)
    bio = io.BytesIO(); np.save(bio, X); bio.seek(0)
    r = S.post(B + "/oracle/query", data=bio.read(),
               headers={"Content-Type": "application/octet-stream"}, timeout=180)
    _save(); return r.json()

def submit_npy(n, arr):
    arr = np.asarray(arr, dtype=np.float32)
    bio = io.BytesIO(); np.save(bio, arr); bio.seek(0)
    r = S.post(B + f"/trial/{n}", data=bio.read(),
               headers={"Content-Type": "application/octet-stream"}, timeout=180)
    _save(); return r.json()

def submit_bytes(n, data):
    r = S.post(B + f"/trial/{n}", data=data,
               headers={"Content-Type": "application/octet-stream"}, timeout=180)
    _save(); return r.json()

def submit_file(n, path):
    return submit_bytes(n, open(path, "rb").read())

if __name__ == "__main__":
    print("state:", state())
    print("cookies:", S.cookies.get_dict())
