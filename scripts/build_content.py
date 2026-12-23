"""Build public static resources from approved JSON; preview isolated drafts only."""
from __future__ import annotations
import argparse, datetime as dt, html, json, pathlib, re, shutil, tempfile, math
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://keshaavgarg.in'
NAME='Career Momentum'
AUTHOR='Keshaav Garg'
TOPICS=['Stream selection','Career exploration','Parents & families','College planning','Career assessments']
SERVICES=[
 ('stream-selection-after-class-10','Stream selection after Class 10','Students in Classes 9–10','Choose subjects with a clearer understanding of interests, strengths, school options and future pathways.',
 [('A decision, not a label','Compare Science, Commerce, Humanities and vocational options with the student’s interests and the actual subject combinations their school offers. Different schools and later courses have different eligibility requirements.'),
 ('What counselling covers','Discuss interests, learning experience, possible career directions and the questions that remain unresolved. Assessments can support exploration, but cannot guarantee the right career.'),
 ('What families take away','A clearer set of options, questions to verify with the school, and a path to further exploration. The free initial conversation helps establish whether deeper assessment and planning would be useful.')]),
 ('career-counselling-for-students','Career counselling for students','Students in Classes 9–12','Explore strengths, possible careers, and realistic education pathways through individual guidance and a structured career plan.',
 [('Start with the student','The first conversation is a chance to understand what feels unclear, including subject choices, interests and family expectations. The student’s perspective matters alongside the parent’s.'),
 ('Explore rather than predict','Career Momentum describes a combination of assessments, discussion and exposure to different career possibilities. Assessment results are one input, not a diagnosis or a fixed prediction of success.'),
 ('From options to next steps','Further sessions can include parent alignment, career exploration and a personalised blueprint with practical development steps. Discuss the scope and fees of any further sessions before deciding.')]),
 ('college-and-career-planning','College and career planning after Class 12','Students in Classes 11–12','Explore degree pathways, entrance requirements and practical preparation in the context of the student’s interests.',
 [('Compare pathways','Look beyond course titles. Compare the curriculum, entry requirements, costs, location and alternative routes; verify official admission requirements with the institution.'),
 ('Plan the next few months','Work backwards from relevant application and examination dates. Identify preparation gaps, useful experiences and questions to resolve before deadlines.'),
 ('Decide with evidence','A counselling discussion can help families compare possibilities and identify what to investigate next. It does not guarantee admission, placement or a particular career outcome.')])]
def esc(x): return html.escape(str(x),quote=True)
def slug(x):
 if not isinstance(x,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',x) or len(x)>90: raise ValueError('Invalid slug')
 return x
def text(x,maxlen=10000):
 if not isinstance(x,str) or not x.strip() or len(x)>maxlen or '\x00' in x: raise ValueError('Invalid text field')
 return x.strip()
def date(s):
 if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',s): raise ValueError('Invalid ISO date')
 return dt.date.fromisoformat(s)
def load(path,preview=False):
 p=json.loads(path.read_text(encoding='utf-8'))
 required={'slug','title','summary','topic','author','date','updated','status','sections','sources'}
 if not isinstance(p,dict) or set(p)!=required: raise ValueError(f'{path.name}: missing or unexpected fields')
 slug(p['slug'])
 for k,n in [('title',110),('summary',220),('author',100)]: text(p[k],n)
 if p['topic'] not in TOPICS: raise ValueError('Unknown topic')
 if p['author']!=AUTHOR: raise ValueError('Author must be editorially verified; currently only site owner configured')
 d,u=date(p['date']),date(p['updated'])
 if u<d: raise ValueError('Updated before publication')
 if not preview and (p['status']!='published' or d>dt.date.today() or u>dt.date.today()): raise ValueError('Public sources must be approved and not future-dated')
 if preview and p['status'] not in ('draft','published'): raise ValueError('Invalid status')
 if not isinstance(p['sections'],list) or not 1<=len(p['sections'])<=24: raise ValueError('Sections required')
 for sec in p['sections']:
  if not isinstance(sec,dict) or set(sec)!={'heading','paragraphs'}: raise ValueError('Invalid section')
  text(sec['heading'],120)
  if not isinstance(sec['paragraphs'],list) or not 1<=len(sec['paragraphs'])<=30: raise ValueError('Paragraphs required')
  for par in sec['paragraphs']: text(par)
 if not isinstance(p['sources'],list) or not 1<=len(p['sources'])<=30: raise ValueError('At least one source required')
 for src in p['sources']:
  if not isinstance(src,dict) or set(src)!={'label','url'}: raise ValueError('Invalid source')
  text(src['label'],150)
  u=urlsplit(text(src['url'],2048))
  if u.scheme!='https' or not u.hostname or u.username or u.password or any(c.isspace() for c in src['url']): raise ValueError('Use public HTTPS sources')
 return p
def url(p): return '/insights/'+p['slug']+'/'
def iso(d): return d.strftime('%d %b %Y')
def minutes(p): return max(1,math.ceil(sum(len(x.split()) for s in p['sections'] for x in s['paragraphs'])/220))
def script_json(obj): return json.dumps(obj,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def crumb(items):
 return '<div class="crumb" aria-label="Breadcrumb">'+ ' <span aria-hidden="true">/</span> '.join(f'<a href="{esc(h)}">{esc(n)}</a>' if h else f'<span aria-current="page">{esc(n)}</span>' for n,h in items)+'</div>'
def head(title,desc,path,body,schema=None,index=True,article=False):
 full=title+' | Career Momentum'
 return f'''<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE}{esc(path)}">
<meta name="robots" content="{'index, follow' if index else 'noindex, nofollow'}"><meta name="theme-color" content="#1B6CA8">
<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{BASE}{esc(path)}"><meta property="og:site_name" content="Career Momentum"><meta property="og:image" content="{BASE}/assets/og-banner.jpg"><meta property="og:image:alt" content="Career Momentum">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(full)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{BASE}/assets/og-banner.jpg">
<link rel="icon" href="/assets/favicon.ico"><link rel="alternate" type="application/rss+xml" title="Career Momentum insights" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/styles.css?v=8"><link rel="stylesheet" href="/css/insights.css?v=1">
{f'<script type="application/ld+json">{script_json(schema)}</script>' if schema else ''}
<script src="/js/insights.js?v=1" defer></script></head>
<body class="insight-page"><a class="skip-link" href="#main">Skip to content</a>
<header class="resource-header"><a class="nav-logo" href="/">Career<span>.</span>Momentum</a><div class="resource-nav"><a href="/#services">Services</a><a href="/insights/" aria-current="{'page' if path.startswith('/insights/') else 'false'}">Insights</a><a class="nav-cta" href="/#book">Book free call</a></div></header>
<main id="main">{body}</main>
<footer class="resource-footer"><a class="footer-brand-name" href="/">Career<span>.</span>Momentum</a><p>Career counselling for students in Classes 9–12.</p><div class="resource-footer-links"><a href="/#about">About</a><a href="/#services">Services</a><a href="/insights/">Insights</a><a href="/feed.xml">RSS</a><a href="/#book">Book free call</a></div></footer></body></html>'''
def cards(posts):
 return ''.join(f'<article class="post-card" data-topic="{esc(p["topic"])}" data-search="{esc(p["title"]+" "+p["summary"]+" "+p["topic"])}"><p class="meta">{esc(p["topic"])} <span>·</span> <time datetime="{p["date"]}">{iso(date(p["date"]))}</time> <span>·</span> {minutes(p)} min read</p><h2><a href="{url(p)}">{esc(p["title"])} <span aria-hidden="true">↗</span></a></h2><p>{esc(p["summary"])}</p></article>' for p in posts)
def service_cards():
 return ''.join(f'<a class="guide-card" href="/{s}/"><span class="meta">{esc(a)}</span><strong>{esc(t)} <span aria-hidden="true">→</span></strong><span>{esc(d)}</span></a>' for s,t,a,d,_ in SERVICES)
def insight_page(posts,preview=False):
 filters=('<div class="filters" hidden><label for="post-search">Search insights<input id="post-search" type="search" placeholder="Try stream selection or college"></label><label for="post-topic">Topic<select id="post-topic"><option value="">All topics</option>'+''.join(f'<option>{esc(t)}</option>' for t in TOPICS)+'</select></label></div><p id="post-count" role="status">'+str(len(posts))+' articles</p><div class="posts" id="post-list">'+cards(posts)+'</div><p class="empty-state" id="no-results" hidden>No articles match. Try a different search or topic.</p>') if posts else '<div class="empty-state"><h2>Our articles are coming soon.</h2><p>In the meantime, explore the counselling services below or book a free discovery call.</p></div>'
 body=crumb([('Home','/'),('Insights',None)])+'<section class="resource-hero"><p class="eyebrow">CAREER MOMENTUM / INSIGHTS</p><h1>Clarity begins with a conversation.</h1><p>Practical guidance for students and families making education and career decisions.</p><a class="subtle-link" href="/feed.xml">Subscribe with RSS ↗</a></section><div class="resource-shell">'+filters+'<section class="guide-section"><h2>Explore our counselling services</h2><div class="guides">'+service_cards()+'</div></section></div>'
 return head('Career insights for students and parents','Career Momentum articles and practical guidance for school students and families. Explore subject choices, career paths and college planning.','/insights/',body,index=bool(posts) and not preview)
def article_page(p,posts,preview=False):
 toc=''.join(f'<li><a href="#section-{i}">{esc(s["heading"])}</a></li>' for i,s in enumerate(p['sections'],1))
 sections=''.join(f'<section><h2 id="section-{i}">{esc(s["heading"])}</h2>'+''.join(f'<p>{esc(par)}</p>' for par in s['paragraphs'])+'</section>' for i,s in enumerate(p['sections'],1))
 sources=''.join(f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer">{esc(s["label"])} ↗</a></li>' for s in p['sources'])
 other=[q for q in posts if q['slug']!=p['slug']]; other.sort(key=lambda q:q['topic']!=p['topic'])
 schema={'@context':'https://schema.org','@type':'BlogPosting','headline':p['title'],'description':p['summary'],'datePublished':p['date'],'dateModified':p['updated'],'author':{'@type':'Person','name':p['author'],'url':BASE+'/#about'},'publisher':{'@type':'Organization','name':NAME,'url':BASE},'mainEntityOfPage':BASE+url(p),'image':BASE+'/assets/og-banner.jpg'}
 body=crumb([('Home','/'),('Insights','/insights/'),(p['title'],None)])+f'<div class="article-layout"><article class="article-body"><p class="eyebrow">{esc(p["topic"])}</p><h1>{esc(p["title"])}</h1><p class="article-deck">{esc(p["summary"])}</p><p class="byline">By <a href="/#about">{esc(p["author"])}</a> · <time datetime="{p["date"]}">{iso(date(p["date"]))}</time> · {minutes(p)} min read</p>'+ (f'<p class="meta">Updated <time datetime="{p["updated"]}">{iso(date(p["updated"]))}</time></p>' if p['updated']!=p['date'] else '')+( '<p class="draft-banner">PREVIEW — not approved for publication</p>' if preview else '')+f'<div class="toc"><h2>On this page</h2><ol>{toc}</ol></div>{sections}<section><h2>Sources & further reading</h2><ul class="sources">{sources}</ul></section><aside class="callout"><h2>Need help thinking through your options?</h2><p>Discuss your situation in an initial discovery call.</p><a class="button" href="/#book">Book a free call</a></aside></article><aside class="article-side"><p class="eyebrow">EXPLORE NEXT</p><div class="guides">{service_cards()}</div></aside></div>'+ ('<div class="resource-shell guide-section"><h2>Related insights</h2><div class="posts">'+cards(other[:2])+'</div></div>' if other else '')
 return head(p['title'],p['summary'],url(p),body,schema,index=not preview,article=True)
def service_page(s):
 key,title,audience,desc,sections=s
 blocks=''.join(f'<section><h2>{esc(h)}</h2><p>{esc(p)}</p></section>' for h,p in sections)
 body=crumb([('Home','/'),('Services','/#services'),(title,None)])+f'<div class="article-layout"><article class="article-body"><p class="eyebrow">{esc(audience)}</p><h1>{esc(title)}</h1><p class="article-deck">{esc(desc)}</p>{blocks}<aside class="callout"><h2>Start with a free discovery call</h2><p>Share what you want clarity on, and discuss whether further guidance is appropriate.</p><a class="button" href="/#book">Request a callback</a></aside></article><aside class="article-side"><p class="eyebrow">MORE RESOURCES</p><div class="guides">{service_cards()}</div><a class="subtle-link" href="/insights/">Browse insights →</a></aside></div>'
 return head(title,desc,'/'+key+'/',body)
def write(root,rel,data):
 path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(data+'\n',encoding='utf-8')
def build(root=ROOT,preview=None):
 root=pathlib.Path(root)
 posts=[load(p) for p in sorted((ROOT/'content/published').glob('*.json'))]
 if preview:
  p=load(pathlib.Path(preview),True);posts=[x for x in posts if x['slug']!=p['slug']]+[p]
 if len({p['slug'] for p in posts})!=len(posts): raise ValueError('Duplicate article slugs')
 posts.sort(key=lambda p:(p['date'],p['slug']),reverse=True)
 outputs={'insights/index.html':insight_page(posts,bool(preview))}
 for p in posts: outputs['insights/'+p['slug']+'/index.html']=article_page(p,posts,bool(preview))
 for s in SERVICES: outputs[s[0]+'/index.html']=service_page(s)
 urls=['/']+['/'+s[0]+'/' for s in SERVICES]+ (['/insights/']+[url(p) for p in posts] if posts and not preview else [])
 sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
 for path in urls:
  u=ET.SubElement(sitemap,'url');ET.SubElement(u,'loc').text=BASE+path
  for p in posts:
   if path==url(p): ET.SubElement(u,'lastmod').text=p['updated']
 rss=ET.Element('rss',version='2.0');ch=ET.SubElement(rss,'channel')
 for k,v in [('title',NAME+' Insights'),('link',BASE+'/insights/'),('description','Practical career guidance for students and parents.'),('language','en-in')]:ET.SubElement(ch,k).text=v
 for p in ([] if preview else posts):
  i=ET.SubElement(ch,'item')
  for k,v in [('title',p['title']),('link',BASE+url(p)),('guid',BASE+url(p)),('description',p['summary']),('category',p['topic']),('pubDate',format_datetime(dt.datetime.combine(date(p['date']),dt.time(),tzinfo=dt.timezone.utc)))]:ET.SubElement(i,k).text=v
 outputs['sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(sitemap,encoding='unicode')
 outputs['feed.xml']='<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding='unicode')
 # Explicit file manifest ensures stale unpublishing removes only generated article files within known directories.
 manifest=root/'insights/.generated.json'
 if manifest.exists():
  old=json.loads(manifest.read_text(encoding='utf-8'))
  for file in old:
   if re.fullmatch(r'insights/[a-z0-9]+(?:-[a-z0-9]+)*/index\.html',file) and file not in outputs:
    target=root/file
    target.unlink(missing_ok=True)
    if target.parent.exists() and not any(target.parent.iterdir()):target.parent.rmdir()
 outputs['insights/.generated.json']=json.dumps(sorted(k for k in outputs if k.startswith('insights/')),indent=2)
 homepage=root/'index.html'
 if homepage.exists():
  markup=homepage.read_text(encoding='utf-8')
  start,end='<!-- BEGIN GENERATED INSIGHTS -->','<!-- END GENERATED INSIGHTS -->'
  if markup.count(start)!=1 or markup.count(end)!=1: raise ValueError('Homepage insights markers missing or duplicated')
  latest='<div class="posts">'+cards(posts[:3])+'</div>' if posts else '<div class="guides">'+service_cards()+'</div>'
  outputs['index.html']=markup.split(start)[0]+start+'\n    '+latest+'\n    '+end+markup.split(end)[1].rstrip()
 for rel,data in outputs.items():write(root,rel,data)
 return posts
def main():
 a=argparse.ArgumentParser();a.add_argument('--preview',type=pathlib.Path);a.add_argument('--output',type=pathlib.Path);opt=a.parse_args()
 if bool(opt.preview)!=bool(opt.output):a.error('--preview requires --output to isolate drafts')
 if opt.preview:
  out=opt.output.resolve()
  if out==ROOT or ROOT in out.parents or out.exists():a.error('Preview output must be a fresh directory outside repository')
  out.mkdir(parents=True)
  for rel in ['index.html','404.html','robots.txt','css','js','assets']:
   source=ROOT/rel
   if source.is_dir():shutil.copytree(source,out/rel)
   else:shutil.copyfile(source,out/rel)
  (out/'robots.txt').write_text('User-agent: *\nDisallow: /\n',encoding='utf-8')
  build(out,opt.preview)
  print('Isolated noindex draft preview:',out)
 else: print(f'Built {len(build())} approved articles, 3 service pages, feed and sitemap.')
if __name__=='__main__':main()
