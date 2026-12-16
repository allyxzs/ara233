"""Página do ARA 233: marrom/preto com lima, banco de horas em destaque."""
PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 233 · Economia Solidária</title>
<style>
:root{--fundo:#120c07;--vidro:rgba(58,38,22,.55);--borda:rgba(182,240,156,.22);
--texto:#f6ecdb;--suave:#c9b394;--lima:#b6f09c;--terra:#e08a5a}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 85% -10%,#3d2812,transparent),var(--fundo)}
header{display:flex;justify-content:space-between;align-items:center;padding:22px 34px}
.marca{font-weight:800;letter-spacing:.04em}.marca b{color:var(--lima)}
nav{display:flex;gap:8px}nav span{padding:7px 16px;border:1px solid var(--borda);
border-radius:999px;color:var(--suave);font-size:14px}nav span.ativo{background:var(--lima);color:#1c2b12;font-weight:700}
main{max-width:1180px;margin:0 auto;padding:8px 34px 48px}
.heroi{display:grid;grid-template-columns:1.2fr .8fr;gap:22px}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:26px;
padding:26px;backdrop-filter:blur(10px);box-shadow:0 18px 50px rgba(0,0,0,.45)}
.rotulo{text-transform:uppercase;letter-spacing:.18em;font-size:12px;color:var(--suave)}
.numero{font-size:92px;font-weight:800;line-height:1;color:var(--lima)}
.numero small{font-size:34px;color:var(--suave)}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin-top:22px}
.saldo{font-size:44px;font-weight:800}.pos{color:var(--lima)}.neg{color:var(--terra)}
.barra{height:10px;border-radius:99px;background:rgba(255,255,255,.08);overflow:hidden;margin-top:10px}
.barra i{display:block;height:100%;background:linear-gradient(90deg,#7bc950,var(--lima));border-radius:99px}
.troca{display:flex;align-items:center;gap:14px;padding:14px 0;border-bottom:1px dashed rgba(246,236,219,.16)}
.troca .seta{color:var(--lima);font-size:24px}.troca b{font-size:18px}
.pilula{margin-left:auto;background:rgba(182,240,156,.14);color:var(--lima);
padding:5px 13px;border-radius:999px;font-weight:700}
textarea{width:100%;min-height:130px;background:rgba(0,0,0,.35);color:var(--texto);
border:1px solid var(--borda);border-radius:16px;padding:14px;font-family:monospace}
button{background:var(--lima);color:#1c2b12;border:0;border-radius:999px;
padding:12px 26px;font-weight:800;cursor:pointer;margin-top:12px}
h2{margin:34px 0 14px;font-size:26px}.nota{color:var(--suave);font-size:14px}
@media(max-width:760px){.heroi{grid-template-columns:1fr}.numero{font-size:64px}}
</style></head><body>
<header><div class="marca">ARA <b>233</b> · Economia Solidária</div>
<nav><span class="ativo">Banco de horas</span><span>Trocas</span><span>Consumo coletivo</span></nav></header>
<main>
<section class="heroi">
<div class="cartao"><div class="rotulo">Horas movimentadas na rede</div>
<div class="numero" id="horas">–<small>h</small></div>
<p class="nota" id="comunidade">Carregando a simulação local…</p></div>
<div class="cartao"><div class="rotulo">Trocas pareadas</div>
<div class="numero" id="pares" style="color:var(--terra)">–</div>
<p class="nota">Quem oferece o que outro precisa, sem dinheiro no meio.</p></div>
</section>
<h2>Banco de horas</h2><section class="grade" id="saldos"></section>
<h2>Trocas pareadas</h2><section class="cartao" id="trocas"></section>
<h2>Analisar a sua rede</h2>
<section class="cartao"><p class="nota">Cole o JSON da comunidade (membros, banco_tempo,
compras_coletivas). Tudo é calculado aqui, em 127.0.0.1 — nada sai da máquina.</p>
<textarea id="entrada" spellcheck="false"></textarea>
<button onclick="analisar()">Parear trocas e fechar saldos</button>
<pre id="saida" class="nota"></pre></section>
</main>
<script>
function render(r){
 document.getElementById('horas').innerHTML=r.horas_movimentadas+'<small>h</small>';
 document.getElementById('pares').textContent=r.trocas_pareadas.length;
 document.getElementById('comunidade').textContent=r.comunidade+' · '+r.membros+' membros · referência '+r.data_referencia;
 const maior=Math.max(...r.banco_tempo.map(s=>Math.abs(s.saldo)),1);
 document.getElementById('saldos').innerHTML=r.banco_tempo.map(s=>
  '<div class="cartao"><div class="rotulo">'+s.membro+'</div>'+
  '<div class="saldo '+(s.saldo>=0?'pos':'neg')+'">'+(s.saldo>0?'+':'')+s.saldo+'h</div>'+
  '<div class="nota">deu '+s.deu+'h · recebeu '+s.recebeu+'h</div>'+
  '<div class="barra"><i style="width:'+Math.abs(s.saldo)/maior*100+'%"></i></div></div>').join('');
 document.getElementById('trocas').innerHTML=r.trocas_pareadas.map(p=>
  '<div class="troca"><b>'+p.de+'</b><span class="seta">→</span><b>'+p.para+'</b>'+
  '<span>'+p.item+'</span><span class="pilula">'+p.horas+'h</span></div>').join('')
  +(r.necessidades_sem_par.length?'<p class="nota">Sem par ainda: '+
    r.necessidades_sem_par.map(n=>n.quem+' ('+n.item+')').join(', ')+'</p>':'');
}
fetch('/api/demo').then(r=>r.json()).then(render);
async function analisar(){
 const saida=document.getElementById('saida');
 try{
  const corpo=JSON.parse(document.getElementById('entrada').value);
  const resp=await fetch('/api/analisar',{method:'POST',
   headers:{'content-type':'application/json'},body:JSON.stringify(corpo)});
  const dados=await resp.json();
  if(!resp.ok) throw new Error(dados.erro||'erro');
  render(dados); saida.textContent='Pronto — saldos e trocas atualizados acima.';
 }catch(e){ saida.textContent='Não deu: '+e.message; }
}
</script></body></html>
"""
