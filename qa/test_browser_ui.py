"""Offline Chromium smoke tests for the static public companion."""
import json,tempfile,os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
checks=[];errors=[];net=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':1024},accept_downloads=True)
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:net.append(r.url) if r.url.startswith(('https://','http://')) else None)
 page.set_content((root/'docs/index.html').read_text(),wait_until='load');page.wait_for_selector('.metric')
 assert page.locator('#diagnosis').inner_text().startswith('Selection excess');assert page.locator('#rows tr').count()==25
 checks.append('default 5x5: 25 candidate rows and exact decomposition')
 page.locator('#grid').select_option('3x3');page.locator('#run').click();assert page.locator('#rows tr').count()==9;assert page.locator('#sets').inner_text().find('/126')>=0;checks.append('3x3 screen and 126 subsets')
 page.locator('#grid').select_option('5x5');page.locator('#file').set_input_files(str(root/'docs/example.csv'));page.wait_for_function("document.querySelector('#rows').children.length===25");assert 'User-provided' in page.locator('#inputKind').inner_text();checks.append('local file upload')
 with page.expect_download() as d:page.locator('#save').click()
 exported=json.loads(Path(d.value.path()).read_text());assert exported['n_exact_subsets']==12650;checks.append('result JSON export')
 with page.expect_download() as d:page.locator('#template').click()
 assert Path(d.value.path()).read_text().startswith('day,interval,ev_kwh,pv_kwh');checks.append('example CSV export')
 page.locator('#input').fill('day,interval,ev_kwh,pv_kwh\n2024-01-01,0,-1,0');page.locator('#run').click();assert page.locator('#error').inner_text();assert page.locator('#save').is_disabled();checks.append('invalid data rejected; stale results cleared')
 page.locator('#example').click();assert page.locator('#save').is_enabled();checks.append('example reset')
 if os.environ.get('PIAF_UI_SCREENSHOTS'): page.screenshot(path=str(Path(os.environ['PIAF_UI_SCREENSHOTS'])/'desktop.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks.append('mobile viewport no horizontal overflow')
 if os.environ.get('PIAF_UI_SCREENSHOTS'): page.screenshot(path=str(Path(os.environ['PIAF_UI_SCREENSHOTS'])/'mobile.png'),full_page=True)
 b.close()
assert not errors,errors;assert not net,net
print(json.dumps({'status':'PASS','checks':checks,'page_errors':errors,'external_network_requests':net},indent=2))
