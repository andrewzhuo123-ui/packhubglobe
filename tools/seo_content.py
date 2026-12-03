"""Shared body copy and contextual links for product formats, families and industries.

Copy describes what a buyer should specify and review. It does not state prices,
certifications, test results or performance; those belong to the written quotation.
"""
import importlib.util as _ilu
def _load(name,file):
 spec=_ilu.spec_from_file_location(name,ROOT/file);module=_ilu.module_from_spec(spec);spec.loader.exec_module(module);return module
SEO_PRODUCTS=_load('packhub_products_seo','content/products.py').PRODUCTS
SEO_INDUSTRIES=_load('packhub_collections_seo','content/collections.py').INDUSTRIES
SEO_FAMILY_NAMES={'custom-boxes':'Custom boxes','paper-bags':'Paper bags','flexible-pouches':'Flexible pouches','plastic-bags':'Plastic bags','cards-tags':'Cards & hang tags','stickers-labels':'Stickers & labels'}
SEO_FORMAT_NAMES={family+'/'+row[0]:row[1] for family,rows in SEO_PRODUCTS.items() for row in rows}
SEO_INDUSTRY_NAMES={row[0]:row[1] for row in SEO_INDUSTRIES}
SEO_FORMAT_INDUSTRIES={}
for _row in SEO_INDUSTRIES:
 for _link in _row[6]:SEO_FORMAT_INDUSTRIES.setdefault(_link,[]).append(_row[0])

# Catalog structure codes mapped to the format page that explains how to specify them.
CATALOG_FORMAT_PAGES={'rigid':'custom-boxes/rigid-boxes','carton':'custom-boxes/folding-cartons','mailer':'custom-boxes/mailer-boxes','food-box':'custom-boxes/window-boxes','carry-box':'custom-boxes/folding-cartons','pillow':'custom-boxes/folding-cartons','display':'custom-boxes/display-boxes','sleeve':'custom-boxes/packaging-sleeves','pulp-insert':'custom-boxes/box-inserts','stand-up':'flexible-pouches/stand-up-pouches','spout':'flexible-pouches/spout-pouches','drink-pouch':'flexible-pouches/spout-pouches','flat-bottom':'flexible-pouches/flat-bottom-pouches','flat':'flexible-pouches/three-side-seal-pouches','side-gusset':'flexible-pouches/side-gusset-bags','roll-bag':'flexible-pouches/printed-rollstock','specialty':'flexible-pouches/stand-up-pouches','bag-in-box':'flexible-pouches/spout-pouches','paper-mailer':'paper-bags/paper-mailing-bags','paper-bag':'paper-bags/kraft-paper-bags','carry-bag':'plastic-bags/shopping-bags','poly':'plastic-bags/resealable-bags','poly-mailer':'plastic-bags/poly-mailers','print':'cards-tags/insert-cards','label':'stickers-labels/roll-labels'}
CATALOG_FAMILY_PAGES={'paper-boxes':'custom-boxes','bags':'flexible-pouches','packaging-accessories':'cards-tags'}

def seo_link(path,label):return '<a href="'+path+'">'+esc(label)+'</a>'
def seo_format_link(key):return seo_link('/products/'+key+'/',SEO_FORMAT_NAMES[key])
def seo_industry_link(slug):return seo_link('/industries/'+slug+'/',SEO_INDUSTRY_NAMES[slug])

def catalog_format_links(record):
 """Body links from a catalog reference to its format guide, family and industries."""
 key=CATALOG_FORMAT_PAGES.get(record['format'])
 family=key.split('/')[0] if key else CATALOG_FAMILY_PAGES.get(record['family'],'custom-boxes')
 links=[]
 if key:links.append(seo_format_link(key))
 links.append(seo_link('/products/'+family+'/',SEO_FAMILY_NAMES[family]))
 industries=SEO_FORMAT_INDUSTRIES.get(key,[]) if key else []
 if not industries:industries=[s for k,v in SEO_FORMAT_INDUSTRIES.items() if k.startswith(family+'/') for s in v]
 seen=[]
 for slug in industries:
  if slug not in seen:seen.append(slug)
 links+=[seo_industry_link(s) for s in seen[:3]]
 lead=('Read how to specify '+SEO_FORMAT_NAMES[key].lower()+' before you adapt this reference' if key else 'Compare the packaging family behind this reference')
 return '<section class="section wrap seo-links"><h2>Specify this packaging format</h2><p>'+esc(lead)+'. The format guide lists the dimensions, construction and sample checks to include in your brief, and the industry pages show which companion components are usually planned together.</p><div class="related-links">'+''.join(links)+'</div></section>'

BLOG_TOPIC_LINKS={
 'sourcing-cost':(['custom-boxes/folding-cartons','flexible-pouches/stand-up-pouches','stickers-labels/roll-labels','custom-boxes/mailer-boxes'],['ecommerce','food-snacks','supplements']),
 'shipping-protection':(['custom-boxes/mailer-boxes','custom-boxes/shipping-boxes','custom-boxes/box-inserts','plastic-bags/poly-mailers'],['ecommerce','electronics','candles']),
 'materials-sustainability':(['paper-bags/kraft-paper-bags','custom-boxes/folding-cartons','flexible-pouches/flat-bottom-pouches','paper-bags/paper-mailing-bags'],['food-snacks','coffee-tea','apparel']),
 'design-sampling':(['custom-boxes/rigid-boxes','custom-boxes/magnetic-gift-boxes','cards-tags/insert-cards','stickers-labels/die-cut-stickers'],['beauty-skincare','gifting','perfume']),
 'pouches-food':(['flexible-pouches/stand-up-pouches','flexible-pouches/flat-bottom-pouches','flexible-pouches/spout-pouches','flexible-pouches/sachets'],['coffee-tea','pet-food','supplements','bakery'])}
def blog_topic_links(category):
 formats,industries=BLOG_TOPIC_LINKS.get(category,BLOG_TOPIC_LINKS['sourcing-cost'])
 return '<section class="section wrap seo-links"><h2>Apply this to a packaging format</h2><p>Use these format and industry pages to turn the question above into a specification you can quote and sample.</p><div class="related-links">'+''.join(seo_format_link(k) for k in formats)+''.join(seo_industry_link(s) for s in industries)+seo_link('/products/','All packaging formats')+'</div></section>'

def guide_topic_links(allowed):
 keys=[];
 for code in sorted(allowed or []):
  key=CATALOG_FORMAT_PAGES.get(code)
  if key and key not in keys:keys.append(key)
 if not keys:keys=['custom-boxes/folding-cartons','custom-boxes/mailer-boxes','flexible-pouches/stand-up-pouches','paper-bags/kraft-paper-bags']
 industries=[]
 for key in keys:
  for slug in SEO_FORMAT_INDUSTRIES.get(key,[]):
   if slug not in industries:industries.append(slug)
 families=[]
 for key in keys:
  if key.split('/')[0] not in families:families.append(key.split('/')[0])
 return '<section class="section wrap seo-links"><h2>Formats covered by this guide</h2><p>Open the format pages to see the specification fields and sample checks for each structure, or start from the industry that matches your product.</p><div class="related-links">'+''.join(seo_format_link(k) for k in keys[:5])+''.join(seo_link('/products/'+f+'/',SEO_FAMILY_NAMES[f]) for f in families[:3])+''.join(seo_industry_link(s) for s in industries[:4])+'</div></section>'

def home_format_links():
 rows=''
 for family,name in SEO_FAMILY_NAMES.items():
  rows+='<div><h3><a href="/products/'+family+'/">'+esc(name)+'</a></h3><div class="related-links">'+''.join(seo_format_link(family+'/'+r[0]) for r in SEO_PRODUCTS[family][:4])+'</div></div>'
 return '<section class="section wrap seo-depth seo-links"><h2>Find your packaging format</h2><p>Each format page explains what to measure, which construction options to compare and what a sample should confirm. Start with the family closest to your product, or browse by industry.</p><div class="two">'+rows+'</div><h3>Packaging by industry</h3><div class="related-links">'+''.join(seo_industry_link(r[0]) for r in SEO_INDUSTRIES)+'<a href="/industries/">All industries</a></div></section>'

FAMILY_NOTES={
 'custom-boxes':dict(
  material='Folding cartons, rigid set-up boxes and corrugated mailers use different board constructions. Describe the packed weight, how the box is filled and how it travels so a board direction can be proposed and then checked on a sample.',
  print='Box artwork is usually prepared on a dieline. Confirm the printed sides, inside print, color references and any foil, embossing or coating layers before the dieline is approved.',
  gaps=['Internal and external dimensions are mixed up, so the product does not fit the approved box.','The insert is treated as part of the box rather than specified as a separate component with its own sample check.','The number of artwork versions is missing, so the quantity split per design cannot be reviewed.'],
  faq=[('Should I give internal or external dimensions?','Give internal dimensions for the space the product needs, and say which convention you used. External size can then be derived from the board thickness.'),('Do I need a structural sample before printing?','A plain structural sample is useful when fit, closure or insert retention is uncertain. Decide which questions it must answer before ordering it.'),('Can different box styles share one artwork?','Artwork usually has to be adapted to each dieline. Track the shared elements and the size-specific files separately.')]),
 'paper-bags':dict(
  material='Paper bags are specified by paper type and weight, handle style and attachment, gusset and base construction. State the heaviest packed contents so the construction can be reviewed with a loaded sample.',
  print='Plan artwork for the front, back and gussets separately. Confirm whether print bleeds over folds, and approve colors on the selected paper because uncoated and coated stocks reproduce ink differently.',
  gaps=['The bag is sized around the product but not around the folded or boxed set that will actually go inside.','The packed weight is missing, so handle attachment and base reinforcement cannot be reviewed.','A paper appearance is assumed to answer moisture, recycling or disposal questions without supporting documents.'],
  faq=[('How do I choose the bag size?','Measure the largest item or set that goes inside, add insertion clearance and check the usable height below the handles.'),('Which handle should I choose?','Compare carrying comfort, appearance and attachment with the real packed weight on a sample.'),('Can the inside of the bag be printed?','Inside print can be discussed; confirm the print sides and coverage in the specification.')]),
 'flexible-pouches':dict(
  material='A pouch is a laminate of several layers. The shape does not define its barrier, sealing behaviour or food-contact suitability, so describe the contents, shelf-life target, filling method and storage conditions for the material structure to be reviewed.',
  print='Pouch artwork is printed on film. Confirm white ink behind clear areas, window position, the seal area that cannot carry critical text and the placement of zipper, valve or tear notch.',
  gaps=['Fill weight is given without the product density, so the pouch volume cannot be checked.','Features such as zipper, valve or spout are chosen before the filling and sealing process is known.','Barrier or compliance wording is requested without the documents that apply to the selected laminate.'],
  faq=[('How should pouch dimensions be stated?','State width × height × gusset and the measuring convention, then confirm the size with a filled sample of the real product.'),('Is a stock pouch a valid sample?','A stock pouch can help screen shape and volume. It does not validate the final printed laminate or seals.'),('Can I add a window?','A window can be reviewed against the material structure and the product’s light and barrier needs.')]),
 'plastic-bags':dict(
  material='Plastic bags are specified by film type, thickness, closure and print. Describe the contents, how the bag is filled and closed, and the delivery or display route so the film and closure can be reviewed.',
  print='Confirm print colors, coverage and whether the film is clear, frosted or opaque. Leave clear space around closures, seals and any required warning text.',
  gaps=['Bag size is given as the product size, without the allowance needed to insert and close it.','Closure type is not specified, so the packing workflow cannot be planned.','Environmental wording is requested before the film structure and the documents for it are known.'],
  faq=[('How do I size a plastic bag?','Give the flat width and length you need, the closure and any lip or flap, then check insertion on a sample.'),('Can the film thickness be chosen later?','Share the contents and handling first. Thickness is then proposed and confirmed with a sample.'),('Can warning text be printed?','Supply any required wording for your market; the print layout keeps it legible and clear of seals.')]),
 'cards-tags':dict(
  material='Cards and tags are specified by finished size, paper or board, printed sides and finishing. Describe where the card sits in the package or how the tag is attached so the stock and format can be reviewed.',
  print='Check minimum text size, contrast and the space taken by holes, folds or string. Approve color on the selected stock and confirm any finishing layer.',
  gaps=['The card is designed before the insert or box cavity size is fixed.','Hole position and attachment method are left until after printing.','Variant text for different products is not tracked as separate artwork versions.'],
  faq=[('Which size should my card be?','Fit the card to the space it occupies in the package, allowing for insertion and any fold.'),('Can each card carry different text?','Separate versions can be planned; list the quantity per version in your enquiry.'),('Do tags come with strings attached?','Attachment options can be specified with the tag and confirmed on a sample.')]),
 'stickers-labels':dict(
  material='Labels are specified by face material, adhesive, size, shape and how they are applied. Describe the surface, its curve or texture and the storage conditions so the label construction can be reviewed.',
  print='Confirm color, any white ink behind clear material and the finish. For roll labels, the unwind direction and core size must match the application equipment.',
  gaps=['The label is sized from artwork without measuring the curved or textured surface.','Hand or machine application is not stated, so the roll or sheet format cannot be chosen.','Adhesive needs for cold, wet or oily surfaces are not described.'],
  faq=[('Rolls or sheets?','Machine application usually needs rolls with a defined unwind direction; hand application often works with sheets.'),('Will a clear label show through?','Clear labels depend on the container color and white ink layer. Review them on the real container.'),('Can several designs share one order?','List each design and its quantity so the print setup can be planned.')])}

FORMAT_NOTES={
 'folding-cartons':('Length × width × depth of the internal space, with the tuck or lock style named.','Compare straight tuck, reverse tuck and crash-lock bottoms against product weight and packing speed.','Decide whether the carton is a retail display face or an inner pack inside a shipper.'),
 'rigid-boxes':('Internal length × width × depth of the base and lid, with the wrap paper overlap noted.','Choose between a lid-and-base, hinged or book-style construction before selecting wraps and finishes.','Rigid boxes usually ship assembled; plan carton space and storage volume.'),
 'mailer-boxes':('Internal length × width × depth, measured around the packed contents.','Review the locking tabs, dust flaps and the opening sequence your customer will see.','Decide whether inside print, an insert or tissue forms part of the unboxing.'),
 'shipping-boxes':('Internal dimensions of the packed load and the total packed weight.','Compare a regular slotted carton with other flap styles against the taping and packing process.','State the stacking, storage and courier conditions the box will meet.'),
 'magnetic-gift-boxes':('Internal space of the base and the depth of the flap closure.','Decide between an assembled rigid build and a collapsible version that ships flat.','Check how the closure aligns and how the box is opened with one hand on a sample.'),
 'drawer-boxes':('Tray internal dimensions and the sleeve clearance needed for sliding.','Choose a pull method such as ribbon, tab or thumb notch around the product weight.','Confirm which end opens and how the drawer is stopped from sliding out.'),
 'lid-and-base-boxes':('Base internal dimensions and the lid depth, full or partial.','Decide between a full-depth lid and a shoulder or neck design.','Check the lid fit with the actual contents and any insert in place.'),
 'tube-boxes':('Inner diameter and height, with the lid style named.','Choose a cap, shoulder or end-closure design around how the product is removed.','Confirm whether the tube is wrapped, printed directly or labelled.'),
 'window-boxes':('Internal dimensions plus the window size and position.','Decide what the window must show and whether a film covers it.','Review how the product sits behind the window when the box is handled.'),
 'display-boxes':('Footprint, height and the number and size of product facings.','Decide whether the unit ships flat and is assembled at the retail location.','Plan the header card, divider layout and how products are replenished.'),
 'packaging-sleeves':('Sleeve length, width and depth around the inner box or tray.','Choose between a full wrap and a partial band, with or without a cut-out.','Check slide tension on the real inner component.'),
 'box-inserts':('Cavity sizes and positions with the product orientation.','Compare board, paper pulp, foam or fitted card inserts against the product shape and presentation.','Review product retention and the space needed to lift items out.'),
 'kraft-paper-bags':('Width × gusset × height and the handle drop.','Decide between twisted, flat or no handles around the packed weight.','Review how ink coverage looks on the natural kraft colour.'),
 'luxury-shopping-bags':('Width × gusset × height, with the handle length.','Choose rope, ribbon or another handle and how it is fixed.','Plan finishing layers such as lamination or foil on the selected paper.'),
 'paper-gift-bags':('Width × gusset × height around the gift or boxed set.','Decide whether tissue, a closure or a tag completes the presentation.','Check the bag size with the most common gift combination.'),
 'twisted-handle-bags':('Width × gusset × height and the handle position.','Review the patch or glue attachment of the twisted handle.','Decide the base card or reinforcement around the packed weight.'),
 'flat-handle-bags':('Width × gusset × height with the flat handle width.','Check carrying comfort with the real load.','Confirm whether handles are folded inside or attached outside.'),
 'paper-mailing-bags':('Flat width × length, with any gusset and the closure flap.','Choose a self-seal or tape closure and whether a return strip is needed.','Check the contents for corners or edges that could catch the paper.'),
 'stand-up-pouches':('Width × height × bottom gusset, with the measuring convention.','Review zipper, valve, window and tear notch positions against the filled shape.','Confirm the filling method and sealing equipment.'),
 'flat-bottom-pouches':('Width × height × side gusset and the base dimension.','Decide on front zipper or pocket zipper and any valve placement.','Check how the pouch stands and presents its side panels when filled.'),
 'side-gusset-bags':('Face width × gusset × height, with the folding or closure method.','Choose between tin-tie, label closure or heat seal after opening.','Review the bag shape when filled and folded down.'),
 'spout-pouches':('Width × height × gusset plus the spout position and size.','Choose the spout and cap style around the product flow and filling method.','Confirm how the pouch is filled, through the spout or before sealing.'),
 'three-side-seal-pouches':('Flat width × height, with the seal width noted.','Decide whether a zipper, tear notch or hang hole is required.','Check how much product fits when the pouch is flat-filled.'),
 'quad-seal-bags':('Face width × gusset × height with the corner seals.','Review the stand-up stability and the closure after opening.','Confirm how the bag is filled and sealed on your line.'),
 'sachets':('Flat width × height and the fill volume of one dose.','Decide on tear notch position and whether sachets are separated or in strips.','Confirm the filling and cutting method for the sachet format.'),
 'printed-rollstock':('Web width, repeat length, core size and roll diameter.','Match the unwind direction and eye-mark position to the packing machine.','Confirm the seal type the machine will make on the film.'),
 'poly-mailers':('Flat width × length, plus the closure flap.','Decide on a single or double adhesive strip for returns.','Check the contents for sharp corners and how they sit in the mailer.'),
 'garment-bags':('Flat width × length around the folded or hung garment.','Choose a self-seal flap, open end or hanger opening.','Review clarity and any required warning or suffocation text for your market.'),
 'resealable-bags':('Flat width × length and the distance from zipper to top.','Choose the zipper or slider type around how often the bag is reopened.','Check insertion and closure with the real contents.'),
 'die-cut-handle-bags':('Width × length, gusset and the handle cut position.','Review handle reinforcement around the carried weight.','Decide whether a bottom gusset is needed for boxed items.'),
 'shopping-bags':('Width × gusset × height and handle style.','Compare loop, die-cut and other handles around use and weight.','Confirm print coverage on each panel.'),
 'protective-product-bags':('Flat width × length around the product with clearance.','Decide whether the bag is open, sealed or self-closing.','Describe any surface the bag must protect from scratches or dust.'),
 'insert-cards':('Finished width × height that fits the box or cavity.','Decide whether the card is single, folded or sits in a slot.','Plan information hierarchy so the key message is read first.'),
 'thank-you-cards':('Finished size that fits the box lid or insert.','Decide on single or double-sided print and any personalisation area.','Coordinate the colors with the box or bag it accompanies.'),
 'hang-tags':('Finished size, hole position and diameter.','Choose the attachment such as string, loop or fastener.','Plan the front and back content, including variant information.'),
 'product-information-cards':('Finished size and folded size if the card folds.','Arrange text, diagrams and variant data for readable print.','Confirm how many versions are needed for different products.'),
 'header-cards':('Header width, depth and fold position over the bag.','Decide on hang hole style and how the header is attached.','Check how the product hangs on the display hook.'),
 'care-cards':('Finished size that fits the package or garment.','Organise instructions into a short, scannable sequence.','Plan language versions for each market.'),
 'die-cut-stickers':('Width × height and the contour cut around the artwork.','Decide on kiss-cut on a backing sheet or individual cut stickers.','Review the face material and finish for the surface it is applied to.'),
 'roll-labels':('Label size, gap, core diameter and roll outer diameter.','Specify the unwind direction for the applicator.','Confirm the container surface and storage conditions.'),
 'clear-labels':('Label size and the area that carries white ink.','Review the clear look against the container color.','Check adhesive appearance through the clear face.'),
 'paper-labels':('Label size, shape and application method.','Compare uncoated, coated or textured paper faces.','Consider the handling and moisture the label will meet.'),
 'packaging-seals':('Seal size, shape and the surfaces it bridges.','Decide whether the seal should show opening or simply close the pack.','Check adhesion on the box, bag or tissue it will be used on.'),
 'sticker-sheets':('Sheet size and the layout of each sticker.','Decide on kiss-cut stickers and whether the sheet itself is cut to shape.','Plan how many designs share one sheet.')}

STEPS=[('Share the brief','Product, approximate dimensions or fill weight, quantity per design and delivery country.'),('Review the specification','Construction, material direction, print and features are proposed for your use.'),('Agree the sample','Decide what the sample must verify: structure, fit, print or a specific feature.'),('Approve and plan production','Final artwork, specification and quantity split are confirmed in writing.')]

def _faq(rows):return '<div class="faq">'+''.join('<details><summary>'+esc(q)+'</summary><p>'+esc(a)+'</p></details>' for q,a in rows)+'</div>'
def _steps():return '<ol class="seo-steps">'+''.join('<li><strong>'+esc(a)+'.</strong> '+esc(b)+'</li>' for a,b in STEPS)+'</ol>'

def format_depth(family,slug,name,options,check,use,has_guide=False):
 notes=FAMILY_NOTES[family];dims,first,second=FORMAT_NOTES[slug];key=family+'/'+slug;lower=name.lower()
 rows=[('Dimensions',dims),('Structure & options',options),('Material direction',notes['material'].split('. ')[0]+'.'),('Print & artwork',notes['print'].split('. ')[0]+'.'),('Sample check',check),('Quantity planning','Quantity per size and per artwork version, plus any staged deliveries.')]
 table_html='<div class="tablewrap" role="region" aria-label="'+esc(name,quote=True)+' specification checklist" tabindex="0"><table><thead><tr><th scope="col">Specification field</th><th scope="col">What to share for '+esc(lower)+'</th></tr></thead><tbody>'+''.join('<tr><td>'+esc(a)+'</td><td>'+esc(b)+'</td></tr>' for a,b in rows)+'</tbody></table></div>'
 industries=SEO_FORMAT_INDUSTRIES.get(key,[])
 industry_block=('<p>Typical applications include '+esc(use.rstrip('.').lower())+'. These industry pages show how '+esc(lower)+' are coordinated with the rest of a packaging range:</p><div class="related-links">'+''.join(seo_industry_link(s) for s in industries)+'</div>') if industries else '<p>Typical applications include '+esc(use.rstrip('.').lower())+'. Browse the <a href="/industries/">industry pages</a> to see how this format fits a complete packaging range.</p>'
 # Pages with a buying guide already show a specification table; avoid a second one.
 opening=('<h2>More decisions for '+esc(lower)+'</h2><p>The buying guide above covers the main specification fields. These points complete the brief.</p><ul><li>'+esc(dims)+'</li>') if has_guide else ('<h2>How to specify '+esc(lower)+'</h2><p>Use this checklist to prepare a brief that can be quoted and sampled on the same basis. Fields you cannot answer yet can be marked as open questions.</p>'+table_html+'<h2>Decisions specific to '+esc(lower)+'</h2><ul>')
 return ('<section class="section wrap seo-depth">'+opening+
  '<li>'+esc(first)+'</li><li>'+esc(second)+'</li><li>'+esc(notes['material'])+'</li></ul>'
  '<h2>Artwork and print preparation</h2><p>'+esc(notes['print'])+' Keep a version list so each approved file can be matched to its quantity.</p>'
  '<h2>Common specification gaps</h2><ul>'+''.join('<li>'+esc(g)+'</li>' for g in notes['gaps'])+'</ul>'
  '<h2>Where '+esc(lower)+' are used</h2>'+industry_block+
  '<h2>Compare with other '+esc(SEO_FAMILY_NAMES[family].lower())+'</h2><p>If '+esc(lower)+' do not fully fit your product, these formats in the same family solve a related problem:</p><ul>'+''.join('<li><a href="/products/'+family+'/'+r[0]+'/">'+esc(r[1])+'</a>: '+esc(r[2])+'</li>' for r in SEO_PRODUCTS[family] if r[0]!=slug)+'</ul>'
  '<h2>From brief to approval</h2>'+_steps()+'<p>Compare the other <a href="/products/'+family+'/">'+esc(SEO_FAMILY_NAMES[family].lower())+'</a> or return to <a href="/products/">all packaging formats</a> if this structure is not the right starting point.</p>'
  '<h2>Questions about '+esc(lower)+'</h2>'+_faq(notes['faq'])+'</section>')

def format_industry_links(family,slug,name):
 industries=SEO_FORMAT_INDUSTRIES.get(family+'/'+slug,[])
 if not industries:return ''
 return '<section class="section wrap"><h2>Industries that use '+esc(name.lower())+'</h2><div class="related-links">'+''.join(seo_industry_link(s) for s in industries)+'</div></section>'

def family_depth(family,name):
 notes=FAMILY_NOTES[family];rows=SEO_PRODUCTS[family]
 table_html='<div class="tablewrap" role="region" aria-label="'+esc(name,quote=True)+' format comparison" tabindex="0"><table><thead><tr><th scope="col">Format</th><th scope="col">Start here when</th><th scope="col">Confirm on the sample</th></tr></thead><tbody>'+''.join('<tr><td><a href="/products/'+family+'/'+r[0]+'/">'+esc(r[1])+'</a></td><td>'+esc(r[2])+'</td><td>'+esc(r[4])+'</td></tr>' for r in rows)+'</tbody></table></div>'
 industries=[]
 for r in rows:
  for s in SEO_FORMAT_INDUSTRIES.get(family+'/'+r[0],[]):
   if s not in industries:industries.append(s)
 return ('<section class="section wrap seo-depth"><h2>Compare '+esc(name.lower())+' formats</h2><p>Each format solves a different packing, presentation or delivery problem. Use the table to shortlist one or two structures, then open the format page for the detailed specification checklist.</p>'+table_html+
  '<h2>Material and construction</h2><p>'+esc(notes['material'])+'</p>'
  '<h2>Artwork and print</h2><p>'+esc(notes['print'])+'</p>'
  '<h2>Common specification gaps</h2><ul>'+''.join('<li>'+esc(g)+'</li>' for g in notes['gaps'])+'</ul>'
  '<h2>Industries that use '+esc(name.lower())+'</h2><p>Open an industry page to see which companion components are usually planned with these formats.</p><div class="related-links">'+''.join(seo_industry_link(s) for s in industries)+'</div>'
  '<h2>From brief to approval</h2>'+_steps()+'<p>For quantities, see <a href="/guides/custom-packaging-moq/">how starting quantities and design splits work</a>, and use the <a href="/guides/packaging-quote-checklist/">quote checklist</a> to prepare your brief.</p></section>')

def products_index_depth():
 table_html='<div class="tablewrap" role="region" aria-label="Packaging family selection" tabindex="0"><table><thead><tr><th scope="col">Packaging family</th><th scope="col">Start here when</th><th scope="col">Main specification fields</th></tr></thead><tbody>'
 fields={'custom-boxes':'Internal dimensions, board direction, closure, insert and printed sides.','paper-bags':'Bag size and gusset, paper, handle, packed weight and print panels.','flexible-pouches':'Width, height and gusset, contents, laminate, features and filling method.','plastic-bags':'Flat size, film, closure, contents and print.','cards-tags':'Finished size, stock, printed sides, holes or folds and versions.','stickers-labels':'Size and shape, face material, adhesive, surface and application method.'}
 for c in CATEGORIES:table_html+='<tr><td><a href="/products/'+c['slug']+'/">'+esc(c['name'])+'</a></td><td>'+esc(c['summary'])+'</td><td>'+esc(fields[c['slug']])+'</td></tr>'
 table_html+='</tbody></table></div>'
 groups=''.join('<div><h3><a href="/products/'+family+'/">'+esc(name)+'</a></h3><div class="related-links">'+''.join(seo_format_link(family+'/'+r[0]) for r in SEO_PRODUCTS[family])+'</div></div>' for family,name in SEO_FAMILY_NAMES.items())
 return ('<section class="section wrap seo-depth"><h2>Choose a packaging family</h2><p>Start with the job the packaging must do: present a product on a shelf, protect it in transit, carry it out of a store, keep a food or liquid product sealed, or carry information. The family you choose determines the specification fields a supplier needs before quoting.</p>'+table_html+
  '<h2>All packaging formats</h2><p>Every format page lists the dimensions to measure, construction options to compare, sample checks and the industries where the format is commonly used.</p><div class="two">'+groups+'</div>'
  '<h2>Packaging by industry</h2><p>If you know your market better than the format, start from an industry page. Each one groups the formats and companion components usually planned together, such as a carton with an insert card and label.</p><div class="related-links">'+''.join(seo_industry_link(r[0]) for r in SEO_INDUSTRIES)+'</div>'
  '<h2>Questions to answer before choosing a format</h2><ul><li>What is the product, and how heavy, fragile or irregular is it?</li><li>Is the pack seen on a shelf, opened at home, carried from a store or only used in transit?</li><li>How is the pack filled and closed: by hand, on a line or by a fulfilment partner?</li><li>Which conditions will it meet in storage and delivery, such as moisture, cold, stacking or courier handling?</li><li>How many sizes and artwork versions are needed, and in what quantity each?</li><li>Which claims will appear on the pack, and what documents are needed to support them in your market?</li></ul><p>Answers to these questions usually narrow the choice to one or two families. If two formats remain, a structural sample of each is often the fastest way to decide.</p>'
  '<h2>Plan several components together</h2><p>Many projects combine a primary pack, an outer box or bag, an insert card and a label. List each component with its own size, quantity and artwork versions in one enquiry so the specifications, samples and delivery can be coordinated. Material, compliance or environmental claims need documents that apply to the final structure; they are not assumed from the format name.</p>'
  '<h2>From brief to approval</h2>'+_steps()+'<p>Read the <a href="/guides/packaging-quote-checklist/">quote checklist</a>, compare <a href="/materials/">materials and finishes</a> or browse <a href="/catalog/">product photos and reference specifications</a>.</p></section>')
