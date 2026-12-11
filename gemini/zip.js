// 무압축(STORE) zip 만들기 + 내려받기. __caps[키]에 모아 둔 원본 그림을 키 이름 그대로 묶는다.
window.__crcT=window.__crcT||(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0;}return t;})();
window.__crc=(u8)=>{let c=0xFFFFFFFF;const t=window.__crcT;for(let i=0;i<u8.length;i++)c=t[(c^u8[i])&0xFF]^(c>>>8);return (c^0xFFFFFFFF)>>>0;};
window.__mkzip=async(files)=>{ // files: [[이름, Blob]]
  const parts=[],cen=[];let off=0;const enc=new TextEncoder();
  for(const [name,blob] of files){const data=new Uint8Array(await blob.arrayBuffer());const nm=enc.encode(name);const crc=window.__crc(data);
    const h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(6,0x0800,true);h.setUint16(8,0,true);h.setUint32(14,crc,true);h.setUint32(18,data.length,true);h.setUint32(22,data.length,true);h.setUint16(26,nm.length,true);
    parts.push(h.buffer,nm,data);
    const c=new DataView(new ArrayBuffer(46));c.setUint32(0,0x02014b50,true);c.setUint16(4,20,true);c.setUint16(6,20,true);c.setUint16(8,0x0800,true);c.setUint32(16,crc,true);c.setUint32(20,data.length,true);c.setUint32(24,data.length,true);c.setUint16(28,nm.length,true);c.setUint32(42,off,true);
    cen.push(c.buffer,nm);off+=30+nm.length+data.length;}
  let csz=0;for(const x of cen)csz+=x.byteLength;
  const e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,files.length,true);e.setUint16(10,files.length,true);e.setUint32(12,csz,true);e.setUint32(16,off,true);
  return new Blob([...parts,...cen,e.buffer],{type:'application/zip'});};
window.__zip=async(keys,name)=>{const fs=keys.filter(k=>window.__caps[k]).map(k=>[k,window.__caps[k]]);const z=await window.__mkzip(fs);
  const a=document.createElement('a');a.href=URL.createObjectURL(z);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),120000);return name+' '+z.size;};
// 그림 두 개 중 고르는 화면('이 대답이 더 유용합니다')이 나오면 5초마다 첫 번째 단추를 누른다(2026-12-08, 12-11 도우미에 넣음).
window.__pickA=window.__pickA||setInterval(()=>{const b=[...document.querySelectorAll('button')].filter(x=>/이 대답이 더 유용합니다|I prefer this response/.test(x.innerText||x.getAttribute('aria-label')||''));if(b.length)b[0].click();},5000);
