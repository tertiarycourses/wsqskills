#!/usr/bin/env python3
"""Build a branded Tertiary Infotech Academy course brochure from JSON."""
import argparse, json, re
from io import BytesIO
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import qrcode
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

NAVY='10284B'; BLUE='15498C'; CYAN='05A9C7'; PALE='ECF7FA'; SOFT='F3F6FA'; INK='17263B'; MUTED='5B6D81'; WHITE='FFFFFF'; GOLD='F4B544'

def shade(c,v):
 p=c._tc.get_or_add_tcPr(); x=OxmlElement('w:shd'); x.set(qn('w:fill'),v); p.append(x)
def margins(c,t=110,s=130,b=110,e=130):
 p=c._tc.get_or_add_tcPr(); m=p.first_child_found_in('w:tcMar')
 if m is None: m=OxmlElement('w:tcMar'); p.append(m)
 for n,v in [('top',t),('start',s),('bottom',b),('end',e)]:
  x=m.find(qn('w:'+n))
  if x is None: x=OxmlElement('w:'+n); m.append(x)
  x.set(qn('w:w'),str(v)); x.set(qn('w:type'),'dxa')
def borderless(t):
 b=OxmlElement('w:tblBorders')
 for n in ('top','left','bottom','right','insideH','insideV'):
  x=OxmlElement('w:'+n); x.set(qn('w:val'),'nil'); b.append(x)
 t._tbl.tblPr.append(b)
def border(c,color='D9E2EA'):
 b=OxmlElement('w:tcBorders')
 for n in ('top','left','bottom','right'):
  x=OxmlElement('w:'+n); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'5'); x.set(qn('w:color'),color); b.append(x)
 c._tc.get_or_add_tcPr().append(b)
def run(p,s,z=10,b=False,col=INK):
 r=p.add_run(str(s)); r.bold=b; r.font.name='Aptos'; r.font.size=Pt(z); r.font.color.rgb=RGBColor.from_string(col); return r
def para(parent,s='',z=9.5,b=False,col=INK,after=5,line=1.15,before=0):
 p=parent.add_paragraph(); p.paragraph_format.space_before=Pt(before);p.paragraph_format.space_after=Pt(after);p.paragraph_format.line_spacing=line
 if s: run(p,s,z,b,col)
 return p
def cp(c,s,z=9,b=False,col=INK,after=0):
 p=c.paragraphs[0] if len(c.paragraphs)==1 and not c.paragraphs[0].text else c.add_paragraph(); p.paragraph_format.space_after=Pt(after);p.paragraph_format.line_spacing=1.08;run(p,s,z,b,col);return p
def heading(d,s,z=18):
 p=d.add_paragraph();p.paragraph_format.space_before=Pt(10);p.paragraph_format.space_after=Pt(6);p.paragraph_format.keep_with_next=True;run(p,s,z,True,NAVY);return p
def link(p,label,url):
 rid=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
 h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rid);r=OxmlElement('w:r');pr=OxmlElement('w:rPr');c=OxmlElement('w:color');c.set(qn('w:val'),BLUE);pr.append(c);u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u);r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)
def money(v):
 try:return f"${Decimal(str(v)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP):,.2f}".replace('.00','')
 except:return str(v or '')
def text_blocks(s):
 s=re.sub(r'<br\s*/?>','\n',str(s or ''),flags=re.I);s=re.sub(r'</p\s*>','\n\n',s,flags=re.I);s=re.sub(r'<[^>]+>','',s);s=s.replace('\r','')
 return [re.sub(r'\s+',' ',x).strip() for x in re.split(r'\n\s*\n',s) if x.strip()]
def clean_topics(items):
 out=[]
 for x in items or []:
  if isinstance(x,str): out.append({'title':x,'items':[]})
  else: out.append({'title':str(x.get('title','')).strip(),'items':[str(y).strip() for y in x.get('items',[]) if str(y).strip()]})
 return [x for x in out if x['title']]

def marketing_pitch(data):
 supplied=' '.join(text_blocks(data.get('marketing_pitch')))
 if supplied:return supplied
 title=str(data.get('title') or 'This course');category=str(data.get('category') or '').lower();key=(title+' '+category).lower()
 if re.search(r'\bai\b',key) or any(x in key for x in ('artificial intelligence','genai','copilot','agent','automation','machine learning')):
  return f'AI is rapidly becoming a strategic business capability. {title} helps participants move beyond awareness and apply intelligent tools to real work, productivity and decision-making. Through guided practice, learners build the confidence to use these capabilities responsibly and create measurable value for their teams and organisations.'
 if any(x in key for x in ('cyber','security','forensic','network','comptia')):
  return f'Digital threats and technology environments continue to evolve, increasing the need for confident, job-ready capability. {title} gives participants a practical way to strengthen their technical judgement, apply proven methods and respond to real operational challenges. Learners leave better prepared to protect systems, support their teams and make sound decisions at work.'
 if any(x in key for x in ('data','analytics','excel','power bi','sql','tableau','statistics')):
  return f'Organisations increasingly depend on timely, trustworthy data to make better decisions. {title} turns data concepts into practical skills that participants can apply to analysis, reporting and everyday problem-solving. Learners leave ready to produce clearer insights, work more efficiently and contribute stronger evidence to business decisions.'
 if any(x in key for x in ('cloud','azure','aws','google cloud','devops','kubernetes','docker')):
  return f'Cloud platforms are reshaping how organisations build, operate and scale digital services. {title} develops the practical understanding needed to work confidently with modern cloud environments and make sound implementation choices. Participants gain applied skills they can use to improve delivery, reliability and business agility.'
 if any(x in key for x in ('marketing','leadership','management','business','lean','quality','project','negotiation')):
  return f'Workplaces are changing quickly, and organisations need people who can translate ideas into practical business outcomes. {title} equips participants with relevant methods, guided practice and clear frameworks for stronger execution. Learners leave ready to improve decisions, collaborate more effectively and create greater value in their roles.'
 return f'Technology and workplace practices are evolving quickly, making practical, current skills increasingly valuable. {title} turns essential concepts into guided, hands-on learning that participants can apply with confidence. Learners leave ready to work more effectively, solve real problems and contribute greater value to their organisations.'

def qr_image(url):
 qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=9,border=4);qr.add_data(url);qr.make(fit=True)
 image=qr.make_image(fill_color='black',back_color='white');buf=BytesIO();image.save(buf,format='PNG');buf.seek(0);return buf

def registration_block(doc,url,title='Explore dates and register'):
 if not url:return
 t=doc.add_table(1,2);t.autofit=False;borderless(t);t.columns[0].width=Inches(5.5);t.columns[1].width=Inches(1.4)
 left,right=t.rows[0].cells;shade(left,PALE);shade(right,WHITE);margins(left,145,170,145,170);margins(right,70,75,55,75)
 cp(left,title,11,True,NAVY,5);cp(left,'Scan the QR code or use the link to view current dates and register.',8.4,False,MUTED,5);p=left.add_paragraph();p.paragraph_format.space_after=Pt(0);link(p,re.sub(r'^https?://','',url).rstrip('/'),url)
 p=right.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(qr_image(url),width=Inches(1.1));p=right.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(0);run(p,'SCAN TO REGISTER',6.7,True,BLUE)

def support_cards(doc,badges,wsq=False):
 if not badges:return
 heading(doc,'Funding support and benefits' if wsq else 'Course benefits',15)
 if wsq:
  t=doc.add_table(1,1);borderless(t);c=t.cell(0,0);shade(c,NAVY);margins(c,105,150,105,150);cp(c,'MAKE TRAINING MORE AFFORDABLE',8.2,True,GOLD,2);cp(c,'Verified support options for this course',11,True,WHITE)
 notes={'SkillsFuture Credit':'Use available credit, subject to eligibility','PSEA':'Eligible learners may use PSEA','UTAP':'Additional support for eligible NTUC members','SFEC':'Employer support, subject to eligibility','Absentee Payroll':'Employer support, subject to eligibility','MCES':'Enhanced funding, subject to eligibility','Free AI Subscription':'Included course benefit'}
 cols=3
 for start in range(0,len(badges),cols):
  t=doc.add_table(1,cols);t.autofit=False;borderless(t)
  for i in range(cols):
   c=t.cell(0,i);margins(c,105,105,100,105)
   if start+i>=len(badges):shade(c,WHITE);continue
   label=badges[start+i];shade(c,PALE);cp(c,'✓  '+label,8.8,True,BLUE,3);cp(c,notes.get(label,'Available subject to eligibility'),7.2,False,MUTED)

def build(data,out,logo):
 kind=str(data.get('kind','WSQ')).upper();wsq=kind=='WSQ';code=data['course_code'];title=data['title'];tagline=data.get('tagline') or 'Practical technology training for the work you do'
 doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69);sec.top_margin=Inches(.55);sec.bottom_margin=Inches(.55);sec.left_margin=Inches(.64);sec.right_margin=Inches(.64)
 normal=doc.styles['Normal'];normal.font.name='Aptos';normal.font.size=Pt(9.3);normal.font.color.rgb=RGBColor.from_string(INK)
 f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;run(f,f'Tertiary Infotech Academy  |  {code}  |  ',7.4,False,MUTED);fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
 brand=doc.add_table(1,2);brand.autofit=False;borderless(brand);brand.columns[0].width=Inches(.63);brand.columns[1].width=Inches(6.3)
 if logo and Path(logo).exists():brand.cell(0,0).paragraphs[0].add_run().add_picture(str(logo),width=Inches(.46))
 p=brand.cell(0,1).paragraphs[0];run(p,'TERTIARY INFOTECH ACADEMY',11.5,True,NAVY);p=brand.cell(0,1).add_paragraph();p.paragraph_format.space_after=Pt(0);run(p,tagline,8,False,MUTED)
 doc.add_paragraph().paragraph_format.space_after=Pt(0);hero=doc.add_table(1,1);borderless(hero);c=hero.cell(0,0);shade(c,NAVY);margins(c,290,330,270,330);cp(c,f'{kind} COURSE  /  {data.get("category","PROFESSIONAL DEVELOPMENT")}',8.8,True,GOLD,8);cp(c,title,27,True,WHITE,10);cp(c,data.get('hook') or 'Build practical skills you can apply at work.',13,False,'BEEBF3',12);cp(c,code,9.2,True,'80DDEE')
 stats=[(data.get('duration') or 'See schedule','DURATION'),(data.get('hours') or 'Instructor led','TRAINING'),(data.get('level') or 'All levels','LEVEL'),(data.get('venue') or 'Singapore / Online','VENUE')]
 t=doc.add_table(1,4);borderless(t)
 for i,(big,small) in enumerate(stats):
  c=t.cell(0,i);shade(c,SOFT);margins(c,145,90,135,90);cp(c,str(big)[:30],10.5,True,BLUE,3);cp(c,str(small)[:38],7.4,False,MUTED)
 heading(doc,'Why this matters now')
 blocks=text_blocks(data.get('description') or data.get('overview'))
 pitch=doc.add_table(1,1);borderless(pitch);c=pitch.cell(0,0);shade(c,PALE);margins(c,165,190,165,190);cp(c,marketing_pitch(data),10,False,NAVY)
 fees=data.get('fees',{});before=fees.get('before_gst');gst=fees.get('gst');total=fees.get('including_gst')
 if before not in (None,''):
  heading(doc,'Fee at a glance',15);cols=3 if wsq and data.get('funding_scenarios') else 2;t=doc.add_table(1,cols);borderless(t)
  cards=[('BEFORE GST',money(before),'Published course fee'),('AFTER GST',money(total if total not in (None,'') else Decimal(str(before))+Decimal(str(gst or 0))),'GST included')]
  if cols==3:
   best=data['funding_scenarios'][-1];cards.append((str(best.get('label','FUNDED')).upper(),money(best.get('payable_including_gst')),'Subject to eligibility'))
  for i,(a,b,capt) in enumerate(cards):
   c=t.cell(0,i);shade(c,NAVY if i==cols-1 and cols==3 else SOFT);margins(c,150,140,150,140);col=WHITE if i==cols-1 and cols==3 else NAVY;cp(c,a,8,True,GOLD if col==WHITE else BLUE,4);cp(c,b,18,True,col,3);cp(c,capt,7.8,False,'D8E7F2' if col==WHITE else MUTED)
 badges=data.get('badges',[])
 support_cards(doc,badges,wsq)
 url=data.get('registration_url');doc.add_paragraph().paragraph_format.space_after=Pt(1);registration_block(doc,url)
 doc.add_page_break();heading(doc,'Course description')
 for x in blocks:para(doc,x,9.4,after=7,line=1.2)
 topics=clean_topics(data.get('topics'))
 if topics:
  heading(doc,'Course topics')
  for n,x in enumerate(topics,1):
   t=doc.add_table(1,2);t.autofit=False;borderless(t);t.columns[0].width=Inches(.6);t.columns[1].width=Inches(6.3);c=t.cell(0,0);shade(c,BLUE);margins(c,110,110,100,80);cp(c,f'{n:02d}',11,True,WHITE);c=t.cell(0,1);shade(c,SOFT);margins(c,95,140,95,140);topic=re.sub(r'(?i)^topic\s*\d+\s*[:.)-]?\s*','',x['title']).strip() or x['title'];cp(c,f'Topic {n}: {topic}',10.2,True,NAVY,3)
   if x['items']:cp(c,' • '.join(x['items']),8.2,False,MUTED)
   p=doc.add_paragraph();p.paragraph_format.space_after=Pt(1)
 outcomes=[x for x in data.get('learning_outcomes',[]) if str(x).strip()]
 if outcomes:
  heading(doc,'Learning outcomes',14)
  for i,x in enumerate(outcomes,1):p=doc.add_paragraph();p.paragraph_format.left_indent=Inches(.25);p.paragraph_format.first_line_indent=Inches(-.25);p.paragraph_format.space_after=Pt(4);run(p,f'LO{i}  ',8.6,True,BLUE);run(p,x,8.6)
 doc.add_page_break();heading(doc,'Fees and course details')
 if before not in (None,''):
  para(doc,f"Published fee: {money(before)} before GST. GST: {money(gst)}. Total: {money(total if total not in (None,'') else Decimal(str(before))+Decimal(str(gst or 0)))} after GST.",9.5,after=9,line=1.2)
 if wsq and data.get('funding_scenarios'):
  rows=data['funding_scenarios'];t=doc.add_table(1,4);t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
  for i,h in enumerate(['Scenario','Funding','Before GST','After GST']):c=t.cell(0,i);shade(c,NAVY);margins(c,95,85,95,85);cp(c,h,7.8,True,WHITE);border(c)
  for ri,x in enumerate(rows):
   cells=t.add_row().cells;vals=[x.get('label',''),money(x.get('funding_amount')),money(x.get('payable_before_gst')),money(x.get('payable_including_gst'))]
   for i,v in enumerate(vals):c=cells[i];shade(c,WHITE if ri%2==0 else SOFT);margins(c,90,85,90,85);cp(c,v,8,i==3,NAVY if i==3 else INK);border(c)
  para(doc,'Funding and final payable amounts are subject to eligibility and official approval. GST is shown separately from the course fee.',7.8,False,MUTED,after=8,before=5)
  if data.get('funding_validity'):para(doc,'Funding validity: '+str(data['funding_validity']),8.2,False,MUTED)
 if badges:
  heading(doc,'Eligible support and course benefits',14)
  notes=data.get('badge_notes',{})
  for x in badges:para(doc,x+'  '+str(notes.get(x,'')),8.8,True if not notes.get(x) else False,BLUE if not notes.get(x) else INK,after=4)
 details=[('Duration',data.get('duration')),('Training and assessment',data.get('hours')),('Mode',data.get('mode')),('Venue',data.get('venue')),('Schedule',data.get('schedule')),('Assessment',data.get('assessment')),('Who should attend',data.get('who_should_attend')),('Certification',data.get('certification'))]
 heading(doc,'Plan your attendance',14);t=doc.add_table(0,2);t.autofit=False;borderless(t);t.columns[0].width=Inches(1.45);t.columns[1].width=Inches(5.5)
 for k,v in details:
  if not v:continue
  a,b=t.add_row().cells
  for c in (a,b):margins(c,70,90,70,90);border(c,'E2EAF1')
  shade(a,SOFT);cp(a,k,8.2,True,BLUE);cp(b,str(v),8.2)
 doc.add_paragraph().paragraph_format.space_after=Pt(1);registration_block(doc,url,'Ready to build your next capability?')
 para(doc,data.get('contact') or 'Enquiries: enquiry@tertiaryinfotech.com  ·  +65 6100 0613',8.3,False,MUTED,after=0)
 doc.core_properties.title=f'{title} Course Brochure';doc.core_properties.subject=f'{code} course description and fees';doc.core_properties.author='Tertiary Infotech Academy';Path(out).parent.mkdir(parents=True,exist_ok=True);doc.save(out)

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('input');a.add_argument('output');a.add_argument('--logo',default=str(Path(__file__).resolve().parent.parent/'assets'/'tia-logo-mark.png'));x=a.parse_args();build(json.load(open(x.input)),x.output,x.logo);print(x.output)
