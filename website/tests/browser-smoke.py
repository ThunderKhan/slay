"""Check the locally served static export without executing SLAY commands."""

from playwright.sync_api import expect, sync_playwright
import os
import hashlib
from ipaddress import ip_address
from pathlib import Path
from tempfile import gettempdir, mkdtemp
from urllib.parse import urlsplit

if not __debug__:
    raise SystemExit("Browser smoke requires Python assertions; run without -O or PYTHONOPTIMIZE.")


def local_url(value: str) -> str:
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        # Chromium URL parsing rejects scoped IPv6 literals even when ip_address accepts them.
        if (parsed.scheme not in ("http", "https") or not host or "%" in host or
                parsed.username is not None or parsed.password is not None or parsed.port == 0):
            raise ValueError
        if host != "localhost" and not ip_address(host).is_loopback:
            raise ValueError
    except (ValueError, UnicodeError):
        raise SystemExit("SLAY_SITE_URL must be an HTTP(S) loopback URL without credentials.") from None
    return value


def web_origin(value: str):
    """Normalize an HTTP(S) browser origin, not all loopback aliases."""
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        if (parsed.scheme not in ("http", "https") or not host or
                parsed.username is not None or parsed.password is not None or parsed.port == 0):
            return None
        try:
            host = ip_address(host).compressed
        except ValueError:
            host = host.lower()
        port = parsed.port if parsed.port is not None else (443 if parsed.scheme == "https" else 80)
        return parsed.scheme, host, port
    except (ValueError, UnicodeError):
        return None


def guard_local_requests(context, url: str, blocked: list) -> None:
    """Abort direct off-origin HTTP(S) requests and report any redirect drift."""
    allowed = web_origin(url)
    assert allowed is not None

    def route_local(route):
        requested = web_origin(route.request.url)
        if requested == allowed:
            route.continue_()
        else:
            blocked.append((route.request.resource_type, requested))
            route.abort("blockedbyclient")

    def observe_redirect(request):
        # Playwright routing may only see the first URL in a redirect chain.
        # Report unexpected origins there too, without rewriting local responses.
        if request.redirected_from is not None and web_origin(request.url) != allowed:
            blocked.append(("redirect", web_origin(request.url)))

    context.route("**/*", route_local)
    context.on("request", observe_redirect)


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

def assert_healthy_images(page, viewport_name: str) -> None:
    # Network-idle does not request an offscreen lazy image. Scroll as a user
    # would before checking actual decoded dimensions. Count the key artwork
    # too: an onError text fallback must not make a missing image silently pass.
    for asset, count in (("wordmark.svg", 3), ("terminal.svg", 2)):
        images = page.locator(f'img[src$="/assets/{asset}"]')
        expect(images, f"{viewport_name}: expected {count} {asset} placements").to_have_count(count)
    for image in page.locator("img").all():
        src = image.get_attribute("src")
        image.scroll_into_view_if_needed()
        expect(image, f"{viewport_name}: image did not load: {src}").to_have_js_property("complete", True)
        assert image.evaluate("async e => { await e.decode(); return e.naturalWidth > 0 && e.naturalHeight > 0 }"), (viewport_name, "undecodable image", src)


def assert_install_copy(page, panel, expected: str) -> None:
    # Wait for a new copy announcement, not feedback from the previous press.
    button = panel.get_by_role("button", name="Copy install command")
    live = button.locator('[aria-live="polite"]')
    expect(live).to_have_text("", timeout=4000)
    # Reset the real clipboard so an earlier successful copy cannot mask a no-op.
    sentinel = "SLAY browser smoke: clipboard reset"
    page.evaluate("value => navigator.clipboard.writeText(value)", sentinel)
    assert page.evaluate("navigator.clipboard.readText()") == sentinel
    # Observe the brief real live-region announcement before clicking; a slow
    # test runner must not fail merely because it sampled after the notice expired.
    region = live.element_handle()
    assert region is not None
    region.evaluate("""node => {
      node.smokeCopied = false;
      node.smokeObserver = new MutationObserver(() => {
        if (node.textContent === 'Copied') node.smokeCopied = true;
      });
      node.smokeObserver.observe(node, {childList: true, characterData: true, subtree: true});
    }""")
    try:
        button.click()
        page.wait_for_function("node => node.smokeCopied === true", arg=region, timeout=5000)
        assert page.evaluate("navigator.clipboard.readText()") == expected, "Copy did not replace the clipboard sentinel"
    finally:
        region.evaluate("node => { node.smokeObserver.disconnect(); delete node.smokeObserver; delete node.smokeCopied; }")
        region.dispose()


def verify_copy_ordering(browser, url):
    """Control clipboard promise order without writing to the real clipboard."""
    with browser.new_context(viewport={"width": 1440, "height": 900},
                             permissions=["clipboard-read", "clipboard-write"],
                             reduced_motion="reduce", service_workers="block") as ctx:
        # Apply the same local-origin boundary to isolated clipboard tests.
        external = []
        guard_local_requests(ctx, url, external)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(url, wait_until="networkidle")
        page.evaluate("""() => {
            window.__slayCopyTestWrites = [];
            Object.defineProperty(navigator.clipboard, "writeText", {
                configurable: true,
                value: text => new Promise((resolve, reject) => {
                    window.__slayCopyTestWrites.push({text, resolve, reject});
                })
            });
        }""")

        hero = page.locator("#install")
        closing = page.locator("main > section").last
        tabs = page.get_by_role("tablist", name="Operating system")
        copy = hero.get_by_role("button", name="Copy install command")
        commands = []

        def select(platform, from_closing=False):
            (tabs.last if from_closing else tabs.first).get_by_role("tab", name=platform).click()
            for tablist in (tabs.first, tabs.last):
                assert tablist.get_by_role("tab", name=platform).get_attribute("aria-selected") == "true"
            value = hero.get_by_role("tabpanel").locator('pre[role="region"] code').text_content()
            assert value == closing.get_by_role("tabpanel").locator('pre[role="region"] code').text_content()
            return value

        def queue(value):
            copy.click()
            commands.append(value)
            page.wait_for_function("(count) => window.__slayCopyTestWrites.length === count",
                                   arg=len(commands), timeout=5000)
            assert page.evaluate("window.__slayCopyTestWrites.map(write => write.text)") == commands

        def settle(index, success):
            page.evaluate("""async ([index, success]) => {
                const write = window.__slayCopyTestWrites[index];
                if (success) write.resolve();
                else write.reject(new DOMException("Synthetic clipboard denial", "NotAllowedError"));
                // Await React's update, not a fixed sleep or an unbounded test retry.
                await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            }""", [index, success])

        def neutral(scope):
            button = scope.get_by_role("button", name="Copy install command")
            assert button.get_attribute("data-copied") is None
            assert button.get_attribute("data-copy-failed") is None
            assert button.locator("[aria-live=polite]").text_content() == ""
            assert scope.get_by_role("status").text_content() == ""

        # Old platform promises cannot report a result on the new platform.
        windows = select("Windows")
        queue(windows)
        queue(windows)
        linux = select("Linux", from_closing=True)
        # All platforms now share the command; old platform promise results
        # must still be discarded when their keyed tab panel unmounts.
        assert windows == linux == "npx ThunderKhan/slay install"
        for index, success in ((0, True), (1, False)):
            settle(index, success)
            assert hero.get_by_role("tabpanel").locator('pre[role="region"] code').text_content() == linux
            neutral(hero)
            neutral(closing)

        # Two clicks on the same mounted platform: newer success wins over older rejection.
        queue(linux)
        queue(linux)
        settle(3, True)
        assert copy.locator("[aria-live=polite]").text_content() == "Copied"
        assert copy.get_attribute("data-copied") == "true"
        settle(2, False)
        assert copy.get_attribute("data-copy-failed") is None, "Older rejection replaced latest success"
        assert hero.get_by_role("status").text_content() == "", "Older rejection exposed a stale failure"

        # Reverse the outcomes: a stale successful write must not erase the newer failure.
        queue(linux)
        queue(linux)
        settle(5, False)
        failure = hero.get_by_role("status").text_content()
        assert "Couldn't copy" in failure
        assert copy.get_attribute("data-copy-failed") == "true"
        settle(4, True)
        assert hero.get_by_role("status").text_content() == failure
        assert copy.get_attribute("data-copy-failed") == "true", "Older success replaced latest failure"
        assert copy.get_attribute("data-copied") is None, "Older success announced a stale copy"
        neutral(closing)
        assert not errors and not external, ("copy ordering", errors, external)
        print("PASS async clipboard ordering: OS switch, latest success, latest failure", flush=True)


# Keep one run's evidence separate from previous or parallel runs in this output parent.
try:
    output = Path(mkdtemp(prefix="slay-browser-smoke-", dir=output))
except OSError:
    raise SystemExit("Could not create a unique browser smoke screenshot directory.") from None
print(f"Browser smoke screenshots: {output}", flush=True)

with sync_playwright() as pw:
 with pw.chromium.launch(executable_path=chromium,args=['--no-sandbox']) as browser:
  verify_copy_ordering(browser, url)
  for width,height,name in [(1440,900,'desktop'),(390,844,'mobile'),(320,700,'narrow')]:
   with browser.new_context(viewport={'width':width,'height':height},permissions=['clipboard-read','clipboard-write'],reduced_motion='reduce',service_workers='block') as ctx:
    blocked=[]
    guard_local_requests(ctx,url,blocked)
    page=ctx.new_page();errors=[];bad=[];failed=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda response:bad.append((response.status,response.url)) if response.status>=400 else None)
    page.on('requestfailed',lambda request:failed.append((request.failure,request.url)))
    page.goto(url,wait_until='networkidle');page.evaluate("document.fonts.ready")
    assert not blocked, (name,'unexpected browser origins',blocked)
    assert not errors and not bad and not failed, (name,'page/network errors',errors,bad,failed)
    assert page.locator("h1").count()==1
    sections=page.locator('main > section')
    fonts=page.evaluate("Object.fromEntries(Array.from(document.fonts, f => [f.family, f.status]))")
    print(name,'sections',sections.count(),'layout',page.evaluate("({scroll:document.documentElement.scrollWidth,view:innerWidth})"),'fonts',fonts,flush=True)
    assert all(fonts.get(family)=='loaded' for family in ('zalando','ubuntuMono','appFace')), (name,'required local fonts not loaded',fonts)
    assert sections.count()==8
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    preview_source='https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/'
    legacy_guide=preview_source+'docs/PREVIEW_INSTALL.md'
    preview_guide='https://github.com/ThunderKhan/slay/blob/main/npm-slay/README.md'
    footer_guide=page.locator('footer').get_by_role('link',name='Install guide',exact=True)
    assert footer_guide.get_attribute('href')==preview_guide, (name,'footer installer guide',footer_guide.get_attribute('href'))
    preview_core='https://github.com/ThunderKhan/slay/blob/57a1b92db217defad6b85bb2efaf85bf829ea79a/'
    cli_guide=page.locator('footer').get_by_role('link',name='CLI guide',exact=True)
    assert cli_guide.get_attribute('href')==preview_core+'docs/CLI_QUICK_REFERENCE.md', (name,'CLI guide must match installed preview')
    platforms=page.get_by_role('list',name='Source preview platform support')
    for system,mode in [('Linux','Guarded cleanup'),('macOS','Local cleanup'),('Windows','Local NTFS cleanup')]:
     assert mode in platforms.get_by_role('listitem').filter(has_text=system).inner_text(), (name,system,'pinned preview capability')
    tab=page.get_by_role('tablist',name='Operating system')
    assert tab.count()==2, (name,'expected two installers')
    closing=page.locator('main > section').filter(has=page.get_by_role('heading',name='Install the SLAY preview.',exact=True))
    for os in ("Windows","macOS","Linux"):
     tab.first.get_by_role('tab',name=os).click()
     assert tab.last.get_by_role('tab',name=os).get_attribute('aria-selected')=='true'
     panel=page.get_by_role('tabpanel').first
     expected=panel.locator('pre[role="region"] code').text_content()
     assert expected and '\n' not in expected
     assert expected=="npx ThunderKhan/slay install"
     assert panel.locator('pre[role="region"]').get_attribute('translate')=='no'
     verified_digest=hashlib.sha256(b"npx ThunderKhan/slay install").hexdigest()
     assert hashlib.sha256(expected.encode()).hexdigest()==verified_digest
     for placement,installer in enumerate(tab.all()):
      selected=installer.get_by_role('tab',name=os,exact=True)
      assert selected.get_attribute('aria-selected')=='true', (name,placement,os,'selected tab')
      checked_panel=installer.locator('..').get_by_role('tabpanel')
      assert checked_panel.get_attribute('id')==selected.get_attribute('aria-controls'), (name,placement,os,'panel association')
      assert checked_panel.get_attribute('aria-labelledby')==selected.get_attribute('id'), (name,placement,os,'panel label')
      expected_scope={"Linux":"Linux: guarded cleanup.","macOS":"macOS: trusted idle local workspaces only.","Windows":"Windows: trusted idle local workspaces on fixed NTFS only."}[os]
      details=checked_panel.inner_text()
      assert 'Source preview 57a1b92' in details and expected_scope in details and 'Node 22.15+' in details and 'npm global bin on PATH' in details and 'No released binary' in details, (name,placement,os,'version, prerequisites and removal scope')
      actual=checked_panel.locator('pre[role="region"] code').text_content()
      assert actual==expected and hashlib.sha256(actual.encode()).hexdigest()==verified_digest, (name,placement,os,'exact preview command')
      assert checked_panel.locator('pre[role="region"]').get_attribute('translate')=='no', (name,placement,os,'literal command translation')
      region_name=('Top' if placement == 0 else 'Closing')+' preview install command, scroll to inspect'
      region=checked_panel.get_by_role('region',name=region_name,exact=True)
      assert region.count()==1 and region.locator('code').text_content()==expected, (name,placement,os,'unique command region')
      assert checked_panel.get_by_role('button',name='View full command',exact=True).count()==1, (name,placement,os,'disclosure belongs to panel')
      assert checked_panel.get_by_role('status').count()==1, (name,placement,os,'status belongs to panel')
      guide_link=checked_panel.get_by_role('link',name='review source, prerequisites and uninstall',exact=True)
      fallback_link=checked_panel.get_by_role('link',name='Older pinned preview (macOS and Windows scan-only)',exact=True)
      assert guide_link.get_attribute('href')==preview_guide, (name,placement,os,'installer guide',guide_link.get_attribute('href'))
      assert fallback_link.get_attribute('href')==legacy_guide, (name,placement,os,'older pinned fallback guide',fallback_link.get_attribute('href'))
     assert_install_copy(page,panel,expected)
     toggle=page.locator('#install').get_by_role('button',name='View full command')
     toggle.click()
     assert toggle.count()==0 and page.locator('#install').get_by_role('button',name='Collapse command').get_attribute('aria-expanded')=='true'
     assert panel.locator('pre[role="region"] code').text_content()==expected
     assert panel.locator('pre[role="region"]').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
     assert_install_copy(page,panel,expected)
     page.locator('#install').get_by_role('button',name='Collapse command').click()
     # The closing installer is a second real entry point, not only a mirror of selection.
     closing_panel=closing.get_by_role('tabpanel',name=os,exact=True)
     closing_live=closing_panel.get_by_role('button',name='Copy install command').locator('[aria-live="polite"]')
     assert_install_copy(page,closing_panel,expected)
     closing.get_by_role('button',name='View full command').click()
     expect(closing.get_by_role('button',name='Collapse command')).to_have_attribute('aria-expanded','true')
     assert closing_panel.locator('pre[role="region"] code').text_content()==expected
     assert_install_copy(page,closing_panel,expected)
     closing.get_by_role('button',name='Collapse command').click()
     # Live success is temporary; the control returns to its idle state.
     if os=="Linux":
      expect(closing_live).to_have_text("",timeout=4000)
    # Keyboard and both synchronized installers.
    tab.first.get_by_role('tab',name="Linux").press('ArrowRight')
    assert tab.last.locator('[aria-selected=true]').count()==1 and tab.first.locator('[aria-selected=true]').inner_text()==tab.last.locator('[aria-selected=true]').inner_text()
    modes=page.get_by_role('tablist',name='Example output modes')
    for mode in ('JSON','JSON stream','Terminal'):
     modes.get_by_role('tab',name=mode,exact=True).click()
     assert modes.get_by_role('tab',name=mode,exact=True).get_attribute('aria-selected')=='true'
    bench=page.locator('#benchmarks')
    assert '4.48' in bench.inner_text() and '231.49' in bench.inner_text()
    report_prefix='https://github.com/ThunderKhan/slay/blob/'
    expected_runs=[
     ('Prior build','4.51','227.43','f31fe51','1ac3ad12e51cd686d436b60c7e9c1498ebb7f07d/docs/evidence/T014_STUDY_INTEGRATED.md'),
     ('Study 1','2.81','237.02','828bc63','a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md#first-run-conditions-and-provenance'),
     ('Study 2','2.75','227.12','912551c','a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md#replication-on-a-second-linux-runner'),
     ('Earlier','2.56','213.54','720ff8f','33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md'),
     ('Native','4.48','231.49','57a1b92','947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md'),
    ]
    results_link=bench.get_by_role('link',name='See measured results',exact=True)
    assert results_link.get_attribute('href')==report_prefix+expected_runs[-1][4], ('Native','benchmark report href',results_link.get_attribute('href'))
    for label,slay,npkill,revision,report in expected_runs:
     btn=bench.get_by_role('button',name=label,exact=False)
     btn.click()
     assert btn.get_attribute('aria-pressed')=='true'
     live=bench.locator('[aria-live=polite]').inner_text()
     assert slay in live and npkill in bench.inner_text()
     assert revision in live, (label,'benchmark revision',live)
     assert results_link.get_attribute('href')==report_prefix+report, (label,'benchmark report href',results_link.get_attribute('href'))
    if width<960:
     b=page.get_by_role('button',name='Menu',exact=True);b.click();page.get_by_role('navigation',name='Mobile').get_by_text('Preview',exact=True).click();assert b.is_visible()
    # Off-happy-path interaction regression on the actual narrow viewport.
    # Keep the normal loops above for all screen sizes; exercise the keyboard
    # and denied Clipboard API only once to bound smoke-test runtime.
    if name == 'narrow':
     menu_button=page.get_by_role('button',name='Menu',exact=True)
     assert menu_button.get_attribute('aria-expanded')=='false'
     menu_button.press('Enter')
     mobile_menu=page.get_by_role('navigation',name='Mobile',exact=True)
     mobile_menu.wait_for(state='visible')
     page.keyboard.press('Tab')
     assert mobile_menu.get_by_role('link',name='Preview',exact=True).evaluate('e=>e===document.activeElement')
     page.screenshot(path=output/'slay-prized-narrow-menu-open.png')
     page.keyboard.press('Escape')
     assert menu_button.get_attribute('aria-expanded')=='false' and mobile_menu.count()==0
     assert menu_button.evaluate('e=>e===document.activeElement')
     os_group=tab.last
     os_group.get_by_role('tab').first.focus()
     for key,position in [('End',2),('Home',0),('ArrowRight',1),('ArrowLeft',0)]:
      page.keyboard.press(key)
      active=os_group.get_by_role('tab').nth(position)
      assert active.get_attribute('aria-selected')=='true' and active.evaluate('e=>e===document.activeElement')
      assert tab.first.locator('[aria-selected=true]').inner_text()==active.inner_text()
     modes.get_by_role('tab',name='Terminal',exact=True).press('End')
     output_tab=modes.get_by_role('tab',name='JSON stream',exact=True)
     assert output_tab.get_attribute('aria-selected')=='true' and output_tab.evaluate('e=>e===document.activeElement')
     page.keyboard.press('Tab')
     assert page.get_by_role('tabpanel',name='JSON stream',exact=True).evaluate('e=>e===document.activeElement')
     output_tab.press('Home')
     assert modes.get_by_role('tab',name='Terminal',exact=True).get_attribute('aria-selected')=='true'

     # Deny only native writeText inside this isolated test page; leave the
     # real browser clipboard available for manual selection/retry checks.
     page.evaluate("""() => {
       const previous=Object.getOwnPropertyDescriptor(navigator.clipboard,'writeText');
       window.__slayRestoreClipboard=()=>{if(previous)Object.defineProperty(navigator.clipboard,'writeText',previous);else delete navigator.clipboard.writeText};
       Object.defineProperty(navigator.clipboard,'writeText',{configurable:true,value:()=>Promise.reject(new DOMException('QA denied','NotAllowedError'))});
     }""")
     compact=page.get_by_role('button',name='Copy slay -p',exact=True).first
     tab.first.get_by_role('tab',name='Linux',exact=True).click()
     installer=page.get_by_role('tabpanel',name='Linux',exact=True).first
     installer_copy=installer.get_by_role('button',name='Copy install command')
     installer_expected=installer.locator('pre[role="region"] code').text_content()
     try:
      compact.click()
      manual=page.get_by_role('textbox',name='Command to copy manually')
      manual.wait_for(state='visible')
      assert manual.get_attribute('readonly') is not None and manual.input_value()=='slay -p'
      manual.click()
      assert manual.evaluate('e=>e.selectionStart===0&&e.selectionEnd===e.value.length')
      page.keyboard.press('ControlOrMeta+c')
      assert page.evaluate('navigator.clipboard.readText()')=='slay -p'
      # A slow clipboard rejection must not move the command's retry hit target.
      page.evaluate("""() => Object.defineProperty(navigator.clipboard,'writeText',{
       configurable:true,value:()=>new Promise((resolve,reject)=>setTimeout(()=>reject(new DOMException('QA delayed denial','NotAllowedError')),1000))
      })""")
      installer_copy.scroll_into_view_if_needed()
      copy_before=installer_copy.bounding_box()
      assert copy_before is not None
      installer_copy.click()
      installer_status=installer.get_by_role('status').filter(has_text="Couldn't copy")
      installer_status.wait_for(state='visible')
      assert installer_status.text_content()=="Couldn't copy. Choose View full command and copy the text, or try Copy again."
      copy_after=installer_copy.bounding_box()
      assert copy_after is not None and max(abs(copy_after[k]-copy_before[k]) for k in copy_before)<=1, ('delayed denial moved retry target',copy_before,copy_after)
      command_rect=installer_copy.locator('xpath=..').bounding_box()
      status_rect=installer_status.bounding_box()
      assert command_rect is not None and status_rect is not None and status_rect['y']>=command_rect['y']+command_rect['height']-1, 'delayed denial guidance must remain below the command'
      page.screenshot(path=output/'slay-prized-narrow-copy-denied.png')
      installer.get_by_role('button',name='View full command').click()
      installer_status.filter(has_text="Select and copy the command above").wait_for(state='visible')
      assert installer_status.text_content()=="Couldn't copy. Select and copy the command above, or try Copy again."
      code=installer.locator('pre[role="region"] code')
      assert code.text_content()==installer_expected
      code.scroll_into_view_if_needed()
      endpoints=code.evaluate("""e=>{
       let n=e.firstChild,a=document.createRange(),z=document.createRange();
       a.setStart(n,0);a.setEnd(n,1);z.setStart(n,n.length-1);z.setEnd(n,n.length);
       let x=a.getBoundingClientRect(),y=z.getBoundingClientRect();
       return {from:[x.left+.25,(x.top+x.bottom)/2],to:[y.right-.25,(y.top+y.bottom)/2]};
      }""")
      page.mouse.move(*endpoints['from']);page.mouse.down()
      page.mouse.move(*endpoints['to'],steps=12);page.mouse.up()
      assert page.evaluate('getSelection().toString()')==installer_expected
      page.keyboard.press('ControlOrMeta+c')
      assert page.evaluate('navigator.clipboard.readText()')==installer_expected
     finally:
      page.evaluate('window.__slayRestoreClipboard();delete window.__slayRestoreClipboard')
     compact.click()
     assert page.evaluate('navigator.clipboard.readText()')=='slay -p'
     manual.wait_for(state='detached')
     installer_copy.click()
     assert page.evaluate('navigator.clipboard.readText()')==installer_expected
     installer_status.wait_for(state='detached')
     installer.get_by_role('button',name='Collapse command').click()
     # Let the transient sr-only success message settle before the global overflow scan.
     page.wait_for_function("!document.querySelector('button[aria-label=\"Copy slay -p\"][data-copied]')")
     print(name,'interactive keyboard and manual clipboard recovery checks passed',flush=True)
    dead=page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.getAttribute('href')).filter(h=>!document.querySelector(h))""")
    assert not dead,dead
    assert_healthy_images(page, name)
    assert not blocked, (name,'unexpected browser origins',blocked)
    assert not errors and not bad and not failed, (name,'page/network errors',errors,bad,failed)
    bad_overflow=page.evaluate("""Array.from(document.querySelectorAll('main > section')).flatMap(s=>Array.from(s.querySelectorAll('*')).filter(e=>e.clientWidth>0 && e.scrollWidth>e.clientWidth+5 && (getComputedStyle(e).overflowX==='visible') && !['svg','path','rect','g','i','span'].includes(e.tagName.toLowerCase())).slice(0,12).map(e=>[e.tagName,e.scrollWidth,e.clientWidth,e.innerText?.substring(0,50)]))""")
    assert not bad_overflow, bad_overflow
    page.evaluate('window.scrollTo(0,0)');page.screenshot(path=output/('slay-prized-'+name+'.png'),full_page=False)
    page.screenshot(path=output/('slay-prized-'+name+'-full.png'),full_page=True)
    assert not blocked, (name,'unexpected browser origins after capture',blocked)
    print(name,'PASS copy / all sections / platform / output tabs / benchmark / fonts / all local links / no page/network errors',flush=True)

  # One separate context exercises the genuine missing-local-artwork seam.
  # Healthy artwork stays covered by the normal viewport loop above.
  with browser.new_context(viewport={'width':320,'height':700},reduced_motion='reduce',service_workers='block') as ctx:
   blocked=[]
   guard_local_requests(ctx,url,blocked)
   page=ctx.new_page();page_errors=[];network_errors=[];failed=[]
   page.on('pageerror',lambda error:page_errors.append(str(error)))
   page.on('response',lambda response:network_errors.append((response.status,response.url)) if response.status>=400 else None)
   page.on('requestfailed',lambda request:failed.append(request.url))
   page.route('**/assets/wordmark.svg',lambda route:route.abort() if web_origin(route.request.url)==web_origin(url) else route.fallback())
   page.goto(url,wait_until='networkidle');page.evaluate("document.fonts.ready")
   homes=page.get_by_role('link',name='SLAY home',exact=True)
   assert homes.count()==2
   for home in homes.all():
    fallback=home.get_by_text('SLAY',exact=True)
    fallback.wait_for(state='visible',timeout=5000)
    assert home.get_attribute('href')=='/' and fallback.inner_text()=='SLAY'
   # Make the large lazy footer wordmark enter the viewport before checking it.
   page.locator('footer').scroll_into_view_if_needed()
   footer_brand=page.locator('footer').get_by_role('img',name='SLAY',exact=True)
   page.wait_for_function("""()=>[...document.querySelectorAll('footer [role=img][aria-label=SLAY]')].some(e=>e.textContent.trim()==='SLAY')""",timeout=5000)
   assert footer_brand.count()==1 and footer_brand.is_visible() and footer_brand.inner_text()=='SLAY'
   footer_brand.screenshot(path=output/'slay-prized-narrow-brand-fallback.png')
   for fallback in [*homes.get_by_text('SLAY',exact=True).all(),footer_brand]:
    assert fallback.evaluate("""e=>{const b=e.getBoundingClientRect(),r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(x=>x.width).every(x=>x.left>=b.left-1&&x.right<=b.right+1&&x.top>=b.top-1&&x.bottom<=b.bottom+1)}""")
   assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
   tab=page.get_by_role('tablist',name='Operating system')
   tab.first.get_by_role('tab',name='Windows',exact=True).click()
   assert tab.last.get_by_role('tab',name='Windows',exact=True).get_attribute('aria-selected')=='true'
   assert page.get_by_role('link',name='View full-size terminal capture').get_attribute('href')=='/assets/terminal.svg'
   native_capture=page.get_by_role('region',name='Native dry-run capture').locator('img')
   native_capture.scroll_into_view_if_needed()
   assert native_capture.evaluate('e=>e.decode().then(()=>e.naturalWidth>0)')
   assert not blocked, ('unexpected browser origins',blocked)
   assert not page_errors and not network_errors and failed and all(urlsplit(u).path=='/assets/wordmark.svg' for u in failed),(page_errors,network_errors,failed)
   print('narrow genuine wordmark failure recovery checks passed',flush=True)
