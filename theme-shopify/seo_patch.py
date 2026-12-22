# --- SEO : balises par page, données structurées, contenu lisible par Google ---
# Exécuté par build_theme.py (variables head, body, css disponibles)
head = re.sub(r'\s*<meta name="claude:search"[^>]*>', '', head)
md = re.search(r'<meta name="description" content="([^"]*)">', head)
DEF = md.group(1).replace('"', '&quot;')
DESC = """{%- liquid
 assign seo_desc = "__DEF__"
 if template.name == 'product' and product.description != blank
  assign seo_desc = product.description | strip_html | strip_newlines | truncate: 158
 elsif template.name == 'collection' and collection.description != blank
  assign seo_desc = collection.description | strip_html | strip_newlines | truncate: 158
 elsif template.name == 'collection'
  assign seo_desc = 'Produits capillaires professionnels ' | append: collection.title | append: ', choisis par Martine au salon Les Ébouriffés de Varennes. Cueillette au salon ou livraison au Québec.'
 elsif page_description != blank and template.name != 'index'
  assign seo_desc = page_description | truncate: 158
 endif
-%}
<meta name="description" content="{{ seo_desc | escape }}">""".replace('__DEF__', DEF)
head = head.replace(md.group(0), DESC)

head = head.replace('<meta property="og:type" content="website">',
    "{% if template.name == 'product' %}<meta property=\"og:type\" content=\"product\">"
    "<meta property=\"product:price:amount\" content=\"{{ product.price | divided_by: 100.0 }}\">"
    "<meta property=\"product:price:currency\" content=\"CAD\">"
    "{% else %}<meta property=\"og:type\" content=\"website\">{% endif %}"
    "<meta property=\"og:url\" content=\"{{ canonical_url }}\">")
head = re.sub(r'<meta property="og:title" content="[^"]*">',
    lambda m: "{% if template.name == 'index' %}" + m.group(0) +
    "{% else %}<meta property=\"og:title\" content=\"{{ page_title | escape }} | Les Ébouriffés\">{% endif %}", head)
head = re.sub(r'<meta property="og:description" content="[^"]*">',
    lambda m: "{% if template.name == 'index' %}" + m.group(0) +
    "{% else %}<meta property=\"og:description\" content=\"{{ seo_desc | escape }}\">{% endif %}", head)
head = re.sub(r'<meta property="og:image" content="[^"]*">',
    lambda m: "{% if template.name == 'product' and product.featured_image %}"
    "<meta property=\"og:image\" content=\"https:{{ product.featured_image | image_url: width: 1200 }}\">"
    "<meta property=\"og:image:alt\" content=\"{{ product.featured_image.alt | default: product.title | escape }}\">"
    "{% else %}" + m.group(0) + "{% endif %}<meta name=\"twitter:card\" content=\"summary_large_image\">", head)

head += """
{%- if template.name == 'product' -%}
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":{{ product.title | json }},"description":{{ product.description | strip_html | strip_newlines | truncate: 500 | json }},"brand":{"@type":"Brand","name":{{ product.vendor | json }}},{% if product.featured_image %}"image":[{% for img in product.images limit: 4 %}"https:{{ img | image_url: width: 1200 }}"{% unless forloop.last %},{% endunless %}{% endfor %}],{% endif %}"sku":{{ product.selected_or_first_available_variant.sku | json }},"url":{{ shop.url | append: product.url | json }},"category":{{ product.type | json }},"offers":[{% for v in product.variants %}{"@type":"Offer","name":{{ v.title | json }},"sku":{{ v.sku | json }},"price":"{{ v.price | divided_by: 100.0 }}","priceCurrency":"CAD","availability":"https://schema.org/{% if v.available %}InStock{% else %}OutOfStock{% endif %}","url":{{ shop.url | append: v.url | json }},"seller":{"@type":"Organization","name":"Les Ébouriffés Bar Capillaire"}}{% unless forloop.last %},{% endunless %}{% endfor %}]}</script>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Accueil","item":{{ shop.url | json }}}{% if product.type != blank %},{"@type":"ListItem","position":2,"name":{{ product.type | json }},"item":{{ shop.url | append: '/collections/' | append: product.type | handleize | json }}}{% endif %},{"@type":"ListItem","position":{% if product.type != blank %}3{% else %}2{% endif %},"name":{{ product.title | json }}}]}</script>
{%- endif -%}
"""

# Un seul H1 par adresse
H1 = '<h1>Les produits du salon, <em>avec nos conseils</em></h1>'
assert body.count(H1) == 1
body = body.replace(H1, "{% if template.name == 'index' %}" + H1 +
    "{% else %}<h2>Les produits du salon, <em>avec nos conseils</em></h2>{% endif %}")
H1b = '<h1>Un salon de quartier qui prend le temps de vous écouter</h1>'
assert body.count(H1b) == 1
body = body.replace(H1b, '<h2 class="h1">Un salon de quartier qui prend le temps de vous écouter</h2>')

SEOB = """{%- if template.name == 'product' -%}
<article class="seo-pg wrap" aria-labelledby="seo-t"><nav class="crumbs" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › {% if product.type != blank %}<a href="/collections/{{ product.type | handleize }}">{{ product.type }}</a> › {% endif %}<span>{{ product.title }}</span></nav><div class="seo-grid">{% if product.featured_image %}<img src="{{ product.featured_image | image_url: width: 600 }}" alt="{{ product.featured_image.alt | default: product.title | escape }}" width="300" height="300">{% endif %}<div><p class="kick">{{ product.vendor }}</p><h1 id="seo-t">{{ product.title }}</h1><p class="seo-price">{% if product.price_varies %}Dès {% endif %}{{ product.price | money }}</p><div class="seo-desc">{{ product.description }}</div><a class="btn" href="#" data-open="{{ product.handle }}">Voir les conseils et ajouter au panier</a></div></div></article>
{%- elsif template.name == 'collection' -%}
<section class="seo-pg wrap" aria-labelledby="seo-t"><nav class="crumbs" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <span>{{ collection.title }}</span></nav><h1 id="seo-t">{{ collection.title }}</h1>{% if collection.description != blank %}<div class="seo-desc">{{ collection.description }}</div>{% else %}<p class="seo-desc">Les produits pour {{ collection.title | downcase }} que Martine utilise et recommande au salon, avec ses conseils pour chacun.</p>{% endif %}<ul class="seo-list">{% for p in collection.products limit: 50 %}<li><a href="{{ p.url }}">{{ p.title }}</a> · {{ p.price | money }}</li>{% endfor %}</ul></section>
{%- elsif template.name != 'index' -%}
<h1 class="vh">{{ page_title }}</h1>
{%- endif -%}
"""
k = body.index('</header>') + len('</header>')
body = body[:k] + SEOB + body[k:]
css.append(".seo-pg{padding:28px max(6vw,18px) 8px;max-width:1200px;margin:0 auto}.seo-desc h2,.seo-desc h3,.seo-desc h4{font-size:17px;margin:14px 0 4px;color:var(--ink)}.seo-pg .crumbs{font-size:13px;color:var(--soft);margin-bottom:14px}.seo-pg .crumbs a{color:inherit}.seo-grid{display:grid;grid-template-columns:minmax(0,220px) 1fr;gap:28px;align-items:start}.seo-grid img{width:100%;height:auto;border-radius:18px;background:#fff}.seo-pg h1{font-size:clamp(28px,4vw,40px)}.seo-price{font-weight:500;margin:0 0 10px}.seo-desc{color:var(--soft);max-width:60em}.seo-list{columns:2 260px;padding-left:18px;color:var(--soft)}.seo-list a{color:var(--ink)}.vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.sv-hero h2.h1{font-size:clamp(40px,5vw,62px);margin:0 0 18px}@media(max-width:640px){.seo-grid{grid-template-columns:1fr}.seo-grid img{max-width:200px}}")
