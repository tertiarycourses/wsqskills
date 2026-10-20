#!/usr/bin/env python3
"""Archive old brochure files, upload current DOCX/PDF, and emit Drive links."""
import argparse,json,subprocess,sys
from pathlib import Path

def run(cmd,check=True):
 p=subprocess.run(cmd,text=True,capture_output=True)
 if check and p.returncode: raise RuntimeError((p.stderr or p.stdout).strip())
 return p.stdout.strip()
def remote(fid,path=''):return f'gdrive,root_folder_id={fid}:{path}'
def items(fid,path=''):
 s=run(['rclone','lsjson',remote(fid,path),'--max-depth','1'])
 return json.loads(s or '[]')
def main():
 a=argparse.ArgumentParser();a.add_argument('--folder-id',required=True,help='Verified Brochure folder ID');a.add_argument('--docx',required=True);a.add_argument('--pdf',required=True);a.add_argument('--dry-run',action='store_true');x=a.parse_args()
 docx=Path(x.docx).resolve();pdf=Path(x.pdf).resolve()
 for p in (docx,pdf):
  if not p.is_file() or p.stat().st_size==0:raise SystemExit(f'missing output: {p}')
 root=items(x.folder_id);old=[i for i in root if i.get('Name') not in ('Archive','Malaysia','Ghana')]  # partner brochure subfolders (a C course may share its TGS folder) - never archive them
 plan={'folder_id':x.folder_id,'archive_created':not any(i.get('Name')=='Archive' and i.get('IsDir') for i in root),'archived':[i.get('Name') for i in old],'uploads':[docx.name,pdf.name]}
 if x.dry_run:print(json.dumps(plan,indent=2));return
 run(['rclone','mkdir',remote(x.folder_id,'Archive')])
 existing={i.get('Name') for i in items(x.folder_id,'Archive')}
 for i in old:
  name=i['Name'];dest=name
  if dest in existing:
   stem=Path(name).stem;suf=Path(name).suffix;n=2
   while f'{stem}-archived-{n}{suf}' in existing:n+=1
   dest=f'{stem}-archived-{n}{suf}'
  run(['rclone','moveto',remote(x.folder_id,name),remote(x.folder_id,'Archive/'+dest)])
  existing.add(dest)
 for p in (docx,pdf):run(['rclone','copyto',str(p),remote(x.folder_id,p.name),'--drive-keep-revision-forever'])
 now={i['Name']:i for i in items(x.folder_id)}
 if docx.name not in now or pdf.name not in now:raise RuntimeError('upload readback missing')
 pdf_url=run(['rclone','link',remote(x.folder_id,pdf.name)])
 docx_url=f"https://drive.google.com/file/d/{now[docx.name]['ID']}/view?usp=sharing"
 plan.update({'pdf_url':pdf_url,'docx_url':docx_url,'pdf_id':now[pdf.name]['ID'],'docx_id':now[docx.name]['ID'],'verified_root':sorted(now)})
 print(json.dumps(plan,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:print(f'ERROR: {e}',file=sys.stderr);raise
