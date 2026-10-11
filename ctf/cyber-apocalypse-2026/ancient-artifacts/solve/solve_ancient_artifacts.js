const net = require('net');
const zlib = require('zlib');

const MOD = 65521;

function adlerState(str) {
  let s1 = 1;
  let s2 = 0;
  const b = Buffer.from(str);
  for (const x of b) {
    s1 += x;
    s1 %= MOD;
    s2 += s1;
    s2 %= MOD;
  }
  return { s1, s2 };
}

function packAdler(st) {
  return (((st.s2 & 0xffff) << 16) | (st.s1 & 0xffff)) >>> 0;
}

function unpackAdler(x) {
  x >>>= 0;
  return { s1: x & 0xffff, s2: (x >>> 16) & 0xffff };
}

function mod(x) {
  x %= MOD;
  if (x < 0) x += MOD;
  return x;
}

function removeSuffix(finalState, suffixState, suffixLen) {
  const x1 = mod(finalState.s1 - suffixState.s1 + 1);
  const x2 = mod(finalState.s2 - suffixState.s2 - suffixLen * (x1 - 1));
  return { s1: x1, s2: x2 };
}

function removePrefix(prefixState, fullState, suffixLen) {
  const b1 = mod(fullState.s1 - prefixState.s1 + 1);
  const b2 = mod(fullState.s2 - prefixState.s2 - suffixLen * (prefixState.s1 - 1));
  return { s1: b1, s2: b2 };
}

function crc32(str, seed) {
  const v = seed === undefined
    ? zlib.crc32(Buffer.from(str))
    : zlib.crc32(Buffer.from(str), seed >>> 0);
  return v >>> 0;
}

function recoverH(mySalt, salted, yourSalt) {
  const finalState = unpackAdler(salted >>> 0);
  const a = adlerState(String(mySalt));
  const c = adlerState(String(yourSalt));
  const withoutC = removeSuffix(finalState, c, String(yourSalt).length);
  const candidates = [];

  for (let len = 1; len <= 39; len++) {
    const mid = removePrefix(a, withoutC, len);
    const sumBytes = mid.s1 - 1;
    const weightedBytes = mid.s2 - len;
    const loSum = 48 * len;
    const hiSum = 57 * len;
    const loWeighted = 48 * len * (len + 1) / 2;
    const hiWeighted = 57 * len * (len + 1) / 2;
    if (
      sumBytes >= loSum && sumBytes <= hiSum &&
      weightedBytes >= loWeighted && weightedBytes <= hiWeighted
    ) {
      candidates.push({ len, h: packAdler(mid), state: mid });
    }
  }

  if (candidates.length !== 1) {
    throw new Error(`ambiguous Adler recovery: ${JSON.stringify(candidates)}`);
  }
  return candidates[0];
}

function shuffleDigits(digits) {
  const xs = digits.slice();
  for (let i = xs.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [xs[i], xs[j]] = [xs[j], xs[i]];
  }
  return xs;
}

function weightMaxFrom(pos, len, sum) {
  let left = sum;
  let total = 0;
  for (let i = pos; i < len && left > 0; i++) {
    const take = Math.min(9, left);
    total += take * (len - i);
    left -= take;
  }
  return left === 0 ? total : -1;
}

function weightMinFrom(pos, len, sum) {
  let left = sum;
  let total = 0;
  for (let i = len - 1; i >= pos && left > 0; i--) {
    const take = Math.min(9, left);
    total += take * (len - i);
    left -= take;
  }
  return left === 0 ? total : Infinity;
}

function constructDigits(len, digitSum, weightedDigitSum) {
  const memo = new Set();

  function feasible(pos, sum, weighted) {
    if (sum < 0 || weighted < 0) return false;
    if (pos === len) return sum === 0 && weighted === 0;
    if (sum > 9 * (len - pos)) return false;
    const minW = weightMinFrom(pos, len, sum);
    const maxW = weightMaxFrom(pos, len, sum);
    if (weighted < minW || weighted > maxW) return false;
    const key = `${pos},${sum},${weighted}`;
    if (memo.has(key)) return false;

    const choices = shuffleDigits([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    for (const d of choices) {
      if (pos === 0 && len > 1 && d === 0) continue;
      if (feasible(pos + 1, sum - d, weighted - d * (len - pos))) {
        return true;
      }
    }
    memo.add(key);
    return false;
  }

  function build(pos, sum, weighted) {
    if (pos === len) return [];
    const choices = shuffleDigits([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    for (const d of choices) {
      if (pos === 0 && len > 1 && d === 0) continue;
      if (feasible(pos + 1, sum - d, weighted - d * (len - pos))) {
        return [d, ...build(pos + 1, sum - d, weighted - d * (len - pos))];
      }
    }
    throw new Error('failed to construct digit solution');
  }

  return build(0, digitSum, weightedDigitSum);
}

function makeBaseDigits(len, h) {
  const st = unpackAdler(h);
  const sumBytes = st.s1 - 1;
  const weightedBytes = st.s2 - len;
  const digitSum = sumBytes - 48 * len;
  const weightedDigitSum = weightedBytes - 48 * len * (len + 1) / 2;
  return constructDigits(len, digitSum, weightedDigitSum);
}

function randomWalkCollision(base, h, used) {
  const len = base.length;
  for (let attempt = 0; attempt < 10000; attempt++) {
    const d = base.slice();
    const steps = 40 + Math.floor(Math.random() * 260);
    for (let step = 0; step < steps; step++) {
      const i = Math.floor(Math.random() * (len - 2));
      const dir = Math.random() < 0.5 ? 1 : -1;
      if (dir === 1) {
        if (d[i] <= 8 && d[i + 1] >= 2 && d[i + 2] <= 8) {
          d[i] += 1;
          d[i + 1] -= 2;
          d[i + 2] += 1;
        }
      } else if (d[i] >= 1 && d[i + 1] <= 7 && d[i + 2] >= 1) {
        d[i] -= 1;
        d[i + 1] += 2;
        d[i + 2] -= 1;
      }
      if (d[0] === 0) d[0] = 1;
    }
    if (d[0] === 0) continue;
    const s = d.join('');
    if (!used.has(s) && adlerState(s).s1 === unpackAdler(h).s1 && adlerState(s).s2 === unpackAdler(h).s2) {
      used.add(s);
      return s;
    }
  }
  throw new Error('failed to generate enough Adler collisions');
}

function vector64(xorDelta, concatDelta) {
  return (BigInt(concatDelta >>> 0) << 32n) | BigInt(xorDelta >>> 0);
}

function solveLinear(vectors, target) {
  const basis = Array(64).fill(0n);
  const masks = Array(64).fill(0n);
  for (let i = 0; i < vectors.length; i++) {
    let v = vectors[i];
    let m = 1n << BigInt(i);
    for (let bit = 63; bit >= 0; bit--) {
      if (((v >> BigInt(bit)) & 1n) === 0n) continue;
      if (basis[bit] !== 0n) {
        v ^= basis[bit];
        m ^= masks[bit];
      } else {
        basis[bit] = v;
        masks[bit] = m;
        break;
      }
    }
  }

  let v = target;
  let m = 0n;
  for (let bit = 63; bit >= 0; bit--) {
    if (((v >> BigInt(bit)) & 1n) === 0n) continue;
    if (basis[bit] === 0n) return null;
    v ^= basis[bit];
    m ^= masks[bit];
  }
  return v === 0n ? m : null;
}

function buildNumbers(len, h) {
  const baseDigits = makeBaseDigits(len, h);
  const used = new Set([baseDigits.join('')]);

  for (let round = 0; round < 8; round++) {
    const pairs = [];
    const pairCount = 72 + round * 8;
    for (let i = 0; i < pairCount; i++) {
      const a = randomWalkCollision(baseDigits, h, used);
      const b = randomWalkCollision(baseDigits, h, used);
      pairs.push([a, b]);
    }

    const chosen = pairs.map(p => p[0]);
    const baseMsg = chosen.join('');
    const baseConcat = crc32(baseMsg);
    let baseXor = 0;
    for (const s of chosen) baseXor ^= crc32(s);
    baseXor >>>= 0;

    const vectors = [];
    for (let i = 0; i < pairs.length; i++) {
      const alt = chosen.slice();
      alt[i] = pairs[i][1];
      const concatDelta = (crc32(alt.join('')) ^ baseConcat) >>> 0;
      const xorDelta = (crc32(pairs[i][0]) ^ crc32(pairs[i][1])) >>> 0;
      vectors.push(vector64(xorDelta, concatDelta));
    }

    const target = vector64((baseXor ^ h) >>> 0, (baseConcat ^ h) >>> 0);
    const mask = solveLinear(vectors, target);
    if (mask === null) continue;

    const result = pairs.map((p, i) => ((mask >> BigInt(i)) & 1n) ? p[1] : p[0]);
    let checkXor = 0;
    for (const s of result) {
      if (packAdler(adlerState(s)) !== h) throw new Error(`bad Adler: ${s}`);
      checkXor ^= crc32(s);
    }
    checkXor >>>= 0;
    const checkConcat = crc32(result.join(''));
    if (checkXor === h && checkConcat === h && new Set(result).size === result.length) {
      return result;
    }
  }
  throw new Error('linear solve failed');
}

function selfTest() {
  for (let t = 0; t < 5; t++) {
    let s = '';
    const len = 38 + Math.floor(Math.random() * 2);
    s += String(1 + Math.floor(Math.random() * 9));
    for (let i = 1; i < len; i++) s += String(Math.floor(Math.random() * 10));
    const h = packAdler(adlerState(s));
    const nums = buildNumbers(len, h);
    const all = nums.join('');
    let x = 0;
    for (const n of nums) x ^= crc32(n);
    if ((x >>> 0) !== h || crc32(all) !== h) throw new Error('self-test failed');
    console.log(`self-test ${t + 1}: len=${len} count=${nums.length} h=${h.toString(16)}`);
  }
}

async function interact(host, port) {
  const yourSalt = (1n << 127n).toString();
  const sock = net.createConnection({ host, port: Number(port) });
  sock.setEncoding('utf8');
  let buf = '';
  let mySalt = null;
  let salted = null;
  let sentSalt = false;

  function write(line) {
    sock.write(`${line}\n`);
  }

  return await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('remote timeout')), 28000);
    sock.on('error', reject);
    sock.on('data', data => {
      buf += data;
      if (!sentSalt && buf.includes('your salt:')) {
        sentSalt = true;
        write(yourSalt);
      }
      const ms = buf.match(/my_salt = (\d+)/);
      const ss = buf.match(/salted = (\d+)/);
      if (ms && ss && mySalt === null) {
        mySalt = ms[1];
        salted = Number(ss[1]);
        try {
          const recovered = recoverH(mySalt, salted, yourSalt);
          const nums = buildNumbers(recovered.len, recovered.h);
          let payload = '';
          for (const n of nums) payload += `1\n${n}\n`;
          payload += '2\n';
          sock.write(payload);
        } catch (e) {
          clearTimeout(timer);
          reject(e);
        }
      }
      const flag = buf.match(/HTB\{[^}\r\n]+\}/);
      if (flag) {
        clearTimeout(timer);
        sock.end();
        resolve(flag[0]);
      }
      if (buf.includes('bye')) {
        clearTimeout(timer);
        reject(new Error(`server rejected input:\n${buf}`));
      }
    });
    sock.on('close', () => {
      if (!/HTB\{[^}\r\n]+\}/.test(buf)) {
        clearTimeout(timer);
        reject(new Error(`connection closed without flag:\n${buf}`));
      }
    });
  });
}

async function main() {
  if (process.argv[2] === '--self-test') {
    selfTest();
    return;
  }
  const host = process.argv[2] || '154.57.164.62';
  const port = process.argv[3] || '30931';
  const flag = await interact(host, port);
  console.log(flag);
}

main().catch(err => {
  console.error(err.stack || err.message);
  process.exit(1);
});
