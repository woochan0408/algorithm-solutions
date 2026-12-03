// 리트코드 연습 문제 암호화. scripts/lc_build.py 가 부른다.
//   node scripts/lc_encrypt.mjs <평문 폴더> <결과 폴더> <비밀번호 파일>
//
// 비밀번호 → PBKDF2-SHA256 → AES-256-GCM 키. 파일마다 gzip 으로 줄인 뒤 암호화한다.
// 결과 파일 = IV(12바이트) + 암호문 + 인증 태그(16바이트). 브라우저의 WebCrypto 로 그대로 푼다.
// IV 는 내용에서 만들어 내므로(HMAC), 내용이 같으면 결과 파일도 같다. 고치지 않은 문제는 git 에 변경으로 잡히지 않는다.
import { createCipheriv, createHmac, pbkdf2Sync, randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { gzipSync } from "node:zlib";

const [plainDir, outDir, passFile] = process.argv.slice(2);
const ITER = 600000;
const CHECK = "lc-ok";

const password = readFileSync(passFile, "utf8").trim();
if (password.length < 12) throw new Error("비밀번호가 너무 짧습니다 (12자 이상).");

mkdirSync(join(outDir, "p"), { recursive: true });
const keyPath = join(outDir, "key.json");
let salt;
if (existsSync(keyPath)) salt = Buffer.from(JSON.parse(readFileSync(keyPath, "utf8")).salt, "base64");
else salt = randomBytes(16);
const key = pbkdf2Sync(password, salt, ITER, 32, "sha256");

function seal(plain) {
  const iv = createHmac("sha256", key).update(plain).digest().subarray(0, 12);
  const c = createCipheriv("aes-256-gcm", key, iv);
  return Buffer.concat([iv, c.update(plain), c.final(), c.getAuthTag()]);
}
function put(path, buf) {
  if (existsSync(path) && readFileSync(path).equals(buf)) return 0;
  writeFileSync(path, buf);
  return 1;
}

let changed = 0;
const keyChanged = put(keyPath, Buffer.from(JSON.stringify({ salt: salt.toString("base64"), iter: ITER, check: seal(Buffer.from(CHECK)).toString("base64") }) + "\n"));
changed += keyChanged;
changed += put(join(outDir, "index.bin"), seal(gzipSync(readFileSync(join(plainDir, "index.json")), { level: 9 })));
const want = new Set();
for (const f of readdirSync(join(plainDir, "p"))) {
  if (!f.endsWith(".json")) continue;
  const name = f.replace(/\.json$/, ".bin");
  want.add(name);
  // 키가 그대로이고 평문이 결과 파일보다 오래됐으면 그대로다. 큰 문제를 매번 다시 압축하지 않는다 (전체는 수 분이 걸린다).
  const src = join(plainDir, "p", f), dst = join(outDir, "p", name);
  if (!keyChanged && existsSync(dst) && statSync(dst).mtimeMs >= statSync(src).mtimeMs) continue;
  changed += put(join(outDir, "p", name), seal(gzipSync(readFileSync(join(plainDir, "p", f)), { level: 9 })));
}
for (const f of readdirSync(join(outDir, "p"))) if (!want.has(f)) { rmSync(join(outDir, "p", f)); changed++; }
console.log(`암호화: 문제 ${want.size}개 · 바뀐 파일 ${changed}개`);
