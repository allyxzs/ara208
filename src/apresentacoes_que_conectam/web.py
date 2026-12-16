"""Página: gradiente roxo/rosa escuro, palco com slide herói e arco narrativo."""


def pagina_html():
    return """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 208 · Apresentações que Conectam</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#fdf4ff;
background:linear-gradient(150deg,#160a24 0%,#2a0a3a 45%,#3b0a2e 100%);min-height:100vh}
.wrap{max-width:1180px;margin:0 auto;padding:28px 22px 48px}
nav{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:24px}
.pill{border:1px solid rgba(240,171,252,.35);background:rgba(59,10,46,.5);backdrop-filter:blur(10px);
padding:8px 16px;border-radius:999px;font-size:13px;color:#f5d0fe}
.pill.on{background:linear-gradient(90deg,#a855f7,#ec4899);color:#fff;font-weight:800;border:0}
h1{font-size:clamp(34px,5vw,58px);margin:0 0 6px;letter-spacing:-.02em}
h1 span{background:linear-gradient(90deg,#c084fc,#ec4899);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:#e9d5ff;font-size:17px;max-width:660px;line-height:1.5;opacity:.9}
.palco{margin-top:26px;border-radius:28px;padding:10px;background:linear-gradient(135deg,rgba(168,85,247,.5),rgba(236,72,153,.5));
box-shadow:0 30px 70px rgba(236,72,153,.25)}
.slide{border-radius:20px;background:radial-gradient(700px 380px at 80% 0%,rgba(236,72,153,.35),transparent 60%),
linear-gradient(160deg,#241033,#160a24);padding:38px 42px;min-height:300px;display:flex;flex-direction:column;justify-content:center}
.slide .tipo{font-size:13px;letter-spacing:.18em;text-transform:uppercase;color:#f0abfc;font-weight:700}
.slide h2{font-size:clamp(30px,4.5vw,52px);margin:10px 0;line-height:1.1}
.slide p{color:#e9d5ff;font-size:17px;max-width:620px;line-height:1.55}
.setas{display:flex;gap:10px;align-items:center;margin-top:14px}
button{background:linear-gradient(90deg,#a855f7,#ec4899);color:#fff;border:0;border-radius:999px;
padding:12px 24px;font-weight:800;font-size:15px;cursor:pointer}
button.ghost{background:transparent;color:#f5d0fe;border:1px solid rgba(240,171,252,.45)}
.pontos{display:flex;gap:8px;margin-left:auto}.pontos i{width:11px;height:11px;border-radius:50%;
background:rgba(240,171,252,.3)}.pontos i.on{background:#ec4899;box-shadow:0 0 12px #ec4899}
.grade{display:grid;grid-template-columns:1.5fr 1fr;gap:18px;margin-top:18px}
@media(max-width:880px){.grade{grid-template-columns:1fr}}
.card{background:rgba(36,16,51,.62);border:1px solid rgba(240,171,252,.22);border-radius:24px;
padding:20px;backdrop-filter:blur(12px)}
h3{margin:0 0 14px;font-size:14px;color:#f0abfc;text-transform:uppercase;letter-spacing:.12em}
.numeros{display:flex;gap:26px;flex-wrap:wrap}
.numero b{font-size:52px;line-height:1;display:block;background:linear-gradient(90deg,#c084fc,#f472b6);
-webkit-background-clip:text;background-clip:text;color:transparent}
.numero span{color:#e9d5ff;font-size:13px}
ul{margin:6px 0 0;padding-left:18px;color:#fae8ff;font-size:14px;line-height:1.55}
footer{color:#c084fc;font-size:13px;margin-top:30px;opacity:.85}
</style></head><body><div class="wrap">
<nav><span class="pill on">ARA 208</span><span class="pill">História · Slides · Presença</span><span class="pill">Local · 127.0.0.1:2080</span><span class="pill">Sem nuvem</span></nav>
<h1>Apresentações que <span>Conectam</span></h1>
<p class="sub">História, slides e presença para apresentar: gancho, problema, história, dados, solução e chamada — no ritmo certo para o seu tempo de palco.</p>
<section class="palco"><div class="slide">
<div class="tipo" id="tipo">Carregando…</div><h2 id="titulo">—</h2><p id="detalhe"></p>
<div class="setas"><button class="ghost" onclick="mover(-1)">← Anterior</button>
<button onclick="mover(1)">Próximo →</button><div class="pontos" id="pontos"></div></div>
</div></section>
<div class="grade">
<div class="card"><h3>Arco narrativo</h3>
<svg viewBox="0 0 640 190" width="100%" id="arco"></svg>
<div class="numeros" style="margin-top:8px">
<div class="numero"><b id="nota">–</b><span>pontuação /100</span></div>
<div class="numero"><b id="tempo">–</b><span>min de fala</span></div>
<div class="numero"><b id="slides">–</b><span>slides</span></div>
</div></div>
<div class="card"><h3>Alertas &amp; sugestões</h3><ul id="lista"></ul>
<div style="margin-top:16px"><button class="ghost" onclick="demo()">Recarregar demo</button></div></div>
</div>
<footer>ARA 208 roda só na sua máquina. Seu roteiro não sai daqui.</footer>
</div>
<script>
const $=id=>document.getElementById(id);
let slides=[], atual=0;
const rotulos={gancho:'Gancho',problema:'Problema',historia:'História',dados:'Dados',solucao:'Solução',chamada:'Chamada'};
const tensao={gancho:.55,problema:.8,historia:.95,dados:.65,solucao:.85,chamada:1};
function pintarSlide(){const s=slides[atual];if(!s)return;
 $('tipo').textContent=(rotulos[s.tipo]||s.tipo)+' · slide '+(atual+1)+' de '+slides.length;
 $('titulo').textContent=s.titulo;
 $('detalhe').textContent=s.palavras+' palavras no slide · '+s.roteiroPalavras+' de roteiro'+(s.visual?' · com elemento visual':' · sem visual');
 $('pontos').innerHTML=slides.map((_,i)=>'<i class="'+(i===atual?'on':'')+'"></i>').join('');}
function mover(d){atual=Math.max(0,Math.min(slides.length-1,atual+d));pintarSlide();}
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')mover(1);if(e.key==='ArrowLeft')mover(-1);});
async function demo(){const r=await fetch('/api/demo');const j=await r.json();const a=j.analise;
 slides=a.slides;atual=0;pintarSlide();
 $('nota').textContent=a.pontuacao;$('tempo').textContent=a.tempoFalaMin;$('slides').textContent=a.totalSlides;
 const pts=slides.map((s,i)=>[60+i*104,160-(tensao[s.tipo]||.4)*130]);
 $('arco').innerHTML='<polyline points="'+pts.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="#ec4899" stroke-width="4" stroke-linecap="round"/>'+
  pts.map((p,i)=>'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="11" fill="#c084fc"/><text x="'+p[0]+'" y="186" text-anchor="middle" font-size="13" fill="#f5d0fe">'+(rotulos[slides[i].tipo]||slides[i].tipo)+'</text>').join('');
 $('lista').innerHTML=a.alertas.concat(a.sugestoes).map(x=>'<li>'+x+'</li>').join('');}
demo();
</script></body></html>"""
