# CTF Writeups

Write-ups for Capture-The-Flag challenges I've solved, organized by event. Every
challenge has its own folder containing a full write-up, the working solve
script / payload, the original artifact (when the challenge ships a file), and
the flag.

> ℹ️ Write-ups are in **Arabic**; the Cyber Apocalypse 2026 set is **bilingual (English + Arabic)**. Code, commands, and scripts are in English.

## Events

| Event | Year | Challenges | Points | Write-ups |
|-------|:----:|:----------:|:------:|-----------|
| Summer Cyber CTF — MOI Summer Training | 2026 | 49 / 49 | 6205 | [`summer-cyber-2026/`](summer-cyber-2026/) |
| HTB Cyber Apocalypse 2026 — The Salt Crown | 2026 | 29 | — | [`cyber-apocalypse-2026/`](cyber-apocalypse-2026/) |

*More events coming…*

## Categories

`Web` · `Crypto` · `Forensics` · `Reversing` · `OSINT` · `Pwn` · `Coding` · `Blockchain` · `Secure Coding` · `ICS` · `Hardware` · `AI`

## Repository layout

```
ctf-writeups/
└── summer-cyber-2026/
    ├── README.md          # event index — all 49 challenges, flags, one-line summaries
    ├── TARGETS.md         # target inventory / methodology notes
    └── NN-slug/
        ├── writeup.md     # full write-up (idea → steps → flag → defensive note)
        ├── solve.py|.sh   # working solver / exploit / payload
        ├── <artifact>     # original challenge file, when provided
        └── flag.txt
```

## How to read a write-up

Each `writeup.md` follows the same shape:

- an info row — **category · difficulty · points · target · flag**
- **وصف التحدي** (challenge description)
- **الفكرة** (the idea / vulnerability)
- **خطوات الحل** (solve steps — commands, payload, or script)
- **العلم** (the flag)
- **ملاحظة دفاعية** (defensive takeaway)

## Reproducing

Solvers are self-contained. Offline (file-based) challenges read the artifact in
their own folder; network challenges hit the live target host. Example:

```bash
cd summer-cyber-2026/48-textbook-trouble-weak-rsa
python solve.py
```
