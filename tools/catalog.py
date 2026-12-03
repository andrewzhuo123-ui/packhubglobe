"""Build the verified merchant catalog inside the existing static site."""
from urllib.parse import quote
from math import ceil

catalog_data = ROOT / 'content/alibaba-catalog'
catalog_queue = json.loads((catalog_data / 'detail-queue.json').read_text())
catalog_inventory = json.loads((catalog_data / 'inventory.json').read_text())
catalog_selection = json.loads((catalog_data / 'selected.json').read_text())
catalog_images = {p['id']: p for p in json.loads((catalog_data / 'images.json').read_text())}
catalog_item_paths=json.loads((catalog_data/'item-paths.json').read_text())
catalog_records = {}
catalog_missing = []
for source in catalog_queue:
 detail_file = catalog_data / 'details' / (source['id'] + '.json')
 image = catalog_images.get(source['id'], {})
 if not detail_file.exists() or 'error' in image:
  catalog_missing.append(source['id']);continue
 detail = json.loads(detail_file.read_text())
 if detail['id'] != source['id'] or not detail.get('attributes'):
  catalog_missing.append(source['id']);continue
 catalog_records[source['id']] = dict(source=source, detail=detail, image=image)
if catalog_missing:
 raise ValueError(f'Catalog publication blocked: {len(catalog_missing)} incomplete products')

def catalog_slug(text):
 return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

catalog_names = {
 '951346153': 'Featured packaging', '917683989': 'Sample packaging ideas',
 '920016676': 'Mailer & shipping boxes', '950338332': 'Kraft shipping boxes',
 '950338333': 'Printed shipping boxes', '951398518': 'Tear-strip boxes',
 '951662766': 'Protective shipping boxes', '919910675': 'Paper bags',
 '952968758': 'Paper shopping bags', '952857851': 'Paper mailing bags',
 '803631155': 'Gift boxes', '953980869': 'Magnetic boxes',
 '953294826': 'Drawer boxes', '954034112': 'Lid & base boxes',
 '952891404': 'Paper tubes', '954038904': 'Specialty gift boxes',
 '921840222': 'Clothing packaging', '953294833': 'Poly bags',
 '954067551': 'Zipper bags', '954072335': 'Poly mailing bags',
 '954038909': 'Underwear boxes', '952983140': 'Hang tags & strings',
 '803708590': 'Cosmetic packaging', '810538305': 'Food packaging',
 '920318966': 'Sushi packaging boxes', '953304411': 'Cardboard displays',
 '920803216': 'Tea packaging', '920793609': 'Candle packaging',
 '807897313': 'Cards & booklets', '803759676': 'Stickers & labels',
 '919632767': 'Pouches', '0': 'More packaging ideas'
}
catalog_groups = {g['id']: dict(g, public_name=catalog_names[g['id']],
 slug=catalog_slug(catalog_names[g['id']])) for g in catalog_inventory
 if catalog_selection[g['id']]}

def catalog_attr(record, *names):
 for name in names:
  values = [a['value'].strip() for a in record['detail']['attributes']
            if a.get('name', '').lower() == name.lower() and a.get('value')]
  if values:return values[0]
 return ''

def catalog_clean(text,label=''):
 text = re.sub(r'\b(?:FSC(?:[ -]Certified)?|Certified|Eco[ -]?Friendly|Sustainable|Recyclable|Recycl(?:e|ed)(?: Materials)?|Bio[ -]?degradable|Compostable|Food[ -]?Grade|High[ -]?Quality|Wholesale|Factory[ -]?Direct|Cheap|Hot Sale|Best[ -]?Seller|Luxury|Premium|Minimalist|Economically Priced)\b', '', text, flags=re.I)
 text = re.sub(r'\b(?:Finer(?: Packaging)?|Xiamen|China)\b', '', text, flags=re.I)
 text=re.sub(r'\b(?:Cutomized|Customezed|Customed)\b','Customized',text,flags=re.I)
 for pattern,value in [(r'\b(?:Panton|Partone)\b','Pantone'),(r'\b(?:Offest|Off-set)\b','Offset'),(r'\bCarboard\b','Cardboard'),(r'\bPrinitng\b','Printing'),(r'\bShap\b','Shape'),(r'\bVanishing\b','Varnishing'),(r'\bMatt\b','Matte'),(r'GlossyMatt','Gloss / matte')]:text=re.sub(pattern,value,text,flags=re.I)
 text=re.sub(r'\s+', ' ', text).strip(' ,-/')
 if not text:return ''
 if label=='Size' and not re.search(r'\d',text):return 'Custom size'
 if label=='Color' and re.search(r'custom|request',text,re.I):return 'Custom colors'
 if label=='Printing' and re.fullmatch(r"Customized|Customer Printing Requirement|Customers'?\s*requirements|Custom Printing Accept",text,re.I):return 'Custom printing'
 if label=='Structure / closure' and text.lower() in ['folders','others','custom','customized shape','custom shapes']:return 'Custom structure'
 if label=='Logo / branding' and re.search(r'custom|accept',text,re.I):return 'Custom logo'
 if label=='Insert / accessories' and text.lower()=='none':return 'No insert'
 if label=='Finish':text=re.sub(r'\bHot Galvanized\b,?\s*','',text,flags=re.I).strip(' ,')
 if ',' in text:text=', '.join(dict.fromkeys(part.strip() for part in text.split(',') if part.strip()))
 return text

def catalog_title(record):
 text=record['detail']['title'].lower()
 formats=[('Magnetic Vial Box',r'(?:vial|peptide).*magnetic|magnetic.*(?:vial|peptide)'),
 ('Magnetic Gift Box',r'magnetic'),('Drawer Gift Box',r'drawer|sliding|pull.out'),
 ('Lid & Base Gift Box',r'lid.{0,8}(?:base|bottom)|two.piece'),
 ('Paper Tube Box',r'paper tube|cylinder|cylindrical'),('Cardboard Display',r'pdq|counter.?display|display.?stand|floor.?display'),
 ('Paper Mailing Bag',r'(?=.*\bbags?\b).*(?:paper|kraft).*(?:mailer|mailing|postal)'),
 ('Paper Shopping Bag',r'paper.*bag|bag.*paper'),
 ('Zipper Bag',r'zip.?lock|zipper.*bag|bag.*zipper'),('Poly Mailing Bag',r'poly.*mailer|mailer.*poly'),
 ('Poly Bag',r'plastic.*bag|poly.*bag|garment.*bag'),('Packaging Pouch',r'pouch'),
 ('Hang Tag',r'hang.?tag'),('Printed Card',r'^(?!.*box).*\b(?:cards?|booklets?|brochures?)\b'),
 ('Printed Sticker',r'sticker'),('Product Label',r'^(?!.*box).*label'),
 ('Corrugated Mailer Box',r'corrugat|shipping|mailer|mailing'),
 ('Printed Carton',r'carton|folding|tuck|ste box|rte box'),('Gift Box',r'gift'),
 ('Product Packaging Box',r'box')]
 name=next((name for name,pattern in formats if re.search(pattern,text)),'Printed Packaging')
 applications=[('Serum',r'serum'),('Lipstick',r'lipstick'),('Lip Balm',r'lip balm'),
 ('Skincare',r'skin.?care|cream|lotion'),('Perfume',r'perfume|fragrance'),
 ('Essential Oils',r'essential oil|dropper'),('Soap',r'\bsoap\b'),
 ('Candles',r'candle'),('Jewelry',r'jewelry|jewellery'),('Apparel',r'clothing|apparel|garment|underwear|sock'),
 ('Bottles',r'bottle'),('Mugs',r'\bmug\b|coffee cup'),('Sushi',r'sushi'),
 ('Chocolate',r'chocolate'),('Tea',r'\btea\b'),('Bakery Products',r'cake|pastry|pastries|macaron')]
 application=next((name for name,pattern in applications if re.search(pattern,text)),'')
 material=catalog_attr(record,'Material Structure','Material','Paper Type').lower()
 prefix='Kraft' if 'kraft' in material and name in ['Corrugated Mailer Box','Paper Shopping Bag','Paper Mailing Bag'] else 'Custom'
 name=prefix+' '+name
 if application and application.lower() not in name.lower():name+=' for '+application
 return name

for product_id, record in catalog_records.items():
 record['name'] = catalog_title(record)
 record['reference'] = 'PHG-' + product_id
 record['path'] = '/catalog/' + catalog_slug(record['name'])[:90].rstrip('-') + '-' + product_id + '/'
 record['groups'] = [g for g in record['source']['groups'] if g in catalog_groups]
 if '953304411' in record['groups']:record['name']='Custom Cardboard Display'
 elif '952983140' in record['groups']:record['name']='Custom Printed Hang Tag'
 elif '807897313' in record['groups']:
  raw=record['detail']['title'].lower()
  if 'dust cover' in raw:record['name']='Custom Candle Dust Covers'
  elif 'table tent' in raw:record['name']='Custom Printed Table Tent'
  elif 'sleeve' in raw:record['name']='Custom Paper Packaging Sleeve'
 record['path']=catalog_item_paths[product_id]
 record['facts'] = []
 for label, names in [('Material', ('Material Structure','Material','Paper Type','Plastic Type')),
                       ('Size', ('Size',)), ('Printing' if catalog_attr(record,'Printing') else 'Print / finish', ('Printing','Printing Handling','Surface Handling'))]:
  value = catalog_clean(catalog_attr(record, *names),label)
  if label=='Material' and value.lower() in ['custom','others','other','cardboard box']:value=catalog_clean(catalog_attr(record,'Paper Type','Plastic Type'),label)
  if value and not re.search(r'Finer|Xiamen|https?://',value,re.I):
   record['facts'].append((label,value))
 for label,names in [('Structure / closure',('Box Type','Bag Type','Sealing & Handle','Shape')),('Finish',('Surface Finish','Surface Treatment')),('Insert / accessories',('Liner type','Accessories')),('Color',('Color','Colors')),('Logo / branding',('Logo','Logo printing'))]:
  value=catalog_clean(catalog_attr(record,*names),label)
  if label=='Finish' and not re.search(r'finish|laminat|varnish|foil|stamp|emboss|deboss|coating|gloss|matte|\bUV\b|print|textur|4C',value,re.I):continue
  if value and not re.search(r'Finer|Xiamen|https?://',value,re.I):record['facts'].append((label,value))
 record['family']='packaging-accessories' if product_profile(record) in ['label','print','display'] else 'bags' if product_profile(record) in ['bag','poly','pouch'] else 'paper-boxes'

# Verified source references join the existing catalog without changing its URLs.
pouch_data = ROOT / 'content/pouch-sources'
pouch_products = json.loads((pouch_data / 'products.json').read_text()) if (pouch_data / 'products.json').exists() else []
for group_id, label in [('pouch-stand-up','Stand-up pouches'), ('pouch-flat-bottom','Flat-bottom pouches'), ('pouch-side-gusset','Side-gusset pouches'), ('pouch-spout','Spout & refill pouches'), ('pouch-flat','Flat pouches & sachets'), ('pouch-specialty','Specialty flexible packaging')]:
 ids = [p['id'] for p in pouch_products if group_id in p['groups']]
 if ids:
  catalog_groups[group_id] = dict(id=group_id, public_name=label, slug=catalog_slug(label))
  catalog_selection[group_id] = ids
for record in pouch_products:
 catalog_records[record['id']] = record
 catalog_selection['919632767'].append(record['id'])

for source_file in ['luxopack-sources','finerpack-sources']:
 for record in json.loads((ROOT/'content'/source_file/'products.json').read_text()):
  catalog_records[record['id']]=record

exec(compile((ROOT/'tools/catalog_review.py').read_text(),str(ROOT/'tools/catalog_review.py'),'exec'))

FAMILIES={'paper-boxes':'Paper boxes','bags':'Bags & pouches','packaging-accessories':'Packaging accessories'}
def catalog_chat(record):
 return 'https://wa.me/8615105916426?text='+quote('Hello PackHubGlobe, I would like a quote for '+record['name']+' ('+record['reference']+').\nProduct: '+ORIGIN+record['path']+'\nQuantity: 500 pieces or more\nCustom size: \nLogo / printing: \nDelivery country: \nPlease advise the material, sample options and quotation.')

def family_nav(base):
 return '<nav class="family-nav" aria-label="Packaging families"><a href="/catalog/"'+(' aria-current="page"' if base=='/catalog/' else '')+'>All products</a>'+''.join('<a href="/catalog/'+slug+'/"'+(' aria-current="page"' if base=='/catalog/'+slug+'/' else '')+'>'+title+'</a>' for slug,title in FAMILIES.items())+'</nav>'

# Keep format navigation separate from secondary application/source collections.
CATALOG_NAV={
 'paper-boxes':(['920016676','folding-cartons','953980869','953294826','954034112','803631155'],['952891404','handle-carry-boxes','pillow-boxes','920318966']),
 'bags':(['pouch-stand-up','pouch-flat-bottom','pouch-spout','pouch-flat','952968758','952857851'],['pouch-side-gusset','pouch-specialty','953294833','954072335','gift-carry-bags','beverage-straw-pouches','bag-in-box','roll-bags-liners']),
 'packaging-accessories':(['807897313','952983140','803759676','packaging-sleeves','953304411','molded-pulp-inserts'],['candle-dust-covers','presentation-container-references'])
}
CATALOG_USES=['803708590','810538305','921840222','920793609','920803216']

def catalog_nav_link(group_id,base):
 group=catalog_groups[group_id]
 return '<a href="/catalog/'+group['slug']+'/"'+(' aria-current="page"' if base=='/catalog/'+group['slug']+'/' else '')+'>'+esc(group['public_name'])+' <span>'+str(len(catalog_selection[group_id]))+'</span></a>'

def catalog_navigation(base):
 result='<aside class="catalog-sidebar"><details class="catalog-browse" open><summary>Categories</summary><nav aria-label="Product categories"><a class="catalog-all" href="/catalog/">All products</a>'
 for family,(main,more) in CATALOG_NAV.items():
  active=base=='/catalog/'+family+'/' or any(base=='/catalog/'+catalog_groups[g]['slug']+'/' for g in main+more)
  result+='<details'+(' open' if active else '')+'><summary>'+FAMILIES[family]+'</summary><a href="/catalog/'+family+'/"'+(' aria-current="page"' if base=='/catalog/'+family+'/' else '')+'>All '+FAMILIES[family].lower()+'</a>'+''.join(catalog_nav_link(g,base) for g in main)
  if more:
   result+='<details class="catalog-more"'+(' open' if any(base=='/catalog/'+catalog_groups[g]['slug']+'/' for g in more) else '')+'><summary>More formats</summary>'+''.join(catalog_nav_link(g,base) for g in more)+'</details>'
  result+='</details>'
 result+='<details'+(' open' if any(base=='/catalog/'+catalog_groups[g]['slug']+'/' for g in CATALOG_USES) else '')+'><summary>By use</summary>'+''.join(catalog_nav_link(g,base) for g in CATALOG_USES)+'</details></nav></details></aside>'
 return result

def catalog_family_choices():
 descriptions={'paper-boxes':'Mailers, folding cartons and gift boxes.','bags':'Flexible pouches, shopping bags and mailing bags.','packaging-accessories':'Cards, labels, sleeves, inserts and displays.'}
 result='<section class="wrap catalog-family-choices" aria-labelledby="catalog-categories"><h2 id="catalog-categories">Browse packaging by category</h2>'
 for family,title in FAMILIES.items():
  records=[r for r in catalog_records.values() if r['family']==family]
  result+='<a class="catalog-family-choice" href="/catalog/'+family+'/"><h3>'+title+' <span aria-hidden="true">↗</span></h3><p>'+descriptions[family]+'</p><span>'+str(len(records))+' products</span></a>'
 return result+'</section>'

def catalog_fact_preview(value):
 parts=value.split(', ')
 if len(parts)>3:return ', '.join(parts[:3])+' +'+str(len(parts)-3)+' more'
 return value if len(value)<=95 else value[:95].rsplit(' ',1)[0]+'…'

def catalog_card(record,heading='h3',compact=False):
 image = record['image'];name = esc(record['name']);path = record['path']
 group = catalog_groups[record['groups'][0]]['public_name']
 facts = '<div class="moq-fact"><dt>MOQ</dt><dd>500 pieces</dd></div>'+''.join('<div><dt>'+label+'</dt><dd>'+esc(catalog_fact_preview(value))+'</dd></div>'
                 for label,value in record['facts'][:5])
 quote_control='<button class="quote-add" type="button" data-quote-ref="'+record['reference']+'" aria-pressed="false" aria-label="Add '+esc(record['name']+' '+record['reference'],quote=True)+' to quote basket">+ Quote</button>'
 if compact:
  return '<article class="catalog-card compact-card"><a class="catalog-photo" href="'+path+'"><img src="'+image['path']+'" alt="'+name+'" width="'+str(image['width'])+'" height="'+str(image['height'])+'" loading="lazy"></a><div class="catalog-copy"><p class="eyebrow">'+esc(group)+'</p><'+heading+'><a href="'+path+'">'+name+'</a></'+heading+'><p class="catalog-ref">'+record['reference']+'</p><p class="compact-moq">From 500 pieces</p><a class="textlink" href="'+path+'">View details ↗</a>'+quote_control+'</div></article>'
 return '<article class="catalog-card"><a class="catalog-photo" href="'+path+'"><img src="'+image['path']+'" alt="'+esc(record['name'],quote=True)+'" width="'+str(image['width'])+'" height="'+str(image['height'])+'" loading="lazy"></a><div class="catalog-copy"><p class="eyebrow">'+esc(group)+'</p><'+heading+'><a href="'+path+'">'+name+'</a></'+heading+'><dl class="catalog-facts">'+facts+'</dl><p class="catalog-ref">'+record['reference']+'</p><div class="catalog-actions"><a class="textlink" href="'+path+'">View details ↗</a>'+quote_control+button('Get a quote',qurl(record['name']+' · '+record['reference']))+'<a class="button chat-now" href="'+esc(catalog_chat(record),quote=True)+'" target="_blank" rel="noopener noreferrer">Chat now · WhatsApp</a></div></div></article>'

def catalog_pagination(base,page,total):
 if total<=1:return ''
 def url(n):return base if n==1 else base+'page-'+str(n)+'/'
 pages=sorted({1,total,*range(max(1,page-2),min(total,page+2)+1)})
 links=[]
 if page>1:links.append('<a rel="prev" href="'+url(page-1)+'">← Previous</a>')
 last=0
 for n in pages:
  if n>last+1:links.append('<span aria-hidden="true">…</span>')
  links.append('<a href="'+url(n)+'"'+(' aria-current="page"' if n==page else '')+'>'+str(n)+'</a>');last=n
 if page<total:links.append('<a rel="next" href="'+url(page+1)+'">Next →</a>')
 return '<nav class="catalog-pages" aria-label="Catalog pages">'+''.join(links)+'</nav>'

exec(compile((ROOT/'tools/catalog_buying.py').read_text(),str(ROOT/'tools/catalog_buying.py'),'exec'))

exec(compile((ROOT/'tools/hub_content.py').read_text(),str(ROOT/'tools/hub_content.py'),'exec'))

collection_copy=json.loads((ROOT/'content/catalog-collection-copy.json').read_text())

CATALOG_PAGE_SIZE=96;CATALOG_VISIBLE=24;LISTING_TOTALS={}
catalog_variant_data=json.loads((ROOT/'content/catalog-variants.json').read_text())
VARIANT_OF={v:g['canonical'] for g in catalog_variant_data['groups'] for v in g['variants']}
VARIANTS_BY={g['canonical']:g['variants'] for g in catalog_variant_data['groups']}
CATALOG_BY_PATH={r['path']:r for r in catalog_records.values()}
assert set(VARIANT_OF)|set(VARIANTS_BY)<=set(CATALOG_BY_PATH),'Unknown path in catalog-variants.json'

def catalog_listing(base,name,ids,all_products=False):
 # Design variants are reached from their representative page, not listed separately.
 ids=[id for id in ids if catalog_records[id]['path'] not in VARIANT_OF]
 total=ceil(len(ids)/CATALOG_PAGE_SIZE);LISTING_TOTALS[base]=total
 for page in range(1,total+1):
  path=base if page==1 else base+'page-'+str(page)+'/'
  group_id=next((key for key,g in catalog_groups.items() if base=='/catalog/'+g['slug']+'/'),None)
  description=collection_copy.get(base,collection_copy.get(group_id,''))
  if not description:raise ValueError('Missing collection copy: '+base)
  if page>1:description+=' Page '+str(page)+'.'
  body=intro('Product collection',('Custom packaging design catalog' if all_products else name)+'.',description,'<a href="/catalog/">Product collection</a>'+(' / '+esc(name) if not all_products else ''))
  if all_products and page==1:body+=catalog_family_choices()
  else:body+='<div class="wrap">'+family_nav(base)+'</div>'
  scope='family:'+base.split('/')[-2] if base.split('/')[-2] in FAMILIES else 'group:'+catalog_groups[group_id]['public_name'] if group_id else 'all'
  search_label='Search all products' if all_products else 'Search this category'
  formats=sorted({catalog_records[id]['format'] for id in ids})
  materials=[term for term in ['Kraft','Paperboard','Cardboard','Corrugated','PET','PE','BOPP','Nylon','Foil'] if any(re.search(r'\b'+term+r'\b',value,re.I) for id in ids for key,value in catalog_records[id]['facts'] if key in ['Material reference','Film reference'])]
  filters='<div class="ux-filters" hidden>'
  for ident,label,values in [('format','Packaging structure',formats),('material','Material reference',materials),('industry','Application',[v for v in ['Cosmetics & beauty','Apparel & fashion','Food & beverage','Jewelry & gifts','Electronics']])]:
   if 1<len(values)<=30:filters+='<label for="'+ident+'-filter">'+label+'<select id="'+ident+'-filter"><option value="">All '+label.lower()+'s</option>'+''.join('<option value="'+esc(value if ident in ['format','industry'] else value.lower(),quote=True)+'">'+esc(value.replace('-',' ').title() if ident=='format' else value)+'</option>' for value in values)+'</select></label>'
  filters+='</div>'
  batch=ids[(page-1)*CATALOG_PAGE_SIZE:page*CATALOG_PAGE_SIZE]
  product_cards=''.join(catalog_card(catalog_records[id],compact=True) for id in batch[:CATALOG_VISIBLE])
  if len(batch)>CATALOG_VISIBLE:product_cards+='<details class="ux-more-products"><summary>View '+str(len(batch)-CATALOG_VISIBLE)+' more product references on this page</summary><div class="catalog-grid">'+''.join(catalog_card(catalog_records[id],compact=True) for id in batch[CATALOG_VISIBLE:])+'</div></details>'
  body+='<section class="wrap catalog-layout" data-catalog-scope="'+esc(scope,quote=True)+'">'+catalog_navigation(base)+'<div class="catalog-results"><h2>Compare custom packaging designs</h2><div class="catalog-toolbar"><p>'+str(len(ids))+(' product' if len(ids)==1 else ' products')+' · Page '+str(page)+' of '+str(total)+'</p><div class="catalog-search" hidden><label for="catalog-search">'+search_label+'</label><input type="search" id="catalog-search" placeholder="Name, material or PHG reference" autocomplete="off" list="catalog-suggestions"><datalist id="catalog-suggestions"><option value="Corrugated mailer"><option value="Magnetic box"><option value="Stand-up pouch"><option value="Drawer box"></datalist><button type="button" id="catalog-clear">Clear</button></div></div><p id="catalog-search-status" class="smallnote" role="status" aria-live="polite"></p>'+filters+'<div class="catalog-grid" id="catalog-grid">'+product_cards+'</div>'+catalog_pagination(base,page,total)+'</div></section>'+(catalog_hub_guide(base) if page==1 else '')+catalog_buying_guide()+cta()
  listing_schema={'@type':'ItemList','name':name,'url':ORIGIN+path,'numberOfItems':len(ids),'itemListElement':[{'@type':'ListItem','position':(page-1)*CATALOG_PAGE_SIZE+i+1,'url':ORIGIN+catalog_records[id]['path'],'item':{'@type':'Product','name':catalog_records[id]['name'],'sku':catalog_records[id]['reference'],'url':ORIGIN+catalog_records[id]['path'],'image':ORIGIN+catalog_records[id]['image']['path'],'additionalProperty':[{'@type':'PropertyValue','name':k,'value':v} for k,v in [('MOQ','500 pieces')]+catalog_records[id]['facts'][:3]]}} for i,id in enumerate(batch)]}
  write(path,('Custom Packaging Catalog | MOQ 500 pcs' if all_products else name+' | Custom Packaging')+(' · Page '+str(page) if page>1 else '')+' | PackHubGlobe',('Browse '+str(len(ids))+' custom packaging references: '+('boxes, bags, pouches and accessories' if all_products else name.lower())+'. Compare structures and materials. MOQ 500 pieces; request a project quote.'+(' Page '+str(page)+'.' if page>1 else '')),body,[listing_schema,catalog_faq_schema(path)])

# Interleave source groups so the main collection opens with a varied range.
catalog_order=[]
catalog_pools=[list(ids) for id,ids in catalog_selection.items() if id in catalog_groups]
while any(catalog_pools):
 for pool in catalog_pools:
  if pool:
   id=pool.pop(0)
   if id not in catalog_order:catalog_order.append(id)
catalog_listing('/catalog/','Custom packaging collection',catalog_order,True)
for slug,title in FAMILIES.items():
 catalog_listing('/catalog/'+slug+'/',title,[id for id in catalog_order if catalog_records[id]['family']==slug])
for id,group in catalog_groups.items():
 catalog_listing('/catalog/'+group['slug']+'/',group['public_name'],catalog_selection[id])

for product_id, record in catalog_records.items():
 image=record['image'];reference=record['reference'];name=record['name']
 group=catalog_groups[record['groups'][0]]
 material_reference=next((value for label,value in record['facts'] if label in ['Material reference','Film reference','Other film reference']),'Material to confirm')
 description=name+' · '+reference+'. '+catalog_fact_preview(material_reference)+'. Custom sizes and artwork; MOQ 500 pieces. Confirm the final specification with your quote.'
 summary=name+' ('+reference+') is a custom '+record['format'].replace('-',' ')+' packaging reference. Material starting point: '+catalog_fact_preview(material_reference)+'. Review dimensions, artwork and requested features around your product and packing method. Orders start at 500 pieces; confirm quantity per design, samples and the final construction in your quotation.'
 visual='<figure class="catalog-product-image"><a href="'+image['path']+'" target="_blank" rel="noopener noreferrer"><img src="'+image['path']+'" alt="'+esc(name,quote=True)+'" width="'+str(image['width'])+'" height="'+str(image['height'])+'" fetchpriority="high"></a></figure>'
 quick=[('Packaging style',next((v for k,v in record['facts'] if k=='Format reference'),group['public_name']))]
 for label,keys in [('Material reference',['Material reference','Film reference','Other film reference']),('Custom dimensions',['Dimensions reference']),('Printing & finishes',['Printing options','Print / finish options']),('Applications',['Application'])]:
  value=next((v for k,v in record['facts'] if k in keys),'Confirm for your project')
  quick.append((label,catalog_fact_preview(value)))
 quick.append(('Quantity','Quantity per design; confirm in your quotation'))
 gallery=[image]+record.get('gallery',[])
 if len(gallery)>1:visual='<div>'+visual+'<div class="ux-thumbs">'+''.join('<a href="'+im['path']+'" aria-label="Open product view '+str(i+1)+'"><img src="'+im['path']+'" alt="'+esc(name+' reference view '+str(i+1),quote=True)+'" width="72" height="72" loading="lazy"></a>' for i,im in enumerate(gallery))+'</div></div>'
 body=detailhero(group['public_name'],esc(name),esc(summary),visual,name+' · '+reference,'<a href="/catalog/">Product collection</a> / <a href="/catalog/'+group['slug']+'/">'+esc(group['public_name'])+'</a>',facts=quick)
 rows=[('Minimum order quantity','500 pieces')]+list(record['facts'])
 body+='<section class="section wrap product-details"><div><h2>Product details.</h2>'+specs(rows)+'<p class="smallnote">These are reference specifications. Confirm the material, dimensions, finish and sample for your order. MOQ: 500 pieces. Images show design references. Branded contents are not supplied; printed claims do not verify the order specification.</p></div><aside class="help-note"><h3>Make this packaging yours.</h3><p>Share your product dimensions, quantity per design, artwork and delivery country. Include reference '+reference+' in your enquiry.</p><div class="actions">'+button('Request a quote',qurl(name+' · '+reference))+'<a class="textlink" href="https://wa.me/8615105916426?text='+catalog_chat(record).split('?text=',1)[1]+'" target="_blank" rel="noopener noreferrer">Discuss on WhatsApp ↗</a></div><button class="quote-add" type="button" data-quote-ref="'+reference+'" aria-pressed="false">+ Add to quote basket</button><a class="textlink" href="/guides/packaging-quote-checklist/">Prepare your specification</a></aside></section>'
 if record.get('review_note'):
  body+='<section class="section wrap"><h2>Points to confirm for this reference.</h2><p>'+esc(record['review_note'])+'</p></section>'
 if record.get('gallery'):
  body+='<section class="section wrap"><h2>Additional design references.</h2><p>Compare these views with the main reference. Confirm the supplied components, dimensions and construction for your order.</p><div class="catalog-grid">'+''.join('<figure class="catalog-product-image"><a href="'+im['path']+'" target="_blank" rel="noopener noreferrer"><img src="'+im['path']+'" alt="'+esc(name+' · additional reference '+str(i+1),quote=True)+'" width="'+str(im['width'])+'" height="'+str(im['height'])+'" loading="lazy"></a><figcaption>'+esc(reference+' · additional design reference '+str(i+1))+'</figcaption></figure>' for i,im in enumerate(record['gallery']))+'</div></section>'
 technical=product_editorial(record,rows)
 technical=re.sub(r'<section id="([^"]+)"><h2>([^<]*)</h2><p>([^<]*)</p></section>',lambda match:'<section id="'+match[1]+'"><details class="ux-technical-details"><summary><h2>'+match[2]+'</h2></summary><p>'+match[3]+'</p></details></section>',technical)
 body+=technical
 own_group={VARIANT_OF.get(record['path'],record['path'])}|set(VARIANTS_BY.get(VARIANT_OF.get(record['path'],record['path']),[]))
 related_pool=[r for id,r in catalog_records.items() if r['path'] not in own_group and r['path'] not in VARIANT_OF and r['format']==record['format']]
 if len(related_pool)<3:related_pool.extend(r for id,r in catalog_records.items() if r['path'] not in own_group and r['path'] not in VARIANT_OF and r['family']==record['family'] and r not in related_pool)
 application=next((v for k,v in record['facts'] if k=='Application'),'')
 related_items=sorted(related_pool,key=lambda r:(r['format']==record['format'],bool(application) and any(k=='Application' and v==application for k,v in r['facts']),len(set(r['groups'])&set(record['groups']))),reverse=True)[:3]
 body+='<section class="section wrap"><h2>Compare related product references.</h2><div class="catalog-grid related-products">'+''.join(catalog_card(r,'h3',compact=True) for r in related_items)+'</div></section>'
 if record['path'] in VARIANTS_BY:
  variants=[CATALOG_BY_PATH[v] for v in VARIANTS_BY[record['path']]]
  body+='<section class="section wrap" id="design-variants"><h2>Design variants of this style.</h2><p>These '+str(len(variants))+' references share the specification above and differ in printed design, color or size reference. Quote any of them with the same brief; confirm the final artwork and dimensions for your order.</p><div class="catalog-grid variant-products">'+''.join(catalog_card(v,'h3',compact=True) for v in variants)+'</div></section>'
 elif record['path'] in VARIANT_OF:
  main_style=CATALOG_BY_PATH[VARIANT_OF[record['path']]]
  CANONICAL_OVERRIDE[record['path']]=main_style['path']
  body+='<section class="section wrap" id="design-variants"><h2>Part of a design-variant set.</h2><p>This reference shares its specification with <a href="'+main_style['path']+'">'+esc(main_style['name'])+' · '+main_style['reference']+'</a>, which lists every design variant of the style. Use either reference in your enquiry.</p></section>'
 body+=companion_links(record)+catalog_format_links(record)
 body+='<section class="section softbg"><div class="wrap"><h2>Explore related packaging.</h2><div class="related-links"><a href="/catalog/'+record['family']+'/">'+FAMILIES[record['family']]+'</a>'+''.join('<a href="/catalog/'+catalog_groups[g]['slug']+'/">'+esc(catalog_groups[g]['public_name'])+'</a>' for g in record['groups'])+'</div></div></section>'+cta()
 schema={'@type':'Product','name':name,'sku':reference,'url':ORIGIN+record['path'],'image':ORIGIN+image['path'],'description':description,'brand':{'@id':ORIGIN+'/#brand'},'category':group['public_name'],'additionalProperty':[{'@type':'PropertyValue','name':label,'value':value} for label,value in rows]}
 write(record['path'],name+' · '+reference+' | PackHubGlobe',description,body,[schema],breadcrumb=[('/catalog/','Product collection'),('/catalog/'+group['slug']+'/',group['public_name']),(record['path'],name+' · '+reference)])

# Route inventory is generated from the same data, while preserving the original page plan.
map_file=ROOT/'content/page-map.csv'
with map_file.open(encoding='utf-8-sig',newline='') as stream:
 reader=csv.DictReader(stream);fields=reader.fieldnames;planned=[r for r in reader if '/catalog/' not in r['url']]
for path,title,description in PAGES:
 if path.startswith('/catalog/') and path not in CANONICAL_OVERRIDE:
  planned.append(dict(zip(fields,[ORIGIN+path,title,'/catalog/',title.split(' | ')[0],'P1','Catalog','implemented','Merchant product page captured 2026-10-16'])))
with map_file.open('w',encoding='utf-8-sig',newline='') as stream:
 writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(planned)

# Small search index uses only the curated public fields; original metadata remains in content/.
search=[{'name':r['name'],'reference':r['reference'],'path':r['path'],'image':r['image']['path'],'family':r['family'],'format':r['format'],'srcset':', '.join(url+' '+str(width)+'w' for url,width in RESPONSIVE.get(r['image']['path'],[])),'gallery':[im['path'] for im in r.get('gallery',[])],'imageWidth':r['image']['width'],'imageHeight':r['image']['height'],'chat':catalog_chat(r),'searchText':' '.join(value for label,value in r['facts']),'facts':[['MOQ','500 pieces']]+[(label,catalog_fact_preview(value)) for label,value in r['facts'][:5]],'groups':[catalog_groups[g]['public_name'] for g in r['groups']],**({'variantOf':VARIANT_OF[r['path']]} if r['path'] in VARIANT_OF else {})} for r in catalog_records.values()]
(ROOT/'assets/catalog-index.json').write_text(json.dumps(search,ensure_ascii=False))
(catalog_data/'publication.json').write_text(json.dumps({'products':len(catalog_records),'groups':{id:{'name':g['public_name'],'published':len(catalog_selection[id]),'candidates':len(json.loads((catalog_data/'listings.json').read_text()).get(id, catalog_selection[id]))} for id,g in catalog_groups.items()},'public_paths':[p[0] for p in PAGES if p[0].startswith('/catalog/')]},indent=2))

# Pagination moved from 24 to 96 products per page. Every superseded page URL, including earlier
# redirects, points to the page that now holds the products it listed (or the collection base).
legacy_pages=set(json.loads((ROOT/'content/catalog-legacy-pagination.json').read_text()))
legacy_pages|=set(json.loads((ROOT/'content/catalog-redirects.json').read_text()))
pagination_redirects={}
for old in sorted(legacy_pages):
 match=re.fullmatch(r'(/catalog/(?:[^/]+/)?)page-(\d+)/',old)
 if not match:continue
 base,number=match[1],int(match[2])
 total=LISTING_TOTALS.get(base,1)
 if number<=total:continue
 new=min(total,(number-1)*24//CATALOG_PAGE_SIZE+1)
 pagination_redirects[old]=base if new<=1 else base+'page-'+str(new)+'/'
(ROOT/'content/catalog-redirects.json').write_text(json.dumps(pagination_redirects,indent=2)+'\n')
htaccess=(ROOT/'.htaccess').read_text()
start='# Keep superseded catalog pagination URLs usable after the product review.\n';end='# Build sources and Git metadata are not public site content.\n'
rules=''.join('RewriteRule ^'+re.escape(old.lstrip('/'))+'$ '+new+' [R=301,L,NE]\n' for old,new in pagination_redirects.items())
head,rest=htaccess.split(start,1);_,tail=rest.split(end,1)
(ROOT/'.htaccess').write_text(head+start+rules+end+tail)
