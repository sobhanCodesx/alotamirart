#!/usr/bin/env python3
"""One-time approved editorial publication. No application deployment."""
import base64, json, os, re, sys
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
p=json.loads((ROOT/'editorial/izeh-boiler-20261215.json').read_text(encoding='utf-8'))
slug='boiler-repair-izeh'
phone='09933493049'
keyword='بهترین تعمیرکار پکیج در ایذه'
html=p['content']
assert html.startswith('<p>') and '<h1' not in html.lower() and phone in html
assert len(re.sub('<[^>]+>',' ',html).split())>=1400
assert len(set(re.findall(r'href="https://'+re.escape(p['domain'])+r'/[^"]+"',html)))>=2

def cover():
    w,h=1120,630
    alo=p['site']=='alo'
    bg=(13,43,82) if alo else (14,53,68)
    accent=(255,161,39) if alo else (240,195,48)
    pale=(239,246,252)
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h
        d.line((0,y,w,y),fill=tuple(min(255,int(c+t*18)) for c in bg))
    d.polygon([(0,0),(390,0),(490,h),(0,h)],fill=(224,234,240))
    d.polygon([(365,0),(395,0),(515,h),(485,h)],fill=accent)
    d.rounded_rectangle((52,63,342,495),25,fill=(247,250,252),outline=(126,154,174),width=5)
    d.rounded_rectangle((77,96,317,206),15,fill=(226,234,240),outline=(171,188,202),width=2)
    d.rounded_rectangle((126,126,267,168),8,fill=bg)
    d.text((197,146),'42°C',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26),fill=(166,239,211),anchor='mm')
    for x in (109,284):
        d.ellipse((x-13,173,x+13,199),fill=(173,187,200),outline=(93,113,133),width=2)
    for y in range(230,287,13):
        d.rounded_rectangle((88,y,306,y+4),2,fill=(209,222,230))
    # Stylized service illustration: heating coil and pipes, not technical instructions.
    d.rounded_rectangle((80,310,315,459),12,fill=(30,65,94))
    d.ellipse((103,330,202,429),outline=accent,width=12)
    d.arc((116,343,189,416),25,305,fill=(232,242,249),width=7)
    d.rounded_rectangle((223,333,285,433),10,fill=(121,158,178))
    for x in (110,161,213,265):
        d.line((x,495,x,547),fill=(129,105,84),width=12)
        d.ellipse((x-11,509,x+11,531),fill=accent)
    def f(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
    def rtl(s,x,y,n,color): d.text((x,y),s,font=f(n),fill=color,anchor='ra',direction='rtl')
    rtl(p['brand'],1068,42,35,pale)
    d.line((535,107,1068,107),fill=accent,width=4)
    rtl('بهترین تعمیرکار پکیج',1068,150,45,pale)
    d.rounded_rectangle((535,225,1071,320),20,fill=accent)
    rtl('در ایذه',1041,233,65,bg)
    rtl('سرویس و عیب‌یابی تخصصی',1068,355,31,pale)
    rtl('هماهنگی با اپراتور',1068,413,29,pale)
    d.rounded_rectangle((535,475,1071,551),18,fill=pale)
    d.text((803,513),phone,font=f(45),anchor='mm',fill=bg)
    d.text((1070,590),p['domain'],font=f(23),anchor='ra',fill=pale)
    for q in (85,75,65,55,45,35,25,15):
        out=BytesIO();im.save(out,'WEBP',quality=q,method=6);raw=out.getvalue()
        if len(raw)<=30000:
            print('COVER_BYTES',len(raw),flush=True)
            return base64.b64encode(raw).decode('ascii')
    raise RuntimeError('Image exceeds 30 KB')

def norm(s):
    return str(s).replace('ي','ی').replace('ك','ک').replace('\u200c',' ')

def similar(title):
    t=norm(title)
    return 'پکیج' in t and 'ایذه' in t

def choose_category(categories,key):
    candidates=[c for c in categories if 'پکیج' in norm(c.get(key,''))]
    if not candidates: raise RuntimeError('No existing boiler category; no unrelated category selected')
    candidates.sort(key=lambda c:(len(norm(c[key])),int(c['id'])))
    print('CATEGORY',candidates[0]['id'],candidates[0][key],flush=True)
    return int(candidates[0]['id'])

if p['site']=='alo':
    from mcp_content_job import tool,create_content_with_optional_field_fallback
    found=tool('find_content',{'type':'article','slug':slug})['record']
    if found:
        if int(found.get('status',0))==1 and found.get('title')==p['title'] and phone in found.get('content','') and found.get('img'):
            print('ALREADY_PUBLISHED',f"https://alotamiratchi.ir/post/{found['id']}/{slug}");sys.exit(0)
        raise RuntimeError('Existing exact slug; refusing to overwrite or duplicate')
    recent=tool('list_articles',{'limit':50})['articles']
    if any(similar(x['title']) for x in recent): raise RuntimeError('Potential matching Izeh boiler article; refusing duplicate')
    categories=tool('list_article_categories',{})['categories']
    print('ARTICLE_CATEGORIES',[(c['id'],c['title']) for c in categories],flush=True)
    if any('پکیج' in norm(c['title']) for c in categories):
        category=choose_category(categories,'title')
    else:
        general=[c for c in categories if norm(c['title']).strip() in ('تعمیرات لوازم خانگی','تعمیر لوازم خانگی','خدمات تعمیرات لوازم خانگی','خدمات تعمیرات','مقالات عمومی','عمومی','مقالات','آموزش تعمیرات','خدمات')]
        if general:
            category=int(general[0]['id']);print('GENERAL_CATEGORY',category,general[0]['title'],flush=True)
        else:
            new=tool('create_content',{'type':'category','fields':{'title':'تعمیرات پکیج'},'confirm_public':True})['record']
            if new.get('title')!='تعمیرات پکیج':raise RuntimeError('Category not verified')
            category=int(new['id']);print('BOILER_CATEGORY_CREATED',category,flush=True)
    fields={'title':p['title'],'slug':slug,'content':html,'description':p['summary'],'keyword':keyword,'tags':'تعمیر پکیج ایذه,سرویس پکیج دیواری,تعمیرکار پکیج ایذه','contact_number':phone,'post_id':category}
    item=create_content_with_optional_field_fallback('article',fields,{'image_base64':cover()})['record']
    aid=int(item['id']);print('DRAFT_CREATED',aid,flush=True)
    if not item.get('img'):raise RuntimeError('Missing featured image')
    tool('set_content_published',{'type':'article','id':aid,'published':True,'confirm':True})
    verified=tool('get_content',{'type':'article','id':aid})['record']
    if int(verified.get('status',0))!=1 or not verified.get('img') or phone not in verified.get('content','') or verified.get('slug')!=slug:raise RuntimeError('Publication verification failed')
    print('PUBLISHED_ARTICLE_ID',aid);print('PUBLISHED_URL',f'https://alotamiratchi.ir/post/{aid}/{slug}');print('PUBLISH_VERIFIED_OK')
else:
    from rad_content import request
    token=os.environ['RAD_CONTENT_TOKEN']
    def call(a):return request(a,token)
    caps=call({'action':'capabilities'})
    if not caps.get('create_articles'):raise RuntimeError('Site cannot create articles')
    offset=0
    while offset is not None:
        result=call({'action':'list_articles','offset':offset})
        for x in result['articles']:
            if x.get('slug')==slug:
                existing=call({'action':'get_article','id':int(x['id']),'expected_slug':slug})
                article=existing['article']
                if article.get('status')=='active' and article.get('title')==p['title'] and phone in article.get('content','') and article.get('cover_image'):
                    print('ALREADY_PUBLISHED',existing.get('public_url'));sys.exit(0)
                raise RuntimeError('Existing matching slug; refusing overwrite')
            if similar(x.get('title','')):raise RuntimeError('Potential duplicate Izeh boiler article')
        offset=result['next_offset']
    categories=call({'action':'categories'})['categories']
    category=choose_category(categories,'name')
    image=call({'action':'upload_image','content_base64':cover()})['image']
    fields={'title':p['title'],'slug':slug,'summary':p['summary'],'content':html,'category_id':category,'cover_image':image['filename'],'tags':['تعمیر پکیج ایذه','سرویس پکیج دیواری','تعمیرکار پکیج ایذه']}
    created=call({'action':'create_article','operation_key':'rad-izeh-boiler-20261215-create','fields':fields})
    aid=int(created['article']['id']);print('DRAFT_CREATED',aid,flush=True)
    call({'action':'update_article','operation_key':'rad-izeh-boiler-20261215-publish','id':aid,'expected_slug':slug,'expected_revision':created['revision'],'fields':{'status':'active'}})
    verified=call({'action':'get_article','id':aid,'expected_slug':slug})
    article=verified['article']
    if article['status']!='active' or article['cover_image']!=image['filename'] or phone not in article['content']:raise RuntimeError('Publication verification failed')
    print('PUBLISHED_ARTICLE_ID',aid);print('PUBLISHED_URL',verified['public_url']);print('PUBLISH_VERIFIED_OK')
