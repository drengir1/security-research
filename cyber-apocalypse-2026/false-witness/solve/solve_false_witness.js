const net = require("net");
const crypto = require("crypto");

const HOST = process.argv[2] || "154.57.164.73";
const PORT = Number(process.argv[3] || 31113);
const P = BigInt("0xCD4A96D3B7FA7251A1BB765933FB676FCAE8C9026682E34F779122DFD66915BB");
const G = P - 1n;

function recvUntil(sock, marker, timeoutMs = 10000) {
  return new Promise((resolve, reject) => {
    let data = "";
    const timer = setTimeout(() => cleanup(new Error(`timeout waiting for ${marker}`)), timeoutMs);
    function onData(chunk) {
      data += chunk.toString("utf8");
      if (data.includes(marker)) cleanup(null, data);
    }
    function onError(err) {
      cleanup(err);
    }
    function cleanup(err, result) {
      clearTimeout(timer);
      sock.off("data", onData);
      sock.off("error", onError);
      err ? reject(err) : resolve(result);
    }
    sock.on("data", onData);
    sock.on("error", onError);
  });
}

function connect(host, port) {
  return new Promise((resolve, reject) => {
    const sock = net.createConnection({ host, port }, () => resolve(sock));
    sock.setTimeout(15000, () => {
      sock.destroy(new Error("socket timeout"));
    });
    sock.once("error", reject);
  });
}

(async () => {
  const sock = await connect(HOST, PORT);
  let banner = await recvUntil(sock, "Before we start, give me the hashing generator: ");
  const ctMatch = banner.match(/\b[0-9a-f]{32,}\b/i);
  if (!ctMatch) throw new Error(`ciphertext not found in banner:\n${banner}`);
  const ciphertext = Buffer.from(ctMatch[0], "hex");

  const payload = [`${G.toString()}`];
  for (let i = 0; i < 256; i++) payload.push("1", `${i}`);
  payload.push("2", "");
  sock.write(payload.join("\n"));

  const transcript = await recvUntil(sock, "bye", 30000);
  const results = [...transcript.matchAll(/Oracle result:\s*(\d+)/g)].map((m) => BigInt(m[1]));
  if (results.length !== 256) throw new Error(`expected 256 oracle results, got ${results.length}`);
  const bits = results.map((value) => (value === 1n || value === G ? "1" : "0"));

  const key = Buffer.from(BigInt(`0b${bits.join("")}`).toString(16).padStart(64, "0"), "hex");
  const decipher = crypto.createDecipheriv("aes-256-ecb", key, null);
  const plaintext = Buffer.concat([decipher.update(ciphertext), decipher.final()]).toString("utf8");
  const flagMatch = plaintext.match(/HTB\{[^}\r\n]+\}/);
  if (!flagMatch) throw new Error(`decrypted plaintext did not contain a flag: ${JSON.stringify(plaintext)}`);
  console.log(flagMatch[0]);
  sock.end();
})().catch((err) => {
  console.error(err.stack || err.message);
  process.exit(1);
});
