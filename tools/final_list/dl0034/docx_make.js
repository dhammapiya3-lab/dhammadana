const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ShadingType,HeadingLevel,BorderStyle,AlignmentType,LevelFormat}=require('docx');
const D=JSON.parse(fs.readFileSync('/home/claude/w/docx_rows.json','utf8'));
const FONT={ascii:'Arial',hAnsi:'Arial',eastAsia:'Malgun Gothic',cs:'Arial'};
const bd={style:BorderStyle.SINGLE,size:4,color:'BBBBBB'};const borders={top:bd,bottom:bd,left:bd,right:bd};
const P=(t,o={})=>new Paragraph({spacing:{after:120},...o,children:[new TextRun({text:t,font:FONT,...(o.run||{})})]});
function cell(t,w,head){const lines=String(t??'').split('\n');
 return new TableCell({borders,width:{size:w,type:WidthType.DXA},margins:{top:50,bottom:50,left:90,right:90},
  shading:head?{fill:'EFE6D8',type:ShadingType.CLEAR}:undefined,
  children:lines.map(l=>new Paragraph({children:[new TextRun({text:l,font:FONT,size:18,bold:!!head})]}))});}
function table(cols,widths,rows){const total=widths.reduce((a,b)=>a+b,0);
 return new Table({width:{size:total,type:WidthType.DXA},columnWidths:widths,
  rows:[new TableRow({tableHeader:true,children:cols.map((c,i)=>cell(c,widths[i],true))}),
   ...rows.map(r=>new TableRow({cantSplit:true,children:r.map((c,i)=>cell(c,widths[i],false))}))]});}
const H1=t=>new Paragraph({heading:HeadingLevel.HEADING_1,children:[new TextRun({text:t,font:FONT})]});
const H2=t=>new Paragraph({heading:HeadingLevel.HEADING_2,children:[new TextRun({text:t,font:FONT})]});
const B=t=>new Paragraph({numbering:{reference:'b',level:0},spacing:{after:80},children:[new TextRun({text:t,font:FONT})]});
const n2rows=D.r2.reduce((a,[g,v])=>a+v.length,0), n2spots=D.r2.reduce((a,[g,v])=>a+v.reduce((s,x)=>s+(x.n||0),0),0), n1=D.r1.reduce((a,[g,v])=>a+v.length,0);
const kids=[
 new Paragraph({heading:HeadingLevel.TITLE,children:[new TextRun({text:'『업과 윤회의 법칙』 최종 교정 목록',font:FONT})]}),
 P('2026년 12월 17일 · 담마삐야',{run:{color:'666666'}}),
 P(`이 책(DL-0034)의 교정을 하나로 모은 목록입니다. 1차 교정은 이미 사이트 본문에 고친 곳(${n1}곳)이고, 2차 교정은 아직 고치지 않은 제안(${n2rows}줄·${n2spots}곳)입니다. 2차는 운영자께서 확인해 주시는 것만 고칩니다. 쪽은 인쇄본 쪽 번호입니다(PDF 쪽 = 인쇄본 쪽 + 34).`),
 P('2차 표의 ‘결정’ 칸에 O(고침) / X(그대로) / 다른 꼴(직접 적음)을 적어 주시면 그대로 고칩니다.'),
 H2('묶음별 줄 수'),
 table(['회차','묶음','줄 수','곳 수'],[900,6060,1200,1200],[
  ...D.r2.map(([g,v])=>['2차',g,String(v.length),String(v.reduce((s,x)=>s+(x.n||0),0))]),
  ['2차 합계','',String(n2rows),String(n2spots)],
  ...D.r1.map(([g,v])=>['1차',g,String(v.length),String(v.length)]),
  ['1차 합계','',String(n1),String(n1)]]),
 H1('제1부 2차 교정 제안 — 결정 기다림'),
 P('2026-12-17까지 11회에 걸쳐 본문 1~686쪽(책 끝)을 읽고 출처를 대조해 찾은 곳입니다. 아직 아무것도 고치지 않았습니다. ‘곳’은 같은 고침이 책에 나오는 횟수입니다. 9번 번역 용어 줄(‘곳’이 —)은 원어마다 번역어를 정하는 일이라 곳 수를 세지 않았습니다 — 정해 주시면 고칠 곳을 찾아 셉니다.'),
];
for(const [g,v] of D.r2){kids.push(H2(g));
 kids.push(table(['쪽','지금 (인쇄본)','고칠 안','까닭·원어','곳','결정'],[1000,2350,2350,2460,500,700],
  v.map(x=>[x.pg,x.a,x.b,x.why,(x.n===''?'—':String(x.n)),''])));}
kids.push(H1('제2부 1차 교정 — 이미 고친 곳'));
kids.push(P('2026-11-18에 운영자 확인을 받아 사이트 본문에 고친 곳입니다(도구 tools/dl0034_fix.py, 목록 tools/dl0034_fixes.json).'));
for(const [g,v] of D.r1){kids.push(H2(g));
 kids.push(table(['쪽','고치기 전','고친 꼴'],[1200,4080,4080],v.map(x=>[x.pg,x.a,x.b])));}
kids.push(H1('검수 방법과 남은 일'));
for(const t of ['2차: 본문 1~686쪽을 11회에 나누어 모두 읽고, 경전 출처는 원전과 대조했습니다. 새 줄을 더할 때마다 앞 줄과 같은 자리에 걸리는지 검사했습니다(tools/final_list/dl0034/chk.py).',
 '‘지금 (인쇄본)’ 칸에 ‘[같은 꼴 여러 곳 — 첫 곳의 앞뒤 글]’이라 적힌 줄은 같은 모양이 여러 곳에 있어 첫 곳의 앞뒤 글을 보여 드린 것입니다.',
 '그림으로 넣은 표·그림 안의 글자는 아직 검토하지 못했습니다.',
 '결정해 주시면 정한 것만 사이트 본문에 고치고, 고친 글자 말고는 원본과 같은지 대조한 뒤, 고칠 곳이 0이 될 때까지 다시 검토합니다.']) kids.push(B(t));
const doc=new Document({
 styles:{default:{document:{run:{font:FONT,size:21}}},
  paragraphStyles:[
   {id:'Title',name:'Title',basedOn:'Normal',run:{font:FONT,size:36,bold:true},paragraph:{spacing:{before:0,after:120},keepNext:true}},
   {id:'Heading1',name:'Heading 1',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:FONT,size:30,bold:true,color:'6B3A1E'},paragraph:{spacing:{before:360,after:160},keepNext:true,outlineLevel:0}},
   {id:'Heading2',name:'Heading 2',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:FONT,size:24,bold:true},paragraph:{spacing:{before:280,after:120},keepNext:true,outlineLevel:1}}]},
 numbering:{config:[{reference:'b',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:540,hanging:270}}}}]}]},
 sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},children:kids}]});
Packer.toBuffer(doc).then(b=>fs.writeFileSync('/home/claude/out/업과 윤회의 법칙_최종 교정 목록.docx',b));
