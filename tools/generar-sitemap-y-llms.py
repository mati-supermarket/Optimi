import re, os, glob, json, sys
os.chdir(sys.argv[1] if len(sys.argv)>1 else '.')
SITE='https://www.optimi.com.ar'
pages=sorted(set(p for p in glob.glob('**/index.html',recursive=True)+['index.html'] if not p.startswith('Optimi')))
def url(p): return SITE+'/'+p.replace('index.html','') if p!='index.html' else SITE+'/'
alts={}
for p in pages:
    h=open(p,encoding='utf8').read()
    alts[url(p)]=re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"',h)
# sitemap
out=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
def order(u): return (0 if u==SITE+'/' else 1 if '/en/' not in u and '/pt/' not in u else 2 if '/en/' in u else 3, u)
for u in sorted(alts,key=order):
    out.append('  <url>')
    out.append(f'    <loc>{u}</loc>')
    for l,hr in alts[u]:
        out.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{hr}"/>')
    out.append('  </url>')
out.append('</urlset>')
open('sitemap-0.xml','w',encoding='utf8').write('\n'.join(out)+'\n')
# llms.txt
def info(p):
    h=open(p,encoding='utf8').read()
    t=re.search(r'<title>(.*?)</title>',h,re.S).group(1).strip()
    d=re.search(r'<meta\s+name="description"\s+content="(.*?)"',h,re.S).group(1)
    sa=None
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
        for it in json.loads(b).get('@graph',[]):
            if it.get('@type')=='SoftwareApplication' and it['url']==url(p): sa=it
    return t,d,sa
L={'es':dict(pre='',prod='productos',sec=['empresa','clientes','novedades','contacto','politica-de-privacidad'],
  names=['Empresa','Clientes y usuarios','Novedades','Contacto','Política de privacidad'],
  h='Español (Argentina y Latinoamérica)',prodh='Productos y servicios',pageh='Otras páginas'),
 'en':dict(pre='en/',prod='products',sec=['company','clients','news','contact','privacy-policy'],
  names=['Company','Clients and users','News','Contact','Privacy policy'],
  h='English (United States and international)',prodh='Products and services',pageh='Other pages'),
 'pt':dict(pre='pt/',prod='produtos',sec=['empresa','clientes','novidades','contato','politica-de-privacidade'],
  names=['Empresa','Clientes e usuários','Novidades','Contato','Política de privacidade'],
  h='Português (Brasil)',prodh='Produtos e serviços',pageh='Outras páginas')}
slugs=['optimi-pathway','optimi-lab','optimi-hub','optimi-blood','optimi-auol','optimi-web','optimi-link','optimi-bi-ia']
t=['# Optimi','',
'> Optimi (Optilink SRL) — IVD Digital Solutions. Software de gestión (LIS) para laboratorios de análisis clínicos, anatomía patológica, bancos de sangre y entidades bioquímicas. Más de 20 años de trayectoria en Latinoamérica. | Management software (LIS) for clinical laboratories, anatomic pathology labs, blood banks and biochemistry associations. | Software de gestão (LIS) para laboratórios de análises clínicas, anatomia patológica, bancos de sangue e entidades bioquímicas.','',
'Site languages: Spanish (default), English, Portuguese (Brazil). Every page has the same content in the three languages; use the section that matches the language of the question.','',
'## Company facts','',
'- Brand: Optimi. Legal entity: Optilink SRL (Argentina).',
'- Sector: IVD (in vitro diagnostics) digital solutions, laboratory information systems (LIS).',
'- Presence: Argentina, Uruguay, Ecuador, Panamá, Costa Rica, Guatemala y México.',
'- Offices: Santa Fe (Rosaura Schweizer 1590, Río Arriba Work Center, Santa Fe, Argentina) and Rosario (Complejo Galinda, Funes, Santa Fe, Argentina).',
'- Sales contact: contacto@optimi.com.ar · +54 0342 4127000',
'- After-sales support: soporte@optimi.com.ar · +54 0342 4127000','']
for lg,c in L.items():
    t+=[f'## {c["h"]}','',f'### {c["prodh"]}','']
    base=SITE+'/'+c['pre']+c['prod']+'/'
    t.append(f'- [{c["prodh"]}]({base})')
    for s in slugs:
        p=(c['pre']+c['prod']+'/'+s+'/index.html')
        tt,d,sa=info(p)
        name=sa['name']; alt=sa.get('alternateName','')
        t.append(f'- [{name}]({base}{s}/): {alt}. {sa["description"]}')
    t+=['',f'### {c["pageh"]}','']
    home=SITE+'/'+c['pre']
    t.append(f'- [Home]({home})' if lg=='en' else f'- [Inicio]({home})' if lg=='es' else f'- [Início]({home})')
    for s,n in zip(c['sec'],c['names']): t.append(f'- [{n}]({SITE}/{c["pre"]}{s}/)')
    t.append('')
t+=['## Optional','',f'- [Sitemap]({SITE}/sitemap-index.xml)','']
open('llms.txt','w',encoding='utf8').write('\n'.join(t))
# robots
r=open('robots.txt',encoding='utf8').read()
extra=['anthropic-ai','cohere-ai','DuckAssistBot','MistralAI-User','YouBot']
for a in extra:
    if a not in r: r=r.replace('Sitemap:',f'User-agent: {a}\nAllow: /\n\nSitemap:')
open('robots.txt','w',encoding='utf8').write(r)
print('done',len(alts))
