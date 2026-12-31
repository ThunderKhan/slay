"""Check the locally served static export without executing SLAY commands."""

from playwright.sync_api import sync_playwright
import os
import hashlib
from ipaddress import ip_address
from pathlib import Path
from tempfile import gettempdir
from urllib.parse import urlsplit

if not __debug__:
    raise SystemExit("Browser smoke requires Python assertions; run without -O or PYTHONOPTIMIZE.")


def local_url(value: str) -> str:
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        if (parsed.scheme not in ("http", "https") or not host or
                parsed.username is not None or parsed.password is not None or parsed.port == 0):
            raise ValueError
        if host != "localhost" and not ip_address(host).is_loopback:
            raise ValueError
    except (ValueError, UnicodeError):
        raise SystemExit("SLAY_SITE_URL must be an HTTP(S) loopback URL without credentials.") from None
    return value


# Validate configuration before starting Chromium.
url = local_url(os.environ.get("SLAY_SITE_URL", "http://127.0.0.1:8427"))
output_value = os.environ.get("SLAY_SCREENSHOTS")
try:
    if output_value is None:
        output_value = gettempdir()
    output = Path(output_value).expanduser()
    if not output_value or not output.is_dir() or not os.access(output, os.W_OK):
        raise ValueError
except (ValueError, RuntimeError, OSError):
    raise SystemExit("SLAY_SCREENSHOTS must be an existing writable directory.") from None

chromium = os.environ.get("SLAY_CHROMIUM")
if chromium is not None:
    try:
        executable = Path(chromium).expanduser()
        if not chromium or not executable.is_file() or not os.access(executable, os.X_OK):
            raise ValueError
        chromium = str(executable)
    except (ValueError, RuntimeError, OSError):
        raise SystemExit("SLAY_CHROMIUM must be an existing executable file.") from None

with sync_playwright() as pw:
 with pw.chromium.launch(executable_path=chromium,args=['--no-sandbox']) as browser:
  for width,height,name in [(1440,900,'desktop'),(390,844,'mobile'),(320,700,'narrow')]:
   with browser.new_context(viewport={'width':width,'height':height},permissions=['clipboard-read','clipboard-write'],reduced_motion='reduce') as ctx:
    page=ctx.new_page();errors=[];bad=[];failed=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda response:bad.append((response.status,response.url)) if response.status>=400 else None)
    page.on('requestfailed',lambda request:failed.append((request.failure,request.url)))
    page.goto(url,wait_until='networkidle');page.evaluate("document.fonts.ready")
    assert not errors and not bad and not failed, (name,'page/network errors',errors,bad,failed)
    assert page.locator("h1").count()==1
    sections=page.locator('main > section')
    fonts=page.evaluate("Object.fromEntries(Array.from(document.fonts, f => [f.family, f.status]))")
    print(name,'sections',sections.count(),'layout',page.evaluate("({scroll:document.documentElement.scrollWidth,view:innerWidth})"),'fonts',fonts,flush=True)
    assert all(fonts.get(family)=='loaded' for family in ('zalando','ubuntuMono','appFace')), (name,'required local fonts not loaded',fonts)
    assert sections.count()==8
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab=page.get_by_role('tablist',name='Operating system')
    for os in ("Windows","macOS","Linux"):
     tab.first.get_by_role('tab',name=os).click()
     assert tab.last.get_by_role('tab',name=os).get_attribute('aria-selected')=='true'
     panel=page.get_by_role('tabpanel').first
     expected=panel.locator('code').text_content()
     assert expected and '\n' not in expected
     assert len(expected)==(166 if os=="Windows" else 163)
     assert panel.locator('pre').get_attribute('translate')=='no'
     verified_digest=('977ee59d1b71c517e2a47cecd79512b45be33a5724f25262eb1a8d790cd0690c' if os=="Windows" else
                      '4ccf4f00619e7fb0168614f9d4ddb8ebbd04a0dbe8fccd9b18b71c8cfc0ae176')
     assert hashlib.sha256(expected.encode()).hexdigest()==verified_digest
     panel.get_by_role("button",name="Copy install command").click()
     assert page.evaluate("navigator.clipboard.readText()")==expected
     toggle=page.locator('#install').get_by_role('button',name='View full command')
     toggle.click()
     assert toggle.count()==0 and page.locator('#install').get_by_role('button',name='Collapse command').get_attribute('aria-expanded')=='true'
     assert panel.locator('code').text_content()==expected
     assert panel.locator('pre').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
     panel.get_by_role("button",name="Copy install command").click()
     assert page.evaluate("navigator.clipboard.readText()")==expected
     page.locator('#install').get_by_role('button',name='Collapse command').click()
    # Keyboard and both synchronized installers.
    tab.first.get_by_role('tab',name="Linux").press('ArrowRight')
    assert tab.last.locator('[aria-selected=true]').count()==1 and tab.first.locator('[aria-selected=true]').inner_text()==tab.last.locator('[aria-selected=true]').inner_text()
    modes=page.get_by_role('tablist',name='Example output modes')
    for mode in ('JSON','JSON stream','Terminal'):
     modes.get_by_role('tab',name=mode,exact=True).click()
     assert modes.get_by_role('tab',name=mode,exact=True).get_attribute('aria-selected')=='true'
    bench=page.locator('#benchmarks')
    assert '2.56' in bench.inner_text() and '213.54' in bench.inner_text()
    for label,slay,npkill in [('Prior build','4.51','227.43'),('Study 1','2.81','237.02'),('Study 2','2.75','227.12'),('Current','2.56','213.54')]:
     btn=bench.get_by_role('button',name=label,exact=False)
     btn.click()
     assert btn.get_attribute('aria-pressed')=='true'
     assert slay in bench.locator('[aria-live=polite]').inner_text() and npkill in bench.inner_text()
    assert '720ff8f' in bench.locator('[aria-live=polite]').inner_text()
    if width<960:
     b=page.get_by_role('button',name='Menu',exact=True);b.click();page.get_by_role('navigation',name='Mobile').get_by_text('Preview',exact=True).click();assert b.is_visible()
    dead=page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.getAttribute('href')).filter(h=>!document.querySelector(h))""")
    assert not dead,dead
    assert page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
    assert not errors and not bad and not failed, (name,'page/network errors',errors,bad,failed)
    bad_overflow=page.evaluate("""Array.from(document.querySelectorAll('main > section')).flatMap(s=>Array.from(s.querySelectorAll('*')).filter(e=>e.clientWidth>0 && e.scrollWidth>e.clientWidth+5 && (getComputedStyle(e).overflowX==='visible') && !['svg','path','rect','g','i','span'].includes(e.tagName.toLowerCase())).slice(0,12).map(e=>[e.tagName,e.scrollWidth,e.clientWidth,e.innerText?.substring(0,50)]))""")
    assert not bad_overflow, bad_overflow
    page.evaluate('window.scrollTo(0,0)');page.screenshot(path=output/('slay-prized-'+name+'.png'),full_page=False)
    page.screenshot(path=output/('slay-prized-'+name+'-full.png'),full_page=True)
    print(name,'PASS copy / all sections / platform / output tabs / benchmark / fonts / all local links / no page/network errors',flush=True)
