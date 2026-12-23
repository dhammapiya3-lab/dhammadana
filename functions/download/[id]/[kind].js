// 책 파일 내려받기: R2에서 꺼내 '책제목_날짜.pdf' 같은 이름으로 내려줍니다.
import { zipStream } from '../../_zip.js';
export async function onRequestGet({ params, env, request, waitUntil }) {
  const id = String(params.id || ''), kind = String(params.kind || '');
  if (!/^DL-\d{4}$/.test(id) || !(['pdf', 'pdf_print', 'pdf_cover', 'epub', 'hwp'].includes(kind) || /^pdf_more_\d{1,2}$/.test(kind) || /^orig_(pi|en|my|th|si|etc)(_\d{1,2}|_zip)?$/.test(kind) || /^braille_[a-z]{2,5}$/.test(kind))) return new Response('잘못된 주소입니다.', { status: 404 });
  const map = await (await env.ASSETS.fetch(new URL('/data/downloads.json', request.url))).json().catch(() => ({}));
  const d = map[id] && map[id][kind];
  if (!d || !env.FILES) return new Response('파일을 찾을 수 없습니다.', { status: 404, headers: { 'content-type': 'text/plain; charset=utf-8' } });
  // 같은 언어의 원서 여럿 → zip 하나 (운영자 요청, 2026-12-24)
  const obj = d.zip ? await zipStream(env.FILES, d.zip, waitUntil) : await env.FILES.get(d.key);
  if (!obj) return new Response('파일을 찾을 수 없습니다.', { status: 404, headers: { 'content-type': 'text/plain; charset=utf-8' } });
  // 미얀마어 화면(/my/)에서 누른 단추는 주소 끝 ?l=my — 미얀마어 파일 이름(d.my)으로 (운영자 요청 2026-12-20)
  const name = new URL(request.url).searchParams.get('l') === 'my' && d.my || d.name;
  const ascii = (/[^\x20-\x7e]/.test(name) && name === d.my ? `${id}${(/\.\w+$/.exec(name) || [''])[0]}` : name).replace(/[^\x20-\x7e]/g, '_').replace(/"/g, '');
  return new Response(obj.body, {
    headers: {
      'content-type': obj.httpMetadata && obj.httpMetadata.contentType || (/^braille_/.test(kind) ? 'application/octet-stream' : kind === 'epub' ? 'application/epub+zip' : kind === 'hwp' ? (/\.hwpx$/i.test(d.key) ? 'application/hwp+zip' : 'application/x-hwp') : 'application/pdf'),
      'content-length': String(obj.size),
      'content-disposition': `attachment; filename="${ascii}"; filename*=UTF-8''${encodeURIComponent(name)}`,
      'cache-control': 'public, max-age=3600'
    }
  });
}
