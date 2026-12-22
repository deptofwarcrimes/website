import { init, effect, surface, frame } from 'vgpu';
import shader from './shader.json';
const container = document.querySelector('.map-clip');
const canvas = document.createElement('canvas');
canvas.className = 'ocean-water'; canvas.setAttribute('aria-hidden','true');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
let gpu, running = false, visible = false, handle = 0;
function fallback(){ running=false; cancelAnimationFrame(handle); container.classList.remove('ocean-active'); canvas.remove(); try{gpu?.dispose()}catch{} gpu=null; }
async function start(){
 if (!navigator.gpu || reduce.matches || gpu) return;
 try {
  gpu = await init(); if(reduce.matches){ fallback(); return; }
  container.prepend(canvas);
  const target = surface(gpu, canvas, { dpr: 1 });
  const wave = effect(gpu, shader, {set:{time:0}});
  frame(gpu, f => f.pass(target, wave));
  container.classList.add('ocean-active'); running=true;
  function draw(now){ if(!running)return; if(visible && !document.hidden){wave.set({time:now/1000});frame(gpu,f=>f.pass(target,wave));}handle=requestAnimationFrame(draw); }
  handle=requestAnimationFrame(draw);
  gpu.gpu.lost.then(fallback).catch(fallback);
 } catch(e){ console.warn('Ocean effect unavailable; using standard map.',e); fallback(); }
}
new IntersectionObserver(entries=>{visible=entries[0].isIntersecting; if(visible)start();}).observe(container);
reduce.addEventListener('change',()=>{if(reduce.matches)fallback();else if(visible)start();});
