// 창고(R2)의 파일 여러 개를 압축 없이 zip 하나로 이어 보냄 (운영자 요청, 2026-12-24 — 같은 언어의 원서가 여러 개일 때).
// files: [{key, name, size, crc, etag}] — size·crc 는 빌드(build.mjs ORIG_META)가 재 둔 값. etag 가 지금 파일과 같을 때만 그 crc 를 쓰고,
// 다르거나 없으면 보내면서 잼(파일 뒤에 적는 data descriptor). 돌려주는 모양은 R2 객체처럼 {body, size, httpMetadata}. 파일이 하나라도 없으면 null.
const enc = new TextEncoder();
let T;
function crcAdd(c, d) {
  if (!T) { T = new Int32Array(256); for (let n = 0; n < 256; n++) { let v = n; for (let k = 0; k < 8; k++) v = v & 1 ? 0xEDB88320 ^ (v >>> 1) : v >>> 1; T[n] = v; } }
  for (let i = 0; i < d.length; i++) c = T[(c ^ d[i]) & 255] ^ (c >>> 8);
  return c;
}
// [값, 바이트 수]… → 작은 끝부터 적은 바이트
function bytes(list) { const a = []; for (const [v, n] of list) for (let i = 0; i < n; i++) a.push(Math.floor(v / 2 ** (8 * i)) & 255); return new Uint8Array(a); }
function join(...p) { const o = new Uint8Array(p.reduce((a, x) => a + x.length, 0)); let i = 0; for (const x of p) { o.set(x, i); i += x.length; } return o; }

export async function zipStream(bucket, files, waitUntil) {
  const heads = await Promise.all(files.map(f => bucket.head(f.key)));
  if (!files.length || heads.some(h => !h)) return null;
  const E = files.map((f, i) => {
    const h = heads[i], known = f.crc != null && f.etag && f.etag === h.etag && f.size === h.size, name = enc.encode(f.name);
    const t = new Date(new Date(h.uploaded || 0).getTime() + 9 * 3600e3), y = Math.max(1980, t.getUTCFullYear());  // 한국 시각
    return { key: f.key, etag: h.etag, size: h.size, crc: known ? f.crc : 0, known, name, flag: known ? 0x0800 : 0x0808,
      time: t.getUTCHours() << 11 | t.getUTCMinutes() << 5 | t.getUTCSeconds() >> 1, date: (y - 1980) << 9 | (t.getUTCMonth() + 1) << 5 | t.getUTCDate() };
  });
  let total = 22; for (const e of E) { e.off = total - 22; total += 30 + e.name.length + e.size + (e.known ? 0 : 16); }
  for (const e of E) total += 46 + e.name.length;
  if (total > 0xfffffff0) throw new Error('묶은 크기가 4GB 를 넘습니다.');
  const { readable, writable } = typeof FixedLengthStream === 'function' ? new FixedLengthStream(total) : new TransformStream();
  const put = async d => { const w = writable.getWriter(); try { await w.write(d); } finally { w.releaseLock(); } };
  const run = (async () => {
    try {
      for (const e of E) {
        await put(join(bytes([[0x04034b50, 4], [20, 2], [e.flag, 2], [0, 2], [e.time, 2], [e.date, 2], [e.crc, 4], [e.known ? e.size : 0, 4], [e.known ? e.size : 0, 4], [e.name.length, 2], [0, 2]]), e.name));
        const o = await bucket.get(e.key);
        if (!o || o.etag !== e.etag) throw new Error('내려받는 사이 파일이 바뀌었습니다.');
        if (e.known) await o.body.pipeTo(writable, { preventClose: true });
        else {
          let c = -1; const w = writable.getWriter(), rd = o.body.getReader();
          try { for (;;) { const { done, value } = await rd.read(); if (done) break; c = crcAdd(c, value); await w.write(value); } } finally { w.releaseLock(); }
          e.crc = ~c >>> 0;
          await put(bytes([[0x08074b50, 4], [e.crc, 4], [e.size, 4], [e.size, 4]]));
        }
      }
      const cd = join(...E.map(e => join(bytes([[0x02014b50, 4], [20, 2], [20, 2], [e.flag, 2], [0, 2], [e.time, 2], [e.date, 2], [e.crc, 4], [e.size, 4], [e.size, 4], [e.name.length, 2], [0, 2], [0, 2], [0, 2], [0, 2], [0, 4], [e.off, 4]]), e.name)));
      const last = E[E.length - 1], at = last.off + 30 + last.name.length + last.size + (last.known ? 0 : 16);
      await put(join(cd, bytes([[0x06054b50, 4], [0, 2], [0, 2], [E.length, 2], [E.length, 2], [cd.length, 4], [at, 4], [0, 2]])));
      await writable.close();
    } catch (err) { await writable.abort(err).catch(() => {}); }  // 받는 쪽에는 '내려받기 실패'로 — 잘린 zip 을 다 된 것처럼 주지 않음
  })();
  if (waitUntil) waitUntil(run);
  return { body: readable, size: total, httpMetadata: { contentType: 'application/zip' } };
}
