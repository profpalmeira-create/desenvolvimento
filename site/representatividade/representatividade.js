/* Representatividade regional: eleitos, votos, abstencao e emendas por Regiao Funcional. Dados em dados/, gerados por coleta/representatividade/. */
(()=>{
const DD={},RR={},st={cargo:'estadual',ano:2026,met:'ret',med:'p',serie:'RF6',mand:'2023 a 2026',cid:'4301602',base:'',q:'',rf:'',ord:'aptos26',dir:-1};
const desenha=(n,f)=>{RR[n]=f};
const dash={colors:['var(--c1)','var(--c2)'],data:(i)=>DD[i]||{status:'loading',data:[]},draw(n,f){if(f)RR[n]=f;document.querySelectorAll('[data-draw="'+n+'"]').forEach(e=>RR[n](e))}};
const nf=(d)=>new Intl.NumberFormat('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const F={i:(v)=>nf(0).format(v),p:(v)=>nf(1).format(v)+'%',s:(v)=>(v>0?'+':'')+nf(1).format(v)};
const C=(i)=>dash.colors[i];
const mix=(c,p)=>`color-mix(in srgb, ${c} ${p}%, var(--papel))`;
const COL=()=>[C(0),mix(C(0),40),C(1),mix(C(1),40)];
const mk=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const falha=(el,g)=>{if(g.every(x=>x.status==='ok'))return false;el.replaceChildren(...(g.some(x=>x.status==='error')?[mk('p','sub','Não foi possível carregar estes dados.')]:[]));return true};
const dica=(el)=>{const t=mk('div','tip');t.hidden=true;el.append(t);return{
 on(ev,ls){t.replaceChildren(...ls.map((l,i)=>{const d=mk('div','',l);if(!i)d.style.fontWeight=600;return d}));t.hidden=false;const b=el.getBoundingClientRect();
  let x=ev.clientX-b.left+12,y=ev.clientY-b.top+12;x=Math.max(0,Math.min(x,b.width-t.offsetWidth));if(y+t.offsetHeight>b.height)y=Math.max(0,ev.clientY-b.top-t.offsetHeight-12);t.style.left=x+'px';t.style.top=y+'px'},
 off(){t.hidden=true}}};

const outro=()=>st.ano-4;
desenha('kpi',(el)=>{const g=dash.data('resumo'),y=el.dataset.outro?outro():st.ano,id=st.cargo+'-'+y,r=g.data.find(x=>x.id===id),k=el.dataset.k==='propria'?'propria_'+st.med:el.dataset.k;
 if(g.status!=='ok'){el.textContent='—';return}
 if(!r){el.textContent='fora da série';return}
 const s=mk('span','',nf(+el.dataset.dec).format(r[k]));el.replaceChildren(s,el.dataset.suf||'')});
desenha('ano',(el)=>{el.textContent=st.ano});
desenha('outro',(el)=>{el.textContent=outro()});
desenha('cargo',(el)=>{el.textContent=st.cargo==='federal'?'federais':'estaduais'});
const sel=(g)=>g.data.filter(r=>r.cargo===st.cargo&&+r.ano===st.ano);

document.querySelectorAll('#cadeiras .leg i').forEach((i,n)=>{i.style.background=COL()[n]});
desenha('cadeiras',(el)=>{const g=dash.data('regioes');if(falha(el,[g]))return;const rs=sel(g),mx=1.04*Math.max(...rs.flatMap(r=>[r.eleitos,r.vagas_pop]));el.replaceChildren();const tp=dica(el);
 rs.forEach(r=>{const w=mk('div','ms-prop'),a=mk('div'),b=mk('div'),t=mk('div','ms-tr'),i=mk('i'),j=mk('i','b2'),u=mk('u');a.append(mk('b','',r.rf),' ',mk('em','',r.polo));
  i.style.width=100*r.eleitos_conc/mx+'%';i.style.background=COL()[0];j.style.left=100*r.eleitos_conc/mx+'%';j.style.width=100*(r.eleitos-r.eleitos_conc)/mx+'%';j.style.background=COL()[1];u.style.left=100*r.vagas_pop/mx+'%';t.append(i,j,u);
  b.append(t,mk('div','ms-pn',F.i(r.eleitos)+(r.eleitos===1?' eleito':' eleitos')+' ('+F.i(r.eleitos_conc)+' com voto concentrado); pela população, '+nf(1).format(r.vagas_pop)));
  w.onpointermove=w.onpointerdown=(e)=>tp.on(e,[r.rf+', '+r.polo,'Eleitos: '+F.i(r.eleitos),'Com voto concentrado: '+F.i(r.eleitos_conc),'Cadeiras pela população: '+nf(1).format(r.vagas_pop)+' (diferença '+F.s(r.dif)+')','População: '+F.i(r.pop),'Abstenção: '+F.p(r.abst_pct)]);w.onpointerleave=tp.off;w.append(a,b);el.append(w)})});

const linhas=(el,series,dec,zero)=>{const N='http://www.w3.org/2000/svg',mkS=(t,a,x)=>{const e=document.createElementNS(N,t);for(const k in a)e.setAttribute(k,a[k]);if(x!=null)e.textContent=x;return e};
 const W=Math.max(240,el.clientWidth),H=220,m={l:14,r:14,t:26,b:24},xs=series[0].pts.map(p=>p[0]),all=series.flatMap(q=>q.pts.map(p=>p[1]));let lo=zero?0:Math.min(...all),hi=Math.max(...all);if(!zero)lo-=(hi-lo)*.15;if(hi===lo)hi=lo+1;
 const X=(i)=>m.l+12+i*(W-m.l-m.r-24)/(xs.length-1),Y=(v)=>H-m.b-(v-lo)/(hi-lo)*(H-m.t-m.b);el.replaceChildren();const v=mkS('svg',{viewBox:`0 0 ${W} ${H}`,height:H,role:'img','aria-label':series.map(q=>q.nome+': '+q.pts.map(p=>p[0]+', '+nf(dec).format(p[1])).join('; ')).join('. ')});
 v.append(mkS('line',{x1:m.l,x2:W-m.r,y1:H-m.b,y2:H-m.b,style:'stroke:var(--linha)'}));xs.forEach((x,i)=>v.append(mkS('text',{x:X(i),y:H-6,'text-anchor':'middle'},x)));
 series.forEach(q=>{v.append(mkS('path',{d:'M'+q.pts.map((p,i)=>X(i)+','+Y(p[1])).join('L'),style:`fill:none;stroke:${q.cor};stroke-width:${q.f?2.5:2};${q.tr?'stroke-dasharray:5 4':''}`}))});
 series.forEach(q=>q.pts.forEach((p,i)=>{if(!q.tr)v.append(mkS('circle',{cx:X(i),cy:Y(p[1]),r:q.f?4:3,style:`fill:${q.cor}`}));if(q.f)v.append(mkS('text',{x:X(i),y:Y(p[1])-9,'text-anchor':'middle',class:'v'},nf(dec).format(p[1])))}));
 el.append(v);const lg=mk('div','leg');series.forEach(q=>{const x=mk('span'),k=mk('i');k.style.background=q.cor;x.append(k,q.nome);lg.append(x)});el.append(lg);
 const tp=dica(el);v.onpointermove=v.onpointerdown=(e)=>{const b=v.getBoundingClientRect(),i=Math.max(0,Math.min(xs.length-1,Math.round((e.clientX-b.left-m.l-12)/((W-m.l-m.r-24)/(xs.length-1)))));tp.on(e,[String(xs[i]),...series.map(q=>q.nome+': '+nf(q.d??dec).format(q.pts[i][1]))])};v.onpointerleave=tp.off};
const serie=(g,k)=>g.data.filter(r=>r.cargo===st.cargo&&(!r.rf||r.rf===st.serie)).sort((a,b)=>a.ano-b.ano).map(r=>[+r.ano,r[k]]);
const cinza='var(--c0)';
desenha('s1',(el)=>{const g=dash.data('regioes');if(falha(el,[g]))return;linhas(el,[{nome:'Pela população',pts:serie(g,'vagas_pop'),cor:cinza,tr:1,d:1},{nome:'Com voto concentrado',pts:serie(g,'eleitos_conc'),cor:C(1)},{nome:'Eleitos',pts:serie(g,'eleitos'),cor:C(0),f:1}],0,true)});
desenha('s2',(el)=>{const g=dash.data('regioes'),e=dash.data('resumo');if(falha(el,[g,e]))return;const k='propria_'+st.med;linhas(el,[{nome:'Estado',pts:serie(e,k),cor:cinza},{nome:st.serie,pts:serie(g,k),cor:C(0),f:1}],1,true)});
desenha('s3',(el)=>{const g=dash.data('regioes'),e=dash.data('resumo');if(falha(el,[g,e]))return;linhas(el,[{nome:'Estado',pts:serie(e,'abst_pct'),cor:cinza},{nome:st.serie,pts:serie(g,'abst_pct'),cor:C(0),f:1}],1,true)});

const FX={ret:[20,40,60,80],abst:[12,16,20,24]};
desenha('mapa',(el)=>{const g=dash.data('malha'),m=dash.data('municipios');if(falha(el,[g,m]))return;
 const y=String(st.ano).slice(2),kr=st.med+'_'+st.cargo[0]+y,ka='abst'+y,k=st.met==='ret'?kr:ka,cut=FX[st.met],by=new Map(m.data.map(r=>[String(r.ibge),r]));
 const cor=(v)=>v==null?'transparent':mix(C(st.met==='ret'?0:1),[12,32,52,75,100][cut.filter(c=>v>=c).length]);
 const N='http://www.w3.org/2000/svg',s=document.createElementNS(N,'svg');s.setAttribute('viewBox','-4 -4 1008 980');s.setAttribute('role','img');s.setAttribute('aria-label',(st.met==='ret'?'Mapa dos votos em candidatos da própria região':'Mapa da abstenção')+' por município em '+st.ano+'. Os valores estão na tabela dos 497 municípios.');
 el.replaceChildren(s);const tp=dica(el);
 g.data.filter(p=>p.tipo==='municipio').forEach(p=>{const r=by.get(String(p.cod));if(!r)return;const e=document.createElementNS(N,'path');e.setAttribute('d',p.d);e.style.fill=cor(r[k]);
  e.onpointermove=e.onpointerdown=(ev)=>{s.querySelectorAll('.on').forEach(o=>o.classList.remove('on'));e.classList.add('on');tp.on(ev,[r.municipio,r.rf+', COREDE '+r.corede,...(r[kr]==null?['Sem dados neste ano']:['Voto na própria região: '+F.p(r[kr]),'Abstenção: '+F.p(r[ka])])])};
  e.onpointerleave=()=>{e.classList.remove('on');tp.off()};s.append(e)});
 g.data.filter(p=>p.tipo==='rf').forEach(p=>{const e=document.createElementNS(N,'path');e.setAttribute('d',p.d);e.setAttribute('class','lim');s.append(e)});
 g.data.filter(p=>p.tipo==='rf').forEach(p=>{const t=document.createElementNS(N,'text');t.setAttribute('x',p.x);t.setAttribute('y',p.y);t.textContent=p.cod;s.append(t)});
 const lg=mk('div','leg');['menos de '+cut[0]+'%',cut[0]+' a '+cut[1]+'%',cut[1]+' a '+cut[2]+'%',cut[2]+' a '+cut[3]+'%',cut[3]+'% ou mais'].forEach((t,i)=>{const x=mk('span'),q=mk('i');q.style.background=cor(i?cut[i-1]:-1);x.append(q,t);lg.append(x)});el.append(lg)});

desenha('eleitos',(el)=>{const g=dash.data('eleitos');if(falha(el,[g]))return;const rs=sel(g).filter(r=>!st.base||r.rf===st.base).sort((a,b)=>b.total-a.total);
 if(!rs.length){el.replaceChildren(mk('p','sub','Nenhum eleito com essa região principal neste cargo e ano.'));return}
 el.replaceChildren(...rs.map(r=>{const w=mk('div','ms-row'),t=mk('div','ms-rt'),a=mk('div'),v=mk('div','ms-rn');a.append(mk('b','',r.nome),' ',mk('em','',r.municipio));
  v.append(mk('b','',F.p(r.pct)+' na '+r.rf),document.createElement('br'),mk('em','',(r.voto==='espalhado'?'votação espalhada, ':'')+F.i(r.total)+' votos'));t.append(a,v);
  const b=mk('div','ms-bar'),i=mk('i');i.style.width=r.pct+'%';i.style.background=r.voto==='espalhado'?COL()[1]:C(0);b.append(i);w.append(t,b);return w}))});

desenha('fluxo',(el)=>{const g=dash.data('fluxo');if(g.status!=='ok')return el.replaceChildren();
 el.replaceChildren(...sel(g).filter(r=>r.medida===st.med).map(r=>{const tr=mk('tr');tr.dataset.key=r.id;tr.append(mk('td','',r.rf));[1,2,3,4,5,6,7,8,9].map(i=>'rf'+i).concat('sem').forEach(k=>{const td=mk('td','h',nf(1).format(r[k]));td.style.background=mix(C(k==='sem'?1:0),Math.min(45,r[k]*.5));if(k===r.rf.toLowerCase())td.style.fontWeight=700;td.hidden=k==='sem'&&st.med==='p';tr.append(td)});return tr}))});
const lim=(s)=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),P0=(v)=>v==null?'sem dado':F.p(v);
const YS=['06','10','14','18','22','26'],cy=()=>YS.map(y=>[st.med+'_'+st.cargo[0]+y,'20'+y,P0,'r']);
const tabela=(src,key,cols,rs,ord)=>{const t=mk('table','ms-t'),h=mk('tr'),b=mk('tbody'),H=mk('thead');
 cols.forEach(([k,n,,c])=>{const th=mk('th',c||'',ord?null:n);th.scope='col';if(ord){const q=mk('button','ord',n);q.type='button';th.setAttribute('aria-sort',st.ord===k?(st.dir>0?'ascending':'descending'):'none');q.onclick=()=>{st.dir=st.ord===k?-st.dir:(c?-1:1);st.ord=k;dash.draw('tmun');[...document.querySelectorAll('.ord')].find(x=>x.textContent===n)?.focus()};th.append(q)}h.append(th)});
 rs.forEach(r=>{const tr=mk('tr');tr.dataset.key=r[key];cols.forEach(([k,,f,c])=>tr.append(mk('td',c||'',f?f(r[k]):r[k])));b.append(tr)});H.append(h);t.append(H,b);return t};
desenha('tcor',(el)=>{const g=dash.data('coredes');if(falha(el,[g]))return;const e='el_'+st.cargo[0]+String(st.ano).slice(2);
 el.replaceChildren(tabela('coredes','corede',[['corede','COREDE'],['rf','Região'],['pop','População 2022',F.i,'r'],...cy(),[e,'Eleitos '+st.ano,F.i,'r']],[...g.data].sort((a,b)=>a.rf.localeCompare(b.rf)||b.pop-a.pop)))});
desenha('tmun',(el)=>{const g=dash.data('municipios');if(falha(el,[g]))return;const cs=[['municipio','Município'],['corede','COREDE'],['rf','Região'],['aptos26','Eleitores 2026',F.i,'r'],['abst26','Abstenção 2026',P0,'r'],...cy()];if(!cs.some(c=>c[0]===st.ord)){st.ord='aptos26';st.dir=-1}
 const rs=g.data.filter(r=>(!st.rf||r.rf===st.rf)&&lim(r.municipio).includes(lim(st.q))).sort((a,b)=>{const x=a[st.ord],y=b[st.ord];return typeof x==='string'?st.dir*x.localeCompare(y,'pt-BR'):st.dir*((x??-1)-(y??-1))});el.replaceChildren(tabela('municipios','ibge',cs,rs,true))});
const barras=(el,rs,rot,val,ref,txt,dic)=>{const mx=1.05*Math.max(ref||0,...rs.map(val));el.replaceChildren();const tp=dica(el);rs.forEach(r=>{const w=mk('div','ms-row'),t=mk('div','ms-rt'),a=mk('div');const [x,y]=rot(r);a.append(mk('b','',x),' ',mk('em','',y));t.append(a,mk('b','ms-rn',txt(val(r))));
 const b=mk('div','ms-tr'),i=mk('i');b.style.marginTop='5px';b.style.height='10px';i.style.width=100*val(r)/mx+'%';i.style.background=C(0);b.append(i);if(ref){const u=mk('u');u.style.left=100*ref/mx+'%';b.append(u)}w.append(t,b);w.onpointermove=w.onpointerdown=(e)=>tp.on(e,dic(r));w.onpointerleave=tp.off;el.append(w)})};
const R$=(v)=>'R$ '+F.i(v),mand=(g)=>g.data.filter(r=>r.mandato===st.mand),nota=(el,t)=>el.append(mk('p','ms-pn',t));
const dE=(r)=>[r.rf+', '+r.polo,'Recebido: '+R$(r.por_hab)+' por habitante','Esperado pelo porte: '+R$(r.esperado_hab),'Índice: '+F.i(r.indice),'Total: R$ '+nf(1).format(r.recebido/1e6)+' milhões'];
desenha('em1',(el)=>{const g=dash.data('emendas');if(falha(el,[g]))return;const rs=mand(g);if(!rs.length)return;barras(el,rs,r=>[r.rf,r.polo],r=>r.por_hab,rs[0].rs_hab,F.i,dE);nota(el,'Traço: média do estado, '+R$(rs[0].rs_hab)+'.')});
desenha('em2',(el)=>{const g=dash.data('emendas');if(falha(el,[g]))return;barras(el,mand(g),r=>[r.rf,r.polo],r=>r.indice,100,F.i,dE);nota(el,'Traço: 100, o esperado para o porte dos municípios.')});
desenha('em3',(el)=>{const g=dash.data('faixas');if(falha(el,[g]))return;barras(el,mand(g),r=>[r.faixa,'habitantes'],r=>r.por_hab,0,F.i,r=>[r.faixa+' habitantes',F.i(r.municipios)+' municípios','Média: '+R$(r.por_hab)+' por habitante'])});
desenha('cids',(el)=>{const g=dash.data('perfil');el.replaceChildren(...[...g.data].sort((a,b)=>a.municipio.localeCompare(b.municipio,'pt-BR')).map(r=>new Option(r.municipio,r.ibge)));el.value=st.cid;el.onchange=()=>{st.cid=el.value;['cid','ficha','grupo'].forEach(n=>dash.draw(n))}});
const eu=(g)=>g.data.find(r=>String(r.ibge)===st.cid);
desenha('cid',(el)=>{const r=eu(dash.data('perfil'));el.textContent=r?r.municipio:'—'});
const MT=[['pib_pc','PIB por habitante, 2023',R$],['em_hab','Emendas por habitante, 2023 a 2026',R$],['abst26','Abstenção, 2026',F.p],['p_e26','Voto estadual na própria região, 2026',F.p],['p_f26','Voto federal na própria região, 2026',F.p]];
desenha('ficha',(el)=>{const g=dash.data('perfil');if(falha(el,[g]))return;const r=eu(g);if(!r)return;
 el.replaceChildren(...MT.map(([k,n,f])=>{const w=mk('div','ms-prop'),b=mk('div'),t=mk('div','ms-tr'),i=mk('i'),u=mk('u'),mx=1.05*Math.max(r[k],r['med_'+k]);i.style.width=100*r[k]/mx+'%';i.style.background=C(0);u.style.left=100*r['med_'+k]/mx+'%';t.append(i,u);b.append(t,mk('div','ms-pn',f(r[k])+'; mediana das parecidas, '+f(r['med_'+k])+'; '+F.i(r['pos_'+k])+'º de '+F.i(r.n_grupo)));w.append(mk('b','',n),b);return w}))});
desenha('grupo',(el)=>{const g=dash.data('perfil');if(falha(el,[g]))return;const r=eu(g);if(!r)return;const ids=new Set(String(r.parecidas).split(',').concat(st.cid)),t=tabela('perfil','ibge',[['municipio','Município'],['rf','Região'],['pop','População 2022',F.i,'r'],['pib_pc','PIB por habitante',R$,'r'],['em_hab','Emendas por habitante',R$,'r'],['abst26','Abstenção',F.p,'r'],['p_e26','Voto estadual',F.p,'r'],['p_f26','Voto federal',F.p,'r']],g.data.filter(x=>ids.has(String(x.ibge))).sort((a,b)=>b.pop-a.pop));
 t.querySelectorAll('tbody tr').forEach(x=>{if(x.dataset.key===st.cid)x.style.fontWeight=700});el.replaceChildren(t)});
desenha('legenda',(el)=>{const g=dash.data('regioes');if(falha(el,[g]))return;
 el.replaceChildren(...g.data.filter(r=>r.id.startsWith('estadual-2026')).map(r=>{const w=mk('div','ms-prop'),b=mk('div');const a=mk('div');a.append(mk('b','',r.rf),' ',mk('em','',r.polo));b.append(mk('div','',r.coredes),mk('em','',F.i(r.municipios)+' municípios, '+F.i(r.pop)+' habitantes em 2022'));w.append(a,b);return w}))});

const on=(q,ev,f)=>document.querySelectorAll(q).forEach(e=>e.addEventListener(ev,()=>f(e)));
on('.ms-b','click',(b)=>{st[b.name]=b.name==='ano'?+b.value:b.value;document.querySelectorAll('.ms-b').forEach(x=>{if(x.name===b.name)x.setAttribute('aria-pressed',x===b)});
 ['kpi','ano','outro','cargo','cadeiras','s1','s2','s3','mapa','eleitos','fluxo','tcor','tmun'].forEach(n=>dash.draw(n))});
on('#ms-metrica','change',(s)=>{st.met=s.value;dash.draw('mapa')});
on('#ms-med','change',(s)=>{st.med=s.value;document.querySelectorAll('#fluxo-sem').forEach(t=>{t.hidden=st.med==='p'});['kpi','s2','mapa','fluxo','tcor','tmun'].forEach(n=>dash.draw(n))});
on('#ms-serie','change',(s)=>{st.serie=s.value;['foco','lista','s1','s2','s3'].forEach(n=>dash.draw(n))});
on('#ms-mand','change',(s)=>{st.mand=s.value;['em1','em2','em3'].forEach(n=>dash.draw(n))});
on('#ms-base','change',(s)=>{st.base=s.value;dash.draw('eleitos')});
on('#ms-busca','input',(s)=>{st.q=s.value;dash.draw('tmun')});
on('#ms-rf','change',(s)=>{st.rf=s.value;dash.draw('tmun')});

const Fd=(v)=>nf(1).format(v),um=(n,s,p)=>F.i(n)+' '+(n===1?s:p);
desenha('foco',(el)=>{const r=dash.data('regioes').data.find(x=>x.rf===st.serie);el.textContent=r?r.rf+', '+r.coredes:'—'});
desenha('lista',(el)=>{const g=dash.data('regioes').data,E=dash.data('resumo').data,m=dash.data('emendas').data;if(!g.length||!E.length||!m.length)return;
 const v=(c,a)=>g.find(x=>x.id===c+'-'+a+'-'+st.serie),e=(c,a)=>E.find(x=>x.id===c+'-'+a),f=v('federal',2026),t=v('estadual',2026),a0=v('estadual',2006),k=m.find(x=>x.rf===st.serie&&x.mandato==='2023 a 2026'),dif=t.abst_pct-e('estadual',2026).abst_pct;
 const cmp=(x,y,d)=>x-y>d?'acima':y-x>d?'abaixo':'perto',L=[];
 L.push(['Em 2026, '+um(t.eleitos,'estadual','estaduais')+' e '+um(f.eleitos,'federal','federais')+' têm nela a região principal','Pela população, a proporção seria de '+Fd(t.vagas_pop)+' estaduais e '+Fd(f.vagas_pop)+' federais. A lei não reserva cadeiras por região.']);
 L.push([(f.eleitos_conc?um(f.eleitos_conc,'federal tirou','federais tiraram'):'Nenhum federal tirou')+' da região mais da metade dos seus votos','Entre os estaduais, foram '+F.i(t.eleitos_conc)+'. Quem soma votos em várias regiões aparece como votação espalhada.']);
 L.push(['A abstenção foi de '+F.p(a0.abst_pct)+' em 2006 a '+F.p(t.abst_pct)+' em 2026','No estado, foi de '+F.p(e('estadual',2006).abst_pct)+' a '+F.p(e('estadual',2026).abst_pct)+'. Em 2026, a região ficou '+(Math.abs(dif)<.05?'igual ao estado.':Fd(Math.abs(dif))+' pontos '+(dif>0?'acima':'abaixo')+' do estado.')]);
 L.push(['Prefeituras e fundos receberam '+R$(k.por_hab)+' em emendas por habitante, de 2023 a 2026','A média do estado foi '+R$(k.rs_hab)+'. Descontado o porte dos municípios, o índice da região é '+F.i(k.indice)+', '+(cmp(k.indice,100,3)==='perto'?'perto do':cmp(k.indice,100,3)+' do')+' esperado, que é 100.']);
 el.replaceChildren(...L.map(([b,s])=>{const l=mk('li');l.append(mk('b','',b),mk('span','',s));return l}))});
desenha('kp',(el)=>{const E=dash.data('resumo').data,a=E.find(x=>x.id==='estadual-2026'),b=E.find(x=>x.id==='estadual-2006'),f=E.find(x=>x.id==='federal-2026');if(!a)return;
 el.replaceChildren(...[['Municípios do estado, todos no painel',F.i(dash.data('municipios').data.length)],['Eleições, de 2006 a 2026',F.i(new Set(E.map(x=>x.ano)).size)],['Votos estaduais dados a candidatos da própria região, 2026',F.p(a.propria_p)],['O mesmo, para federal',F.p(f.propria_p)],['Abstenção no estado em 2026; era '+F.p(b.abst_pct)+' em 2006',F.p(a.abst_pct)]].map(([t,v])=>{const d=mk('div');d.append(mk('dt','',t),mk('dd','',v));return d}))});
(async()=>{const N=['resumo','regioes','fluxo','eleitos','municipios','coredes','malha','emendas','faixas','perfil'];
 await Promise.all(N.map(n=>fetch('dados/'+n+'.json?v=1').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{DD[n]={status:'ok',data:d}}).catch(()=>{DD[n]={status:'error',data:[]}})));
 Object.keys(RR).forEach(n=>dash.draw(n));
 let W=innerWidth,T;addEventListener('resize',()=>{clearTimeout(T);T=setTimeout(()=>{if(innerWidth!==W){W=innerWidth;['s1','s2','s3'].forEach(n=>dash.draw(n))}},150)})})();
})();
