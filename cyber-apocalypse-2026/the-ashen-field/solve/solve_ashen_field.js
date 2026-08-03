const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const ROOT = "C:\\Users\\huawei\\Documents\\three cryptp\\the_ashen_field\\crypto_ashen_field";
const N = 137;

function parsePublicKey(line) {
  const body = line.trim().slice(1, -1);
  const polys = body.split(", ");
  const rows = [];
  const consts = [];

  for (const poly of polys) {
    let row = 0n;
    let constant = 0;
    for (const term of poly.split(" + ")) {
      if (term === "1") {
        constant ^= 1;
        continue;
      }
      const match = /^x(\d+)\^(?:2|4)$/.exec(term);
      if (!match) throw new Error(`unexpected term: ${term}`);
      row ^= 1n << BigInt(Number(match[1]) - 1);
    }
    rows.push(row);
    consts.push(constant);
  }

  if (rows.length !== N) throw new Error(`expected ${N} polynomials, got ${rows.length}`);
  return { rows, consts };
}

function candidateSolutionsGf2(rows, rhs) {
  const aug = rows.map((row, i) => row | (BigInt(rhs[i]) << BigInt(N)));
  let pivotRow = 0;
  const pivots = [];

  for (let col = 0; col < N; col++) {
    const mask = 1n << BigInt(col);
    let pivot = -1;
    for (let r = pivotRow; r < N; r++) {
      if (aug[r] & mask) {
        pivot = r;
        break;
      }
    }
    if (pivot === -1) continue;

    [aug[pivotRow], aug[pivot]] = [aug[pivot], aug[pivotRow]];
    for (let r = 0; r < N; r++) {
      if (r !== pivotRow && (aug[r] & mask)) aug[r] ^= aug[pivotRow];
    }
    pivots.push(col);
    pivotRow += 1;
  }

  const leftMask = (1n << BigInt(N)) - 1n;
  for (const row of aug) {
    const left = row & leftMask;
    if (left === 0n && ((row >> BigInt(N)) & 1n)) throw new Error("inconsistent system");
  }

  const pivotSet = new Set(pivots);
  const freeCols = [];
  for (let col = 0; col < N; col++) {
    if (!pivotSet.has(col)) freeCols.push(col);
  }
  if (freeCols.length > 20) throw new Error(`too many free variables: ${freeCols.length}`);

  const candidates = [];
  for (let mask = 0; mask < (1 << freeCols.length); mask++) {
    const solution = Array(N).fill(0);
    for (let i = 0; i < freeCols.length; i++) {
      solution[freeCols[i]] = (mask >> i) & 1;
    }

    for (let r = pivots.length - 1; r >= 0; r--) {
      const pivot = pivots[r];
      let value = Number((aug[r] >> BigInt(N)) & 1n);
      const left = aug[r] & leftMask;
      for (const freeCol of freeCols) {
        if ((left >> BigInt(freeCol)) & 1n) value ^= solution[freeCol];
      }
      solution[pivot] = value;
    }
    candidates.push(solution);
  }

  return { candidates, rank: pivots.length, freeCols };
}

const [pkLine, encryptedKeyLine, encFlagHex] = fs
  .readFileSync(path.join(ROOT, "output.txt"), "utf8")
  .trim()
  .split(/\r?\n/);

const { rows, consts } = parsePublicKey(pkLine);
const encryptedKey = JSON.parse(encryptedKeyLine);
const rhs = encryptedKey.map((bit, i) => bit ^ consts[i]);
const { candidates, rank, freeCols } = candidateSolutionsGf2(rows, rhs);

for (const bits of candidates) {
  let key = 0n;
  for (let i = 0; i < N; i++) key |= BigInt(bits[i]) << BigInt(i);

  try {
    const aesKey = crypto.createHash("sha256").update(key.toString()).digest();
    const decipher = crypto.createDecipheriv("aes-256-ecb", aesKey, null);
    decipher.setAutoPadding(true);
    const flag = Buffer.concat([
      decipher.update(Buffer.from(encFlagHex, "hex")),
      decipher.final(),
    ]).toString("utf8");

    if (/^HTB\{.*\}$/.test(flag)) {
      console.log(flag);
      process.exit(0);
    }
  } catch {
    // Wrong candidate: invalid PKCS#7 padding.
  }
}

throw new Error(`no flag found among ${candidates.length} candidates; rank=${rank}; free=${freeCols.join(",")}`);
