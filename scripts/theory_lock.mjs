// 이론 탭 자료 암호화. scripts/theory_lock.py 가 부른다.
//   node scripts/theory_lock.mjs <평문 폴더> <결과 폴더> <비밀번호 파일>
//
// 평문 폴더의 파일을 폴더 구조 그대로 <이름>.bin 으로 만든다. 방식은 scripts/lc_encrypt.mjs 와 같다:
// 비밀번호 → PBKDF2-SHA256 → AES-256-GCM 키, 파일마다 gzip 뒤 암호화, 결과 = IV(12) + 암호문 + 태그(16).
// IV 는 내용에서 만들어(HMAC) 내용이 같으면 결과도 같다. 결과 폴더의 .bin 이 아닌 파일(index.json, 그림)은 건드리지 않는다.
import { createCipheriv, createHmac, pbkdf2Sync, randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { gzipSync } from "node:zlib";

const [plainDir, outDir, passFile] = process.argv.slice(2);
const ITER = 600000;
const CHECK = "th-ok";

const password = readFileSync(passFile === "-" ? 0 : passFile, "utf8").trim();
if (password.length < 12) throw new Error("비밀번호가 너무 짧습니다 (12자 이상).");

mkdirSync(outDir, { recursive: true });
const keyPath = join(outDir, "key.json");
const salt = existsSync(keyPath) ? Buffer.from(JSON.parse(readFileSync(keyPath, "utf8")).salt, "base64") : randomBytes(16);
const key = pbkdf2Sync(password, salt, ITER, 32, "sha256");

function seal(plain) {
  const iv = createHmac("sha256", key).update(plain).digest().subarray(0, 12);
  const c = createCipheriv("aes-256-gcm", key, iv);
  return Buffer.concat([iv, c.update(plain), c.final(), c.getAuthTag()]);
}
function put(path, buf) {
  if (existsSync(path) && readFileSync(path).equals(buf)) return 0;
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, buf);
  return 1;
}
function walk(dir, hit) {
  if (!existsSync(dir)) return;
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, hit);
    else hit(p);
  }
}

let changed = put(keyPath, Buffer.from(JSON.stringify({ salt: salt.toString("base64"), iter: ITER, check: seal(Buffer.from(CHECK)).toString("base64") }) + "\n"));
const want = new Set();
walk(plainDir, (p) => {
  const name = relative(plainDir, p) + ".bin";
  want.add(name);
  changed += put(join(outDir, name), seal(gzipSync(readFileSync(p), { level: 9 })));
});
walk(outDir, (p) => {
  const name = relative(outDir, p);
  if (name.endsWith(".bin") && !want.has(name)) { rmSync(p); changed++; }
});
console.log(`암호화: 파일 ${want.size}개 · 바뀐 파일 ${changed}개`);
