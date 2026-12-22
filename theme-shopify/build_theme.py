# Construit le thème Shopify « Les Ébouriffés » à partir de la démo (v2/index.html)
import re, os, shutil, json, zipfile
SRC='/home/claude/ebouriffes/v2'; OUT='/home/claude/theme/out'
shutil.rmtree(OUT,ignore_errors=True)
for d in ['layout','templates','sections','snippets','assets','config','locales','templates/customers']: os.makedirs(f'{OUT}/{d}',exist_ok=True)
s=open(f'{SRC}/index.html',encoding='utf-8').read()
assert '{{' not in s and '{%' not in s
head=s[s.index('<head>')+6:s.index('</head>')]
body=s[s.index('<body>')+6:s.rindex('</body>')]
css=[]
def grab(t):
    css.append(t.group(1)); return ''
head=re.sub(r'<style>(.*?)</style>',grab,head,flags=re.S)
body=re.sub(r'<style>(.*?)</style>',grab,body,flags=re.S)
m=re.search(r'<script>(.*?)</script>',body,flags=re.S); js=m.group(1); body=body[:m.start()]+body[m.end():]
assert '<script>' not in body
# images : HTML/Liquid
lq=lambda t: re.sub(r'(["\'])img/([\w\-.]+)\1',lambda k:k.group(1)+"{{ '"+k.group(2)+"' | asset_url }}"+k.group(1),t)
head=lq(head); body=lq(body)
head=re.sub(r'(<title>.*?</title>)',lambda k:'{% if template.name == \'index\' %}'+k.group(1)+'{% else %}<title>{{ page_title }} | Les Ébouriffés</title>{% endif %}',head,count=1,flags=re.S)
exec(open('/home/claude/theme/seo_patch.py',encoding='utf-8').read())
# images : JS
js=js.replace("'img/'","IMGB").replace("'img/${","'${IMGB}${").replace('src="img/','src="${IMGB}')
assert 'img/' not in js.replace('cdn.shopify.com',''), [k for k in re.findall(r'.{30}img/.{30}',js)]
js="const IMGB=window.IMGB!=null?window.IMGB:'img/';\n"+js
# --- comptes Shopify ---
js=js.replace("let acct=load(),","""const DK='ebouriffes-brouillon';
const shopAcct=()=>{const c=window.SHOPCTX.customer;if(!c)return null;const m=members()[c.email.toLowerCase()]||{prenom:c.first_name||'',email:c.email,profile:null,points:25};if(c.first_name)m.prenom=c.first_name;try{const d=JSON.parse(localStorage.getItem(DK)||'null');if(d){m.profile=d;m.points=Math.max(m.points||0,75);localStorage.removeItem(DK)}}catch(e){}save(m);return m};
let acct=(window.SHOPCTX?shopAcct():load()),""",1)
assert 'shopAcct()' in js
js=js.replace("const acctHTML=()=>","const acctHTML0=()=>",1)
js=js.replace("const authHTML=()=>","""const gateHTML=()=>`<div class="lock"><span class="mag-k" style="color:#E7A9A0">Ton résultat est prêt!</span><h3>Tu es... <span class="blur">${esc(PERS[draft.persona].n)}</span></h3><p>Crée ton compte pour découvrir ton profil d'Ébouriffé et les paniers que Martine a préparés pour toi.</p></div><p style="color:var(--soft);font-size:15px">Pas de mot de passe : tu reçois un code par courriel pour te connecter. Ton résultat t'attendra au retour.</p><a class="btn" href="${window.SHOPCTX.register}" data-keepdraft style="display:block;text-align:center">Créer mon compte</a><p class="note" style="margin-top:14px">Déjà un compte? <a href="${window.SHOPCTX.login}" data-keepdraft>Se connecter</a></p><button class="qback" type="button" data-redo>Refaire le quiz</button>`;
const acctHTML=()=>window.SHOPCTX?gateHTML():acctHTML0();
document.addEventListener('click',e=>{if(e.target.closest('[data-keepdraft]')&&draft){try{localStorage.setItem(DK,JSON.stringify(draft))}catch(x){}}});
const authHTML=()=>window.SHOPCTX?`<span class="kick">Mon compte</span><h3 style="font-size:26px">Bienvenue!</h3><p class="note">Connecte-toi pour retrouver ton profil d'Ébouriffé et tes commandes. Pas de mot de passe : tu reçois un code par courriel.</p><a class="btn" href="${window.SHOPCTX.login}" style="display:block;text-align:center;margin-top:16px">Se connecter</a><a class="btn soft" href="${window.SHOPCTX.register}" style="display:block;text-align:center;margin-top:10px">Créer un compte</a>`:authHTML0();
const authHTML0=()=>""",1)
assert 'authHTML0' in js
old="if(e.target.closest('[data-logout]')){"
assert old in js
js=js.replace(old,"if(e.target.closest('[data-logout]')&&window.SHOPCTX){try{localStorage.removeItem(AK)}catch(x){}location.href=window.SHOPCTX.logout;return}"+old,1)
# lien « Mes commandes » dans le panneau compte
js=js.replace('<a class="btn" href="#profil" data-closeacct>Voir mes paniers</a>','<a class="btn" href="#profil" data-closeacct>Voir mes paniers</a>${window.SHOPCTX?`<a class="btn soft" href="${window.SHOPCTX.account}" style="margin-top:10px">Mes commandes</a>`:``}',1)
# --- panier Shopify (API AJAX) ---
a=js.index('let cart=null,demo=[],live=false;'); b=js.index('/* ---- Mélanges signature')
js=js[:a]+r"""let cart=null,demo=[],live=false;
const LIVE=window.LIVE||{};
CAT.forEach(x=>{const L=LIVE[x.h];if(!L)return;const ks=Object.keys(L).filter(k=>k!=='_img');x.v.forEach(v=>{const m=L[v.f]||(ks.length===1?L[ks[0]]:null);if(m){v.id=m.id;v.p=m.price;v.ok=m.avail}});x.p=x.v[x.dv||0].p;if(L._img)x.img=L._img;live=true});
const PAY=$('#pay');
const render=()=>{let rows,tot,n;
 if(live&&cart){rows=cart.items.map(i=>[i.product_title+(i.variant_title&&i.variant_title!=='Default Title'?' · '+i.variant_title:''),i.quantity,i.final_line_price/100]);tot=cart.items_subtotal_price/100;n=cart.item_count;PAY.href='/checkout';if(n){PAY.removeAttribute('aria-disabled')}else PAY.setAttribute('aria-disabled','true');PAY.textContent='Passer à la caisse'}
 else{rows=demo.map(x=>[x.n,x.q,x.p*x.q]);tot=rows.reduce((s,r)=>s+r[2],0);n=demo.reduce((s,x)=>s+x.q,0);PAY.href='#';PAY.setAttribute('aria-disabled','true');PAY.textContent='Caisse disponible au lancement'}
 $('.cart b').textContent=n;
 $('#lines').innerHTML=rows.length?rows.map(r=>`<div class="line"><span>${esc(r[0])} <small>× ${r[1]}</small></span><b>${money(r[2])}</b></div>`).join(''):'<p class="note">Votre panier est vide. Créez votre profil capillaire ou parcourez la carte.</p>';
 $('#subtotal').textContent=money(tot);extras(live&&cart?cart.items.map(i=>i.handle):demo.map(d=>d.h),tot)};
const getCart=()=>fetch('/cart.js',{headers:{Accept:'application/json'}}).then(r=>r.json()).then(c=>{cart=c;render()});
const add=(hs,label,vi)=>{const xs=hs.map(h=>byH[h]).filter(Boolean);if(!xs.length)return;
 const pick=x=>x.v[vi==null?(x.dv||0):vi]||x.v[0];
 if(live){const items=xs.map(x=>pick(x)).filter(v=>v.id&&v.ok!==false).map(v=>({id:v.id,quantity:1}));
  if(!items.length){toast('Ce produit sera bientôt disponible en ligne.');return}
  fetch('/cart/add.js',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({items})}).then(r=>{if(!r.ok)throw r;return getCart()}).then(()=>toast('Ajouté au panier : '+(label||xs[0].n))).catch(()=>toast('Oups, réessayez dans un instant.'));return}
 xs.forEach(x=>{const v=pick(x),k=x.h+'|'+v.f,nm=x.n+(x.v.length>1?' · '+v.f:'');const ex=demo.find(d=>d.k===k);ex?ex.q++:demo.push({k,h:x.h,n:nm,p:v.p,q:1})});render();toast('Ajouté au panier : '+(label||xs[0].n))};
G.addEventListener('click',e=>{const b=e.target.closest('[data-add]');if(b)add([b.dataset.add])});
$('.cart').addEventListener('click',()=>open('drawer'));
PAY.addEventListener('click',e=>{if(PAY.getAttribute('aria-disabled'))e.preventDefault()});
if(live)getCart().catch(()=>{});

"""+js[b:]
# ouverture directe (pages produit, panier, contact)
k=js.rstrip().rindex('}')
js=js[:k]+"""
if(window.OPENH&&byH[window.OPENH])setTimeout(()=>showFiche(window.OPENH),300);
if(window.OPENCART)setTimeout(()=>open('drawer'),300);
if(/contact_posted=true/.test(location.search))setTimeout(()=>toast('Merci! Martine te répond bientôt.'),600);
"""+js[k:]
open(f'{OUT}/assets/site.js','w',encoding='utf-8').write(js)
open(f'{OUT}/assets/site.css','w',encoding='utf-8').write('\n'.join(css))
for f in os.listdir(f'{SRC}/img'): shutil.copy(f'{SRC}/img/{f}',f'{OUT}/assets/{f}')
# --- layout ---
LIVE_LIQ="""{%- paginate collections.all.products by 250 -%}{%- for p in collections.all.products -%}{{ p.handle | json }}:{ {%- if p.featured_image -%}"_img":{{ p.featured_image | image_url: width: 800 | prepend: 'https:' | json }},{%- endif -%}{%- for v in p.variants -%}{{ v.title | json }}:{"id":{{ v.id }},"price":{{ v.price | divided_by: 100.0 }},"avail":{{ v.available }}}{%- unless forloop.last -%},{%- endunless -%}{%- endfor -%}}{%- unless forloop.last -%},{%- endunless -%}{%- endfor -%}{%- endpaginate -%}"""
layout=f"""<!DOCTYPE html>
<html lang="fr">
<head>
{head.strip()}
<link rel="canonical" href="{{{{ canonical_url }}}}">
{{{{ 'site.css' | asset_url | stylesheet_tag }}}}
{{{{ content_for_header }}}}
</head>
<body>
{{{{ content_for_layout }}}}
<script>
window.IMGB={{{{ 'hero.webp' | asset_url | split: 'hero.webp' | first | json }}}};
window.SHOPCTX={{"customer":{{% if customer %}}{{"first_name":{{{{ customer.first_name | json }}}},"email":{{{{ customer.email | json }}}}}}{{% else %}}null{{% endif %}},"login":{{{{ routes.account_login_url | append: '?return_url=/%23profil' | json }}}},"register":{{{{ routes.account_register_url | append: '?return_url=/%23profil' | json }}}},"logout":{{{{ routes.account_logout_url | json }}}},"account":{{{{ routes.account_url | json }}}}}};
{{% if template.name == 'product' %}}window.OPENH={{{{ product.handle | json }}}};{{% endif %}}
{{% if template.name == 'cart' %}}window.OPENCART=true;{{% endif %}}
</script>
<script src="{{{{ 'site.js' | asset_url }}}}"></script>
</body>
</html>
"""
# le site utilise déjà <title> statique : on le remplace par le titre Shopify sur les pages produit
open(f'{OUT}/layout/theme.liquid','w',encoding='utf-8').write(layout)
PROMO='''{%- if settings.annonce_active and settings.annonce_texte != blank -%}<div class="promo" role="region" aria-label="Promotion">{%- if settings.annonce_lien != blank -%}<a href="{{ settings.annonce_lien }}">{{ settings.annonce_texte }}</a>{%- else -%}{{ settings.annonce_texte }}{%- endif -%}</div><style>.promo{background:var(--deeper);color:#fff;text-align:center;font-size:14px;line-height:1.5;padding:9px 16px;letter-spacing:.02em}.promo a{color:#fff;text-decoration:underline;text-underline-offset:3px}</style>{%- endif -%}
'''
assert body.count('<header class="top" id="top">')==1
body=body.replace('<header class="top" id="top">',PROMO+'<header class="top" id="top">')
open(f'{OUT}/sections/site.liquid','w',encoding='utf-8').write('<script>window.LIVE={ '+LIVE_LIQ+' };</script>\n'+body.strip()+"""
{% schema %}
{"name":"Site Les Ébouriffés","settings":[]}
{% endschema %}
""")
tpl={"sections":{"main":{"type":"site","settings":{}}},"order":["main"]}
for t in ['index','product','collection','list-collections','cart','page','page.contact','search','404','blog','article']:
    open(f'{OUT}/templates/{t}.json','w').write(json.dumps(tpl))
# mot de passe (boutique non lancée)
open(f'{OUT}/layout/password.liquid','w').write("""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ shop.name }}</title>{{ content_for_header }}<style>body{font-family:Raleway,Arial,sans-serif;background:#FBEFEA;color:#141112;display:grid;place-items:center;min-height:100vh;margin:0;text-align:center;padding:24px}input,button{font:16px Raleway,Arial,sans-serif;padding:12px 16px;border-radius:30px;border:1px solid #d9c4bc}button{background:#8E3B46;color:#fff;border:0;cursor:pointer}</style></head><body>{{ content_for_layout }}</body></html>""")
open(f'{OUT}/templates/password.liquid','w').write("""{% layout 'password' %}<div><img src="{{ 'logo-noir.webp' | asset_url }}" alt="{{ shop.name }}" width="260"><h1 style="font-weight:500">La nouvelle boutique arrive bientôt</h1><p>Les Ébouriffés · Varennes</p>{% form 'storefront_password' %}{{ form.errors | default_errors }}<input type="password" name="password" placeholder="Mot de passe"> <button type="submit">Entrer</button>{% endform %}</div>""")
open(f'{OUT}/templates/gift_card.liquid','w').write("""{% layout none %}<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Carte-cadeau</title>{{ content_for_header }}</head><body style="font-family:Arial;text-align:center;padding:40px"><h1>Carte-cadeau {{ shop.name }}</h1><p>Solde : {{ gift_card.balance | money }}</p><p>Code : <b>{{ gift_card.code | format_code }}</b></p></body></html>""")
open(f'{OUT}/config/settings_schema.json','w').write(json.dumps([{"name":"theme_info","theme_name":"Les Ébouriffés","theme_version":"1.0.0","theme_author":"Stratégie Pragmatik","theme_documentation_url":"https://pragmatik.ca","theme_support_url":"https://pragmatik.ca"},
 {"name":"Bannière promo","settings":[{"type":"paragraph","content":"Bande en haut de toutes les pages, pour une promo ou une annonce (ex. Vendredi fou, Fêtes)."},{"type":"checkbox","id":"annonce_active","label":"Afficher la bannière","default":True},{"type":"text","id":"annonce_texte","label":"Texte","default":"La boutique en ligne est ouverte! 10 % sur ta 1re commande avec le code BIENVENUE10 · Livraison gratuite dès 75 $"},{"type":"url","id":"annonce_lien","label":"Lien (facultatif)"}]}],ensure_ascii=False))
open(f'{OUT}/config/settings_data.json','w').write(json.dumps({"current":{"annonce_active":True,"annonce_texte":"La boutique en ligne est ouverte! 10 % sur ta 1re commande avec le code BIENVENUE10 · Livraison gratuite dès 75 $"}},ensure_ascii=False))
open(f'{OUT}/locales/fr.default.json','w').write(json.dumps({"general":{"title":"Les Ébouriffés"}},ensure_ascii=False))
z='/home/claude/theme/Les Ebouriffes - theme Shopify.zip'
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as zf:
    for root,_,fs in os.walk(OUT):
        for f in fs: p=os.path.join(root,f); zf.write(p,os.path.relpath(p,OUT))
print('ok',os.path.getsize(z)//1024,'Ko', len(js)//1024,'Ko js')
