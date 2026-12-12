// Beat My Premium product page enquiry form. Posts to the n8n lead flow v3.
// Automation only collects and acknowledges; a licensed broker gives any advice or quote.
(function(){
  var N8N_LEAD='https://layden.app.n8n.cloud/webhook/bmp-quote-lead-v3';
  var MAX_FILES=10, MAX_PDF=6*1024*1024, MAX_TOTAL=8*1024*1024;
  function attribution(){var o={};try{['gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'].forEach(function(k){var v=sessionStorage.getItem('bmp_'+k);if(v)o[k]=v;});}catch(e){}return o;}
  function readAsDataURL(file){return new Promise(function(res,rej){var r=new FileReader();r.onload=function(){res(r.result);};r.onerror=function(){rej(new Error('read'));};r.readAsDataURL(file);});}
  // Photos are resized in the browser so a phone picture of a renewal notice stays small. PDFs go as they are.
  function shrinkImage(file){
    return readAsDataURL(file).then(function(url){return new Promise(function(res,rej){
      var img=new Image();img.onload=function(){
        var s=Math.min(1,2000/Math.max(img.width,img.height)),c=document.createElement('canvas');
        c.width=Math.round(img.width*s);c.height=Math.round(img.height*s);c.getContext('2d').drawImage(img,0,0,c.width,c.height);
        res({name:file.name.replace(/\.[^.]+$/,'')+'.jpg',type:'image/jpeg',data:c.toDataURL('image/jpeg',0.85).split(',')[1]});
      };img.onerror=function(){rej(new Error('Could not read '+file.name+'. Please email it to quotes@beatmypremium.com.au.'));};img.src=url;});});
  }
  function collectFiles(input){
    var fs=Array.prototype.slice.call((input&&input.files)||[]);
    if(!fs.length)return Promise.resolve([]);
    if(fs.length>MAX_FILES)return Promise.reject(new Error('Please upload up to '+MAX_FILES+' files.'));
    return Promise.all(fs.map(function(f){
      if(/^image\//.test(f.type))return shrinkImage(f);
      if(f.type==='application/pdf'||/\.pdf$/i.test(f.name)){
        if(f.size>MAX_PDF)return Promise.reject(new Error(f.name+' is over 6 MB. Please email it to quotes@beatmypremium.com.au instead.'));
        return readAsDataURL(f).then(function(u){return {name:f.name,type:'application/pdf',data:u.split(',')[1]};});
      }
      return Promise.reject(new Error(f.name+' is not a PDF or photo.'));
    })).then(function(out){
      var total=out.reduce(function(n,x){return n+x.data.length*0.75;},0);
      if(total>MAX_TOTAL)throw new Error('Your files are too large together. Please send the largest ones to quotes@beatmypremium.com.au.');
      return out;
    });
  }
  document.querySelectorAll('form.bmp-enquiry').forEach(function(f){
    var err=f.querySelector('.enq-err');
    function fail(m){err.textContent=m;err.hidden=false;err.scrollIntoView({block:'center',behavior:'smooth'});}
    var started=false;
    f.addEventListener('focusin',function(){if(started)return;started=true;if(window.bmpTrack)bmpTrack('form_start',{page_path:location.pathname});});
    f.addEventListener('submit',async function(ev){
      ev.preventDefault();err.hidden=true;
      var d=new FormData(f),v=function(k){var x=d.get(k);return (typeof x==='string'?x:'').trim();};
      if(v('website'))return; // honeypot
      if(!v('firstName')||!v('lastName')||!v('email')||!v('phone')||!v('postcode'))return fail('Please fill in your name, email, mobile and postcode.');
      if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email')))return fail('Please check your email address.');
      var ph=v('phone').replace(/[\s\-()]/g,'');
      if(!/^(\+?61|0)[2-478]\d{8}$/.test(ph))return fail('Please enter a valid Australian phone number, e.g. 0412 345 678.');
      if(!/^\d{4}$/.test(v('postcode')))return fail('Please enter a 4 digit postcode.');
      if(!v('contactMethod'))return fail('Please choose how you would like us to contact you.');
      if(!f.querySelector('[name=consent]').checked)return fail('Please tick the box so we can contact you about your enquiry.');
      var files=[];
      try{files=await collectFiles(f.querySelector('input[name=files]'));}catch(e){return fail(e.message);}
      var btn=f.querySelector('button[type=submit]');btn.disabled=true;btn.textContent=files.length?'Uploading…':'Sending…';
      var now=new Date().toISOString();
      var payload={firstName:v('firstName'),lastName:v('lastName'),email:v('email'),phone:v('phone'),company:v('company'),productType:v('productType'),currentPremium:v('currentPremium'),
        message:v('message'),postcode:v('postcode'),renewalDate:v('renewalDate'),contactMethod:v('contactMethod'),
        consent:{given:true,text:f.querySelector('.consent-text').textContent.trim(),at:now,page:location.pathname},
        submittedAt:now,source:'beatmypremium-site',page:location.pathname,attribution:attribution(),files:files};
      try{
        var r=await fetch(N8N_LEAD,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
        if(!r.ok)throw new Error('non-200');
        if(window.bmpTrack)bmpTrack('quote_request',{product:payload.productType,page_path:location.pathname,documents:files.length});
        f.hidden=true;f.parentNode.querySelector('.enq-ok').hidden=false;
      }catch(e){btn.disabled=false;btn.textContent='Send my enquiry';fail('Something went wrong. Please email quotes@beatmypremium.com.au and we will pick it up.');}
    });
  });
  // Mobile: a fixed "Try to beat my premium" button, hidden while the form is on screen.
  var cta=document.querySelector('.mcta'),form=document.getElementById('enquire');
  if(cta){
    cta.addEventListener('click',function(){if(window.bmpTrack)bmpTrack('cta_click',{location:'mobile_bar',page_path:location.pathname});});
    if(form&&'IntersectionObserver' in window){
      new IntersectionObserver(function(es){es.forEach(function(e){cta.classList.toggle('off',e.isIntersecting);});},{threshold:0.05}).observe(form);
    }
  }
})();
