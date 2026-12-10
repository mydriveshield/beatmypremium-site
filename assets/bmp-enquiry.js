// Beat My Premium product page enquiry form. Posts to the existing n8n lead webhook.
// Automation only collects and acknowledges; a licensed broker gives any advice or quote.
(function(){
  var N8N_LEAD='https://layden.app.n8n.cloud/webhook/bmp-quote-lead-v3';
  function attribution(){var o={};try{['gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'].forEach(function(k){var v=sessionStorage.getItem('bmp_'+k);if(v)o[k]=v;});}catch(e){}return o;}
  document.querySelectorAll('form.bmp-enquiry').forEach(function(f){
    var err=f.querySelector('.enq-err');
    function fail(m){err.textContent=m;err.hidden=false;err.scrollIntoView({block:'center',behavior:'smooth'});}
    f.addEventListener('submit',async function(ev){
      ev.preventDefault();err.hidden=true;
      var d=new FormData(f),v=function(k){return (d.get(k)||'').toString().trim();};
      if(v('website'))return; // honeypot
      if(!v('firstName')||!v('lastName')||!v('email')||!v('phone')||!v('postcode'))return fail('Please fill in your name, email, mobile and postcode.');
      if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email')))return fail('Please check your email address.');
      var ph=v('phone').replace(/[\s\-()]/g,'');
      if(!/^(\+?61|0)[2-478]\d{8}$/.test(ph))return fail('Please enter a valid Australian phone number, e.g. 0412 345 678.');
      if(!/^\d{4}$/.test(v('postcode')))return fail('Please enter a 4 digit postcode.');
      if(!v('contactMethod'))return fail('Please choose how you would like us to contact you.');
      if(!f.querySelector('[name=consent]').checked)return fail('Please tick the box so we can contact you about your enquiry.');
      var btn=f.querySelector('button[type=submit]');btn.disabled=true;btn.textContent='Sending…';
      var now=new Date().toISOString();
      var payload={firstName:v('firstName'),lastName:v('lastName'),email:v('email'),phone:v('phone'),company:v('company'),productType:v('productType'),currentPremium:v('currentPremium'),
        message:v('message'),postcode:v('postcode'),renewalDate:v('renewalDate'),contactMethod:v('contactMethod'),
        consent:{given:true,text:f.querySelector('.consent-text').textContent.trim(),at:now,page:location.pathname},
        submittedAt:now,source:'beatmypremium-site',page:location.pathname,attribution:attribution(),files:[]};
      try{
        var r=await fetch(N8N_LEAD,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
        if(!r.ok)throw new Error('non-200');
        if(window.bmpTrack)bmpTrack('quote_request',{product:payload.productType,page_path:location.pathname});
        f.hidden=true;f.parentNode.querySelector('.enq-ok').hidden=false;
      }catch(e){btn.disabled=false;btn.textContent='Send my enquiry';fail('Something went wrong. Please email quotes@beatmypremium.com.au and we will pick it up.');}
    });
  });
})();
