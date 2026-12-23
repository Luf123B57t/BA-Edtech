"""Verify computations, PDF/PNG readability and file hashes; optionally seal package."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image
from pypdf import PdfReader
import pypdfium2 as pdfium


def verify(root,seal=False,archive=False):
    def read(name):
        with (root/'data'/name).open(newline='') as f:return list(csv.DictReader(f))
    summary=json.loads((root/'data/planning_summary.json').read_text())
    weekly=read('weekly_forecast_inputs.csv'); daily=read('daily_forecast_inputs.csv')
    staff=read('weekly_staffing_plan.csv'); capacity=read('weekly_capacity_plan.csv');marketing=read('weekly_marketing_allocation.csv')
    costs=read('weekly_cost_summary.csv'); outcomes=read('retrospective_plan_outcomes.csv')
    assert len(weekly)==len(staff)==len(capacity)==len(marketing)==len(outcomes)==8
    assert len(daily)==56 and len(costs)==4
    for r in weekly:
        exact=sum(Decimal(d['point']) for d in daily if d['category']==r['category'] and r['week_start']<=d['date']<=r['week_end'])
        assert exact==Decimal(r['expected_registrations'])
    assert sum(int(r['additional_staff']) for r in staff)==summary['additional_staff']==3
    assert sum(int(r['additional_staffing_cost_vnd']) for r in staff)==summary['additional_staffing_cost_vnd']==30_000_000
    assert sum(int(r['additional_capacity']) for r in capacity)==summary['additional_capacity']==120
    assert sum(int(r['marketing_allocated_vnd']) for r in marketing)==summary['marketing_allocated_vnd']==7_999_998
    for w in costs:
        assigned=sum(int(r['marketing_allocated_vnd']) for r in marketing if r['week_start']==w['week_start'])
        assert assigned+int(w['marketing_retained_vnd'])==int(w['marketing_reserved_vnd'])
        assert int(w['combined_planning_budget_vnd'])==int(w['additional_staffing_cost_vnd'])+int(w['marketing_reserved_vnd'])
    assert sum(int(r['remaining_shortage']) for r in outcomes)==894
    assert sum(int(r['remaining_shortage'])>0 for r in outcomes)==5
    media=[]
    for pdf in sorted((root/'figures').glob('*.pdf')):
        assert len(PdfReader(pdf).pages)==1 and pdf.stat().st_size>1000
        doc=pdfium.PdfDocument(str(pdf)); page=doc[0]; bitmap=page.render(scale=1).to_pil()
        assert bitmap.getextrema()!=((255,255),(255,255),(255,255))
        text=page.get_textpage().get_text_range()
        assert '2026' in text and 'Illustrative' in text
        doc.close()
        png=pdf.with_suffix('.png')
        with Image.open(png) as im:
            im.load();assert im.width>=2800 and im.height>=1200
            assert abs(im.info['dpi'][0]-300)<1
        media.append(pdf.name)
    assert len(media)==7
    screenshots=json.loads((root/'evidence/screenshot_manifest.json').read_text())
    for shot in screenshots['screenshots']:
        if shot['status']=='PASS':
            with Image.open(root/shot['path']) as im:im.load();assert im.width>1000 and im.height>700
    # Only explicit package paths are scanned; no user credentials or environment is read.
    for p in root.rglob('*'):
        if p.is_file():
            assert not (p.name in ('secrets.toml','.env','auth.json') or p.suffix in ('.key','.pem'))
    if not seal:
        for line in (root/'SHA256SUMS').read_text().splitlines():
            digest,name=line.split('  ',1);assert sha256((root/name).read_bytes()).hexdigest()==digest,name
    result={'status':'PASS','csv_consistency':'PASS','readable_pdfs':media,'png_resolution':'300 DPI',
            'screen_capture_count':sum(s['status']=='PASS' for s in screenshots['screenshots']),
            'missing_screenshots':[s['path'] for s in screenshots['screenshots'] if s['status']!='PASS'],
            'scope':'Package validation; deployment status is in public_deployment_check.json'}
    if seal:
        (root/'evidence/package_validation.json').write_text(json.dumps(result,indent=2)+'\n')
        files=sorted(p for p in root.rglob('*') if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts)
        (root/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(root).as_posix()+'\n' for p in files))
    if archive:
        target=root.parent/'BA-EdTech-Business-Planning-Evidence.zip'
        with ZipFile(target,'w',ZIP_DEFLATED) as z:
            for p in sorted(root.rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts:z.write(p,root.name+'/'+p.relative_to(root).as_posix())
        with TemporaryDirectory() as tmp,ZipFile(target) as z:
            assert z.testzip() is None
            z.extractall(tmp)
            extracted=Path(tmp)/root.name
            for line in (extracted/'SHA256SUMS').read_text().splitlines():
                digest,name=line.split('  ',1);assert sha256((extracted/name).read_bytes()).hexdigest()==digest
        result['zip_extract_and_hashes']='PASS'
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--seal',action='store_true');p.add_argument('--zip',action='store_true')
    a=p.parse_args();verify(a.output.resolve(),a.seal,a.zip)
