(function(){
  var q=document.getElementById('q'),fm=document.getElementById('fm'),fs=document.getElementById('fs'),fl=document.getElementById('fl');
  function lvl(t){return !fl||!fl.value||(' '+(t.dataset.levels||'')+' ').indexOf(' '+fl.value+' ')>-1}
  var tiles=[].slice.call(document.querySelectorAll('#grid .tile'));
  if(q){
    var p=new URLSearchParams(location.search);
    if(p.get('q'))q.value=p.get('q'); if(p.get('mixer'))fm.value=p.get('mixer'); if(p.get('source'))fs.value=p.get('source'); if(fl&&p.get('level'))fl.value=p.get('level');
    var chips=[].slice.call(document.querySelectorAll('[data-mixer-chip]'));
    function apply(){
      var terms=q.value.toLowerCase().replace(/m32/g,'x32').replace(/x air|xair/g,'xr18').split(/\s+/).filter(Boolean),n=0;
      tiles.forEach(function(t){
        var hay=t.dataset.text+' '+t.dataset.mixer+' '+t.dataset.source.replace('-',' ');
        var ok=lvl(t)&&(!fm.value||t.dataset.mixer===fm.value)&&(!fs.value||t.dataset.source===fs.value)&&terms.every(function(w){return hay.indexOf(w)>-1||(w==='vocals'&&hay.indexOf('vocal')>-1)});
        t.hidden=!ok; if(ok)n++;
      });
      document.getElementById('count').textContent=n+' card'+(n===1?'':'s');
      document.getElementById('empty').hidden=n>0;
      chips.forEach(function(c){c.classList.toggle('on',c.dataset.mixerChip===fm.value)});
      var u=new URLSearchParams(); if(q.value)u.set('q',q.value); if(fm.value)u.set('mixer',fm.value); if(fs.value)u.set('source',fs.value); if(fl&&fl.value)u.set('level',fl.value);
      history.replaceState(null,'',u.toString()?'?'+u:location.pathname);
    }
    chips.forEach(function(c){c.addEventListener('click',function(){fm.value=c.dataset.mixerChip;apply()})});
    q.addEventListener('input',apply);fm.addEventListener('change',apply);fs.addEventListener('change',apply);if(fl)fl.addEventListener('change',apply);apply();
  } else if(fl){ /* console hub pages: skill-level filter only */
    var lp=new URLSearchParams(location.search).get('level'); if(lp)fl.value=lp;
    function applyL(){var n=0;tiles.forEach(function(t){var ok=lvl(t);t.hidden=!ok;if(ok)n++});
      var c=document.getElementById('count');if(c)c.textContent=n+' card'+(n===1?'':'s');
      var em=document.getElementById('empty');if(em)em.hidden=n>0;
      history.replaceState(null,'',fl.value?'?level='+fl.value:location.pathname);}
    fl.addEventListener('change',applyL);applyL();
  }
  /* Mode tabs (e.g. overheads Mode A / Mode B). Without JS both modes stay stacked and the tab bar stays hidden. */
  document.querySelectorAll('[data-modes]').forEach(function(box){
    var tabs=[].slice.call(box.querySelectorAll('[role="tab"]')),panels=[].slice.call(box.querySelectorAll('[data-mode-panel]'));
    var bar=box.querySelector('[role="tablist"]'); if(!bar||!tabs.length)return;
    bar.hidden=false; box.classList.add('js-modes');
    panels.forEach(function(p){p.setAttribute('role','tabpanel');p.setAttribute('tabindex','0')});
    function show(id,focus){
      tabs.forEach(function(t){var on=t.dataset.mode===id;t.setAttribute('aria-selected',on?'true':'false');t.tabIndex=on?0:-1;if(on&&focus)t.focus()});
      panels.forEach(function(p){p.hidden=p.dataset.modePanel!==id});
    }
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){show(t.dataset.mode);history.replaceState(null,'','#mode-'+t.dataset.mode)});
      t.addEventListener('keydown',function(ev){var k=ev.key,j=null;
        if(k==='ArrowRight'||k==='ArrowDown')j=(i+1)%tabs.length;else if(k==='ArrowLeft'||k==='ArrowUp')j=(i-1+tabs.length)%tabs.length;else if(k==='Home')j=0;else if(k==='End')j=tabs.length-1;
        if(j!==null){ev.preventDefault();show(tabs[j].dataset.mode,true)}});
    });
    var h=(location.hash.match(/^#mode-([a-z])$/)||[])[1]||(new URLSearchParams(location.search).get('mode')||'').toLowerCase();
    show(h&&box.querySelector('[data-mode-panel="'+h+'"]')?h:box.dataset.default);
  });
  function openGF(){var d=document.getElementById('going-further');if(d&&location.hash==='#going-further')d.open=true}
  openGF();window.addEventListener('hashchange',openGF);
  /* Ask a Question form. No backend yet (data-ask-offline): show a message instead of sending anything. */
  document.querySelectorAll('[data-ask-form]').forEach(function(f){
    var msg=f.querySelector('.ask-msg'),hp=f.querySelector('input[name="_gotcha"]');
    f.addEventListener('submit',function(ev){
      if(hp&&hp.value){ev.preventDefault();return}
      if(f.hasAttribute('data-ask-offline')){ev.preventDefault();msg.textContent='Thanks! Questions open when the site launches. Nothing was sent yet, so please hang on to your question until then.'}
    });
  });
  /* Anchor jumps: center the target heading/entry in the viewport, top never under the sticky header.
     CSS scroll-margin-top is the no-JS fallback; this measures the target and centers it exactly. */
  var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function hdrH(){var h=document.querySelector('.top');return h?h.getBoundingClientRect().height:0}
  function byHash(hash){if(!hash||hash.length<2)return null;var id;try{id=decodeURIComponent(hash.slice(1))}catch(_){id=hash.slice(1)}return document.getElementById(id)}
  function centerOn(el,smooth){
    var d=el.closest&&el.closest('details:not([open])');if(d)d.open=true;
    var r=el.getBoundingClientRect(),vh=window.innerHeight,top=hdrH()+12;
    var y=r.top+window.pageYOffset-Math.max(top,(vh-r.height)/2);
    window.scrollTo({top:Math.max(0,y),behavior:smooth&&!RM?'smooth':'instant'});
  }
  document.addEventListener('click',function(ev){
    if(ev.defaultPrevented||ev.button!==0||ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;
    var a=ev.target.closest&&ev.target.closest('a[href*="#"]');if(!a||a.origin!==location.origin||a.pathname!==location.pathname||a.search!==location.search)return;
    var el=byHash(a.hash);if(!el||el.closest('[hidden]'))return;
    ev.preventDefault();
    if(location.hash!==a.hash)history.pushState(null,'',a.hash);
    centerOn(el,true);
    if(!el.hasAttribute('tabindex')&&!/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(el.tagName))el.setAttribute('tabindex','-1');
    el.focus({preventScroll:true});
  });
  function onHash(){var el=byHash(location.hash);if(el)centerOn(el,true)}
  window.addEventListener('hashchange',onHash);window.addEventListener('popstate',onHash);
  var nav=(performance.getEntriesByType&&performance.getEntriesByType('navigation')[0])||{};
  if(location.hash&&nav.type!=='back_forward'&&nav.type!=='reload'){
    var lt=byHash(location.hash);
    if(lt){centerOn(lt,false);window.addEventListener('load',function(){if(byHash(location.hash)===lt)centerOn(lt,false)})}
  }
  /* Back to top: shows after about one screen of scrolling; hidden on pages that don't scroll that far */
  var tt=document.querySelector('.to-top');
  if(tt){
    tt.hidden=false;
    var ttOn=function(){tt.classList.toggle('show',window.pageYOffset>window.innerHeight*0.9)};
    window.addEventListener('scroll',ttOn,{passive:true});window.addEventListener('resize',ttOn);ttOn();
    tt.addEventListener('click',function(){
      window.scrollTo({top:0,behavior:RM?'instant':'smooth'});
      var lg=document.querySelector('.logo');if(lg)lg.focus({preventScroll:true});
    });
  }
})();

(function(){var f=document.querySelectorAll('.faq details.faq-q');if(!f.length)return;
document.querySelectorAll('.faq-tools button').forEach(function(b){b.addEventListener('click',function(){var o=b.dataset.faq==='open';f.forEach(function(d){d.open=o})})});
function hashOpen(){var h=location.hash.slice(1);if(!h)return;var d=document.getElementById(h);if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}}
hashOpen();window.addEventListener('hashchange',hashOpen)})();

(function(){var box=document.getElementById('faq-search');if(!box)return;var qs=[].slice.call(document.querySelectorAll('.faq details.faq-q')),cnt=document.getElementById('faq-count');
box.addEventListener('input',function(){var t=box.value.trim().toLowerCase(),n=0;
qs.forEach(function(d){if(!t){d.classList.remove('faq-hide');d.open=false;return}var hit=d.textContent.toLowerCase().indexOf(t)>-1;d.classList.toggle('faq-hide',!hit);d.open=hit;if(hit)n++});
cnt.textContent=t?(n+(n===1?' match':' matches')):''})})();
/* mics-page search/filter/expand */
(function(){
  var types=[].slice.call(document.querySelectorAll('.mics-page details.mic-type'));
  if(!types.length)return;
  var search=document.getElementById('mic-search');
  var fType=document.getElementById('mic-filter-type');
  var fUse=document.getElementById('mic-filter-use');
  var cnt=document.getElementById('mic-count');
  var adv=[].slice.call(document.querySelectorAll('.unusual-uses .mic-adv li'));
  document.querySelectorAll('.mic-tools button').forEach(function(b){
    b.addEventListener('click',function(){
      var o=b.dataset.mic==='open';
      types.forEach(function(d){if(!d.classList.contains('mic-hide'))d.open=o});
    });
  });
  function apply(){
    var q=(search&&search.value||'').trim().toLowerCase();
    var ty=fType&&fType.value||'';
    var use=fUse&&fUse.value||'';
    var filtering=!!(q||ty||use);
    var n=0;
    types.forEach(function(d){
      var typeOk=!ty||d.dataset.type===ty;
      var rows=[].slice.call(d.querySelectorAll('tbody tr'));
      var any=false;
      rows.forEach(function(tr){
        var text=(tr.dataset.text||tr.textContent||'').toLowerCase();
        var uses=(tr.dataset.uses||'').split('|');
        var hitQ=!q||text.indexOf(q)>-1;
        var hitUse=!use||uses.indexOf(use)>-1;
        var show=typeOk&&hitQ&&hitUse;
        tr.classList.toggle('mic-hide',!show);
        if(show){any=true;n++}
      });
      var showSec=typeOk&&(any||!filtering);
      if(filtering&&!any)showSec=false;
      if(!typeOk)showSec=false;
      d.classList.toggle('mic-hide',!showSec);
      if(filtering&&showSec&&q)d.open=true;
    });
    adv.forEach(function(li){
      var text=(li.dataset.text||li.textContent||'').toLowerCase();
      var uses=(li.dataset.uses||'').split('|');
      var typeOk=!ty||li.dataset.type===ty;
      var hitQ=!q||text.indexOf(q)>-1;
      var hitUse=!use||uses.indexOf(use)>-1;
      li.classList.toggle('mic-hide',!(typeOk&&hitQ&&hitUse));
    });
    if(cnt)cnt.textContent=filtering?(n+(n===1?' mic':' mics')):'';
  }
  if(search)search.addEventListener('input',apply);
  if(fType)fType.addEventListener('change',apply);
  if(fUse)fUse.addEventListener('change',apply);
  function hashOpen(){
    var h=location.hash.slice(1);if(!h)return;
    var d=document.getElementById(h);
    if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}
  }
  hashOpen();window.addEventListener('hashchange',hashOpen);
})();
