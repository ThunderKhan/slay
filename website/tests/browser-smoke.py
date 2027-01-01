"""Check the locally served static export without executing SLAY commands."""

from playwright.sync_api import expect, sync_playwright
import os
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
        copy = hero.get_by_role("button", name="Copy install command")
        commands = []
        command = hero.get_by_role("group", name="Top installer").locator('pre[role="region"] code').text_content()
        assert command == closing.get_by_role("group", name="Closing installer").locator('pre[role="region"] code').text_content()
        assert command == "npx ThunderKhan/slay install"
        assert page.get_by_role("tablist", name="Operating system").count() == 0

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

        # Two clicks on the same command: newer success wins over older rejection.
        queue(command)
        queue(command)
        settle(1, True)
        assert copy.locator("[aria-live=polite]").text_content() == "Copied"
        assert copy.get_attribute("data-copied") == "true"
        settle(0, False)
        assert copy.get_attribute("data-copy-failed") is None, "Older rejection replaced latest success"
        assert hero.get_by_role("status").text_content() == "", "Older rejection exposed a stale failure"

        # Reverse the outcomes: a stale successful write must not erase the newer failure.
        queue(command)
        queue(command)
        settle(3, False)
        failure = hero.get_by_role("status").text_content()
        assert "Couldn't copy" in failure
        assert copy.get_attribute("data-copy-failed") == "true"
        settle(2, True)
        assert hero.get_by_role("status").text_content() == failure
        assert copy.get_attribute("data-copy-failed") == "true", "Older success replaced latest failure"
        assert copy.get_attribute("data-copied") is None, "Older success announced a stale copy"
        neutral(closing)
        assert not errors and not external, ("copy ordering", errors, external)
        print("PASS async clipboard ordering: latest success, latest failure and independent installer feedback", flush=True)


def verify_section_navigation(browser, url):
    """Real pointer, keyboard and history navigation: eased motion, cancellation and accessibility."""
    def load(context):
        blocked = []
        guard_local_requests(context, url, blocked)
        page = context.new_page()
        page.goto(url, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        return page, blocked

    def at_destination(page, target):
        expect(page.locator(f"#{target}")).to_be_focused(timeout=2500)
        assert urlsplit(page.url).fragment == target
        gap = page.locator(f"#{target}").evaluate("e=>e.getBoundingClientRect().top")
        padding = page.evaluate("parseFloat(getComputedStyle(document.documentElement).scrollPaddingBlockStart)")
        assert abs(gap - padding) <= 2, (target, gap, padding)

    with browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="no-preference") as context:
        page, blocked = load(context)
        nav = page.get_by_role("navigation", name="Main", exact=True)
        benchmark = nav.get_by_role("link", name="Benchmarks", exact=True)
        # Record actual scroll positions from the input event through focus arrival.
        page.evaluate("""() => {
          window.__scrollTrace = [];
          const record = (entry) => window.__scrollTrace.push(entry);
          document.addEventListener('click', function start(e) {
            if (!e.target.closest('a[href="#benchmarks"]')) return;
            document.removeEventListener('click', start, true);
            const startAt = performance.now();
            record({time:0, y:scrollY});
            function frame(now) {
              record({time:now-startAt, y:scrollY});
              if (document.activeElement?.id !== 'benchmarks' && now-startAt<2000) requestAnimationFrame(frame)
            }
            requestAnimationFrame(frame);
          }, true)
        }""")
        benchmark.click()
        at_destination(page, "benchmarks")
        page.wait_for_function("window.__scrollTrace.at(-1)?.y===scrollY")
        trace = page.evaluate("window.__scrollTrace")
        first, last = trace[0], trace[-1]
        distance = last["y"] - first["y"]
        assert distance > 500 and 250 <= last["time"] <= 1500, (distance, last)
        assert len({point["y"] for point in trace}) >= 5, trace
        halfway = min(trace, key=lambda point: abs(point["time"] - last["time"]/2))
        fraction = (halfway["y"] - first["y"]) / distance
        assert 0.7 <= fraction < 0.99, (fraction, halfway, last)
        assert all(a["y"] <= b["y"] for a,b in zip(trace, trace[1:])), trace
        print(f"desktop eased navigation: {distance}px in {last['time']:.0f}ms, {fraction:.2%} at halfway", flush=True)

        # A keyboard activation navigates upward and gives the destination focus.
        page.get_by_role("link", name="Install SLAY", exact=True).press("Enter")
        at_destination(page, "install")
        previous = page.evaluate("scrollY")
        page.go_back()
        page.wait_for_function("location.hash === '#benchmarks'")
        page.wait_for_function("scrollY > " + str(previous+500))
        assert abs(page.evaluate("scrollY") - last["y"]) <= 2
        page.go_forward()
        page.wait_for_function("location.hash === '#install'")
        page.wait_for_function("Math.abs(scrollY - " + str(previous) + ") <= 2")

        # Verify real trusted modified clicks reach the browser's native anchor
        # handoff without being intercepted by React. A headless browser/runner
        # may not create a background page on Ctrl-click, even when the product
        # correctly leaves the default action alone. Observe the event at window
        # bubbling (after React's handler), then suppress *only* the native
        # browser UI action so the test doesn't depend on actual popup creation.
        history_length = page.evaluate("history.length")
        # Focusing a sticky header link is also allowed to reposition the
        # native browser viewport; distinguish that from our scripted scroll.
        page.evaluate("""() => {
          const original = window.scrollTo;
          window.__modifierScrollCalls = 0;
          window.scrollTo = function(...args) {
            window.__modifierScrollCalls++;
            return original.apply(this,args)
          };
          window.__restoreModifierScroll = () => { window.scrollTo = original }
        }""")
        try:
            for modifier in ("Control", "Meta", "Shift", "Alt"):
                page.evaluate("""() => {
                  window.__nativeAnchorHandoff = null;
                  window.addEventListener('click', function observe(e) {
                    const anchor = e.target.closest('a[href="#benchmarks"]');
                    if (!anchor) return;
                    window.removeEventListener('click', observe);
                    window.__nativeAnchorHandoff = {
                      trusted:e.isTrusted, button:e.button, cancelable:e.cancelable,
                      prevented:e.defaultPrevented, href:anchor.getAttribute('href'),
                      Control:e.ctrlKey, Meta:e.metaKey, Shift:e.shiftKey, Alt:e.altKey
                    };
                    e.preventDefault(); // test-only: don't ask headless Chromium to open UI
                  });
                }""")
                benchmark.click(modifiers=[modifier])
                observed = page.evaluate("window.__nativeAnchorHandoff")
                assert observed == {
                    "trusted":True, "button":0, "cancelable":True,
                    "prevented":False, "href":"#benchmarks",
                    **{key:key == modifier for key in ("Control","Meta","Shift","Alt")}
                }, (modifier, observed)
                assert urlsplit(page.url).fragment == "install"
                assert page.evaluate("history.length")==history_length
                assert page.locator("#benchmarks").evaluate("e=>document.activeElement!==e")
            # A wrongly intercepted request could start scrolling asynchronously.
            page.wait_for_timeout(150)
            assert page.evaluate("window.__modifierScrollCalls")==0
            assert page.evaluate("history.length")==history_length
            assert urlsplit(page.url).fragment=="install"
        finally:
            page.evaluate("window.__restoreModifierScroll(); delete window.__restoreModifierScroll; delete window.__modifierScrollCalls; delete window.__nativeAnchorHandoff")
        print("desktop trusted modifier clicks preserved native default action and current history", flush=True)

        # Interrupt a long animation with user input; it must not take control back.
        previous = page.evaluate("scrollY")
        benchmark.click()
        page.wait_for_function("scrollY > " + str(previous+100))
        page.mouse.wheel(0, -900)
        page.wait_for_timeout(250)
        stopped = page.evaluate("scrollY")
        page.wait_for_timeout(1100)
        assert abs(page.evaluate("scrollY")-stopped)<=2
        assert page.locator("#benchmarks").evaluate("e=>document.activeElement!==e")
        assert stopped < last["y"]-100

        # New section navigation wins over a canceled one, including footer links.
        quickstart = page.get_by_role("navigation",name="Resources").get_by_role("link",name="Quickstart",exact=True)
        quickstart.click()
        at_destination(page, "install")
        assert not blocked, ("desktop navigation", blocked)

    with browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="no-preference") as context:
        page, blocked = load(context)
        page.get_by_role("button",name="Menu",exact=True).click()
        menu = page.get_by_role("navigation",name="Mobile")
        menu.get_by_role("link",name="Preview",exact=True).click()
        at_destination(page,"preview")
        assert not menu.is_visible()
        assert page.get_by_role("button",name="Menu",exact=True).get_attribute("aria-expanded")=="false"
        assert not blocked, ("mobile navigation", blocked)

    with browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce") as context:
        page, blocked = load(context)
        page.evaluate("""() => document.addEventListener('click', e => {
          if (e.target.closest('a[href="#workflow"]')) {
            requestAnimationFrame(() => { window.__reducedArrival = document.activeElement?.id })
          }
        }, true)""")
        page.get_by_role("navigation",name="Main").get_by_role("link",name="Workflow",exact=True).click()
        at_destination(page, "workflow")
        page.wait_for_function("window.__reducedArrival === 'workflow'")
        assert not blocked, ("reduced-motion navigation", blocked)

    # Native anchor behavior stays available even with scripting disabled.
    with browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False) as context:
        page, blocked = load(context)
        page.get_by_role("navigation",name="Main").get_by_role("link",name="Preview",exact=True).click()
        page.wait_for_url("**/#preview")
        assert abs(page.locator("#preview").bounding_box()["y"]-80)<=2
        assert not blocked, ("no-JS navigation", blocked)
    print("PASS section navigation: ease-out, history, modifier, interruption, footer, mobile, reduced-motion, no-JS",flush=True)


# Keep one run's evidence separate from previous or parallel runs in this output parent.
try:
    output = Path(mkdtemp(prefix="slay-browser-smoke-", dir=output))
except OSError:
    raise SystemExit("Could not create a unique browser smoke screenshot directory.") from None
print(f"Browser smoke screenshots: {output}", flush=True)

with sync_playwright() as pw:
 with pw.chromium.launch(executable_path=chromium,args=['--no-sandbox']) as browser:
  verify_copy_ordering(browser, url)
  verify_section_navigation(browser, url)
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
    assert page.get_by_role('region',name='Announcement').count()==0
    assert page.locator('header').bounding_box()['y']==0
    assert page.locator('head meta[property="og:title"]').get_attribute('content')=="SLAY — Find what takes up space. Keep what matters."
    assert page.locator('head meta[property="og:image"]').get_attribute('content')=='https://slay-cli.vercel.app/assets/social-card.jpg'
    assert page.locator('head meta[name="twitter:card"]').get_attribute('content')=='summary_large_image'
    assert page.locator('head meta[property="og:image:width"]').get_attribute('content')=='1200'
    assert page.locator('head meta[property="og:image:height"]').get_attribute('content')=='630'
    assert page.locator('head link[rel="canonical"]').get_attribute('href').rstrip('/')=='https://slay-cli.vercel.app'
    assert page.locator('head meta[property="og:url"]').get_attribute('content').rstrip('/')=='https://slay-cli.vercel.app'
    card=page.request.get(url.rstrip('/')+'/assets/social-card.jpg')
    assert card.ok and card.headers['content-type']=='image/jpeg'
    assert card.body().startswith(b'\xff\xd8\xff')
    assert page.evaluate("""async () => { const i=new Image(); i.src='/assets/social-card.jpg'; await i.decode(); return i.naturalWidth===1200 && i.naturalHeight===630 }""")


    sections=page.locator('main > section')
    fonts=page.evaluate("Object.fromEntries(Array.from(document.fonts, f => [f.family, f.status]))")
    print(name,'sections',sections.count(),'layout',page.evaluate("({scroll:document.documentElement.scrollWidth,view:innerWidth})"),'fonts',fonts,flush=True)
    assert all(fonts.get(family)=='loaded' for family in ('zalando','ubuntuMono','appFace')), (name,'required local fonts not loaded',fonts)
    assert sections.count()==8
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    preview_guide='https://github.com/ThunderKhan/slay/blob/main/npm-slay/README.md'
    footer_guide=page.locator('footer').get_by_role('link',name='Install guide',exact=True)
    assert footer_guide.get_attribute('href')==preview_guide, (name,'footer installer guide',footer_guide.get_attribute('href'))
    preview_core='https://github.com/ThunderKhan/slay/blob/57a1b92db217defad6b85bb2efaf85bf829ea79a/'
    cli_guide=page.locator('footer').get_by_role('link',name='CLI guide',exact=True)
    assert cli_guide.get_attribute('href')==preview_core+'docs/CLI_QUICK_REFERENCE.md', (name,'CLI guide must match installed preview')
    platforms=page.get_by_role('list',name='Source preview platform support')
    for system,mode in [('Linux','Guarded cleanup'),('macOS','Local cleanup'),('Windows','Local NTFS cleanup')]:
     assert mode in platforms.get_by_role('listitem').filter(has_text=system).inner_text(), (name,system,'pinned preview capability')
    assert page.get_by_role('tablist',name='Operating system').count()==0
    assert page.get_by_role('button',name='View full command').count()==0
    expected="npx ThunderKhan/slay install"
    for label in ('Top','Closing'):
     panel=page.get_by_role('group',name=label+' installer',exact=True)
     assert panel.count()==1
     region=panel.get_by_role('region',name=label+' install command',exact=True)
     assert region.locator('code').text_content()==expected
     assert region.get_attribute('translate')=='no'
     assert region.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
     assert panel.get_by_role('button',name='Copy install command').count()==1
     assert panel.get_by_role('status').count()==1
     assert panel.get_by_role('link').count()==0
     details=panel.inner_text()
     assert 'Node 22.15+' not in details and 'Older pinned preview' not in details and 'Builds locally.' not in details
     assert_install_copy(page,panel,expected)
     expect(panel.get_by_role('button',name='Copy install command').locator('[aria-live="polite"]')).to_have_text("",timeout=4000)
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
     installer=page.get_by_role('group',name='Top installer',exact=True)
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
      assert installer_status.text_content()=="Couldn't copy. Select and copy the command above, or try Copy again."
      copy_after=installer_copy.bounding_box()
      assert copy_after is not None and max(abs(copy_after[k]-copy_before[k]) for k in copy_before)<=1, ('delayed denial moved retry target',copy_before,copy_after)
      command_rect=installer_copy.locator('xpath=..').bounding_box()
      status_rect=installer_status.bounding_box()
      assert command_rect is not None and status_rect is not None and status_rect['y']>=command_rect['y']+command_rect['height']-1, 'delayed denial guidance must remain below the command'
      page.screenshot(path=output/'slay-prized-narrow-copy-denied.png')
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
     # Let the transient sr-only success message settle before the global overflow scan.
     page.wait_for_function("!document.querySelector('button[aria-label=\"Copy slay -p\"][data-copied]')")
     print(name,'interactive keyboard and manual clipboard recovery checks passed',flush=True)
    dead=page.evaluate("""Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.getAttribute('href')).filter(h=>!document.querySelector(h))""")
    assert not dead,dead
    logos=page.locator('img[src^="/assets/tech/"]')
    assert logos.count()==24, (name,'expected brand logo placements',logos.count())
    for logo in logos.all():
     assert logo.get_attribute('alt')==''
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
   assert page.get_by_role('group',name='Top installer').get_by_role('button',name='Copy install command').is_visible()
   assert page.get_by_role('link',name='View full-size terminal capture').get_attribute('href')=='/assets/terminal.svg'
   native_capture=page.get_by_role('region',name='Native dry-run capture').locator('img')
   native_capture.scroll_into_view_if_needed()
   assert native_capture.evaluate('e=>e.decode().then(()=>e.naturalWidth>0)')
   assert not blocked, ('unexpected browser origins',blocked)
   assert not page_errors and not network_errors and failed and all(urlsplit(u).path=='/assets/wordmark.svg' for u in failed),(page_errors,network_errors,failed)
   print('narrow genuine wordmark failure recovery checks passed',flush=True)
