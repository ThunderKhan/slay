from playwright.sync_api import sync_playwright
import os
from pathlib import Path
# Test only a user-started local static web server. No Slay command is executed.
url=os.environ.get('SLAY_SITE_URL','http://127.0.0.1:8427')
output=Path(os.environ.get('SLAY_SCREENSHOTS','/tmp'))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('SLAY_CHROMIUM'),args=['--no-sandbox'])
 for width,height,name in [(1440,900,'desktop'),(390,844,'mobile'),(320,700,'narrow')]:
  ctx=browser.new_context(viewport={'width':width,'height':height},permissions=['clipboard-read','clipboard-write'],reduced_motion='reduce')
  page=ctx.new_page();errors=[];bad=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda response:bad.append((response.status,response.url)) if response.status>=400 else None)
  page.goto(url,wait_until='networkidle');page.evaluate("document.fonts.ready")
  assert page.locator("h1").count()==1
  sections=page.locator('main > section')
  print(name,'sections',sections.count(),'layout',page.evaluate("({scroll:document.documentElement.scrollWidth,view:innerWidth,fonts:document.fonts.check('15px zalando')})"),flush=True)
  assert sections.count()==8
  assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
  tab=page.get_by_role('tablist',name='Operating system')
  for os in ("Windows","macOS","Linux"):
   tab.first.get_by_role('tab',name=os).click()
   assert tab.last.get_by_role('tab',name=os).get_attribute('aria-selected')=='true'
   panel=page.get_by_role('tabpanel').first
   expected=panel.locator('code').inner_text()
   assert ("slay.exe" in expected)==(os=="Windows")
   assert 'git checkout --detach f31fe510510005433c55981ce224745cbd90d8db' in expected
   panel.get_by_role("button",name="Copy build commands").click()
   assert page.evaluate("navigator.clipboard.readText()")==expected
  # Keyboard and both synchronized installers.
  tab.first.get_by_role('tab',name="Linux").press('ArrowRight')
  assert tab.last.locator('[aria-selected=true]').count()==1 and tab.first.locator('[aria-selected=true]').inner_text()==tab.last.locator('[aria-selected=true]').inner_text()
  modes=page.get_by_role('tablist',name='Example output modes')
  for mode in ('JSON','JSON stream','Terminal'):
   modes.get_by_role('tab',name=mode,exact=True).click()
   assert modes.get_by_role('tab',name=mode,exact=True).get_attribute('aria-selected')=='true'
  assert '4.51' in page.locator('#benchmarks').inner_text()
  page.locator('#benchmarks').get_by_role('button',name='Study 2',exact=False).click();assert '2.75' in page.locator('#benchmarks').inner_text()
  page.locator('#benchmarks').get_by_role('button',name='Integrated',exact=False).click()
  if width<960:
   b=page.get_by_role('button',name='Menu',exact=True);b.click();page.get_by_role('navigation',name='Mobile').get_by_text('Preview',exact=True).click();assert b.is_visible()
  dead=page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.getAttribute('href')).filter(h=>!document.querySelector(h))""")
  assert not dead,dead
  assert page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
  assert not errors and not bad, (errors,bad)
  bad_overflow=page.evaluate("""Array.from(document.querySelectorAll('main > section')).flatMap(s=>Array.from(s.querySelectorAll('*')).filter(e=>e.clientWidth>0 && e.scrollWidth>e.clientWidth+5 && (getComputedStyle(e).overflowX==='visible') && !['svg','path','rect','g','i','span'].includes(e.tagName.toLowerCase())).slice(0,12).map(e=>[e.tagName,e.scrollWidth,e.clientWidth,e.innerText?.substring(0,50)]))""")
  assert not bad_overflow, bad_overflow
  page.evaluate('window.scrollTo(0,0)');page.screenshot(path=output/('slay-prized-'+name+'.png'),full_page=False)
  page.screenshot(path=output/('slay-prized-'+name+'-full.png'),full_page=True)
  print(name,'PASS copy / all sections / platform / output tabs / benchmark / fonts / all local links / no page/network errors',flush=True)
  ctx.close()
 browser.close()
