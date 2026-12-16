(function(){
var d=document,g=d.getElementById('guide');
d.querySelectorAll('[data-open="guide"]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();if(g&&g.showModal)g.showModal();else if(g)g.setAttribute('open','')})});
if(g){g.querySelector('.gx').addEventListener('click',function(){g.close?g.close():g.removeAttribute('open')});
g.addEventListener('click',function(e){if(e.target===g&&g.close)g.close()});
g.querySelectorAll('input[type=range]').forEach(function(r){var o=d.getElementById(r.dataset.out);var f=function(){o.textContent=r.name==='lon'?Number(r.value).toLocaleString('sv-SE')+' kr':r.value};r.addEventListener('input',f)});
d.getElementById('gform').addEventListener('submit',function(e){e.preventDefault();window.open(window.GUIDE_LINK,'_blank','noopener');if(g.close)g.close()})}
var bg=d.querySelector('.burger'),nv=d.querySelector('.nav');
if(bg)bg.addEventListener('click',function(){var o=nv.classList.toggle('open');bg.setAttribute('aria-expanded',o)});
d.querySelectorAll('.ddb').forEach(function(b){b.addEventListener('click',function(){var o=b.parentNode.classList.toggle('open');b.setAttribute('aria-expanded',o)})});
})();
