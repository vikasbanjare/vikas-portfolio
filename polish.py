"""Portfolio pass: light by default, a shorter page in a clearer order, and the small fixes.
Runs at the end of rebuild.py. Every anchor is asserted, like R in rebuild.py."""
import base64, re
from pathlib import Path

POLISH_UUID = "7e3b91a4-6c2f-4d18-b5e0-93a1f4c7d260"
ROOT = Path(__file__).parent

# dark value -> light value, used for the injected components' own CSS
COLOURS = [("#04060d", "#f4f6fb"), ("#060a14", "#eef1f8"), ("#03050b", "#f4f6fb"), ("#f6f9ff", "#0a0f1e"), ("#f3f7ff", "#0c1222"),
           ("#eaf0ff", "#1c2740"), ("#cfe0ff", "#27365a"), ("#a9bcdd", "#42506c"), ("#8da0c4", "#4c5a75"), ("#5d6e8e", "#5b6980")]
HAS_COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\(")
COLOUR_PROPS = ("color", "background", "background-color", "border", "border-color", "border-top", "border-bottom", "border-left", "border-right", "outline-color", "box-shadow")


def _map_value(prop, v):
    for a, b in COLOURS:
        v = re.sub(re.escape(a), b, v, flags=re.I)
    v = re.sub(r"rgba\(\s*255\s*,\s*255\s*,\s*255\s*,", "rgba(16,24,48,", v)
    v = re.sub(r"rgba\(\s*4\s*,\s*6\s*,\s*13\s*,", "rgba(244,246,251,", v)
    if prop == "color":   # lime text is unreadable on a light page; lime fills keep their dark text
        v = re.sub(r"#b6f500", "#4f7a00", v, flags=re.I)
    return v


def light_css(css):
    """Copy only the colour declarations of a dark stylesheet, mapped, under html.vb-light."""
    css = re.sub(r"</?style>", "", re.sub(r"</style>.*?<style>", "", css, flags=re.S))   # the work component's capture spans a preview-only block
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, at = [], 0, re.compile(r"@[^{;]+\{")
    while True:   # @media rules keep their wrapper, or a desktop-only rule leaks onto phones; keyframes are dropped
        m = at.search(css, i)
        if not m:
            return "".join(out + _light_rules(css[i:]))
        out += _light_rules(css[i:m.start()])
        depth, j = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        inner = _light_rules(css[m.end():j - 1])
        if inner and m.group(0).startswith(("@media", "@supports")):
            out.append(m.group(0) + "".join(inner) + "}")
        i = j


def _light_rules(css):
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip()
        if not sel or sel.startswith("@") or re.match(r"^(from|to|\d+%)", sel):
            continue
        decls = []
        for d in body.split(";"):
            if ":" not in d:
                continue
            p, v = d.split(":", 1)
            p = p.strip().lower()
            if p in COLOUR_PROPS and HAS_COLOUR.search(v):
                nv = _map_value(p, v.strip())
                if nv != v.strip():
                    decls.append(f"{p}:{nv}")
        if decls:
            pre = ",".join("html.vb-light " + s.strip() for s in sel.split(","))
            out.append(pre + "{" + ";".join(decls) + "}")
    return out


def _section(tpl, sid):
    i = tpl.index(f'id="{sid}"')
    a = tpl.rfind("<section", 0, i)
    return a, tpl.index("</section>", i) + len("</section>")


HERO_REEL = """<div class="vbr" data-vbr><video class="vbr-v" data-vbr-v data-src="assets/reel/reel-1280.mp4" data-src-small="assets/reel/reel-854.mp4" data-seg="2.8" muted playsinline loop preload="none" aria-hidden="true" tabindex="-1"></video><img class="vbr-f" src="assets/reel/shot-01.jpg" alt="" data-label="m.Stock ads"><img class="vbr-f" data-src="assets/reel/shot-02.jpg" alt="" data-label="Sarvam Vision 2.1"><img class="vbr-f" data-src="assets/reel/shot-03.jpg" alt="" data-label="Podcast Videos"><img class="vbr-f" data-src="assets/reel/shot-04.jpg" alt="" data-label="CRED card film"><img class="vbr-f" data-src="assets/reel/shot-05.jpg" alt="" data-label="m.Stock ads"><img class="vbr-f" data-src="assets/reel/shot-06.jpg" alt="" data-label="Wealthy YT Ads"><img class="vbr-f" data-src="assets/reel/shot-07.jpg" alt="" data-label="CRED card film"><img class="vbr-f" data-src="assets/reel/shot-08.jpg" alt="" data-label="Trailer Video"><img class="vbr-f" data-src="assets/reel/shot-09.jpg" alt="" data-label="m.Stock ads"><img class="vbr-f" data-src="assets/reel/shot-10.jpg" alt="" data-label="Sarvam Vision 2.1"><img class="vbr-f" data-src="assets/reel/shot-11.jpg" alt="" data-label="Podcast Videos"><img class="vbr-f" data-src="assets/reel/shot-12.jpg" alt="" data-label="CRED card film"><div class="vbr-flash"></div><div class="vbr-shade"></div>
<div class="vbr-in"><div class="vbr-main"><p class="vbr-kick"><i></i>AI-powered creative &middot; Video &middot; Edit &middot; Design</p>
<h2 class="vbr-h">Vikas Banjare</h2>
<p class="vbr-p">Ads that earn their spend.</p>
<p class="vbr-s">I make fintech app ads with AI, learn what people respond to, and make the next round better.</p>
<div class="vbr-btns"><a href="#work">See the work &rarr;</a><a href="performance/">See what worked &rarr;</a></div></div>
<div class="vbr-side"><span class="vbr-now" data-vbr-now><b>01</b> / 12 &middot; m.Stock ads</span><div class="vbr-bars"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div></div></div>
</div>"""

CSS = """
body{font-family:'Onest',system-ui,sans-serif}
[data-hero] a{white-space:nowrap}
[data-hero] a[href="#work"],[data-hero] a[href="#contact"]{flex:none}
[data-chrome="header"] a[href="#contact"]{display:inline-flex!important;white-space:nowrap}
#experience [data-vbexp]{margin-top:0}
.vw2-more{display:none}
[data-vbwork2] .vw2-more.on{display:inline-flex;align-items:center;gap:8px;min-height:46px;margin-top:22px;padding:0 22px!important;border-radius:100px;background:#b6f500!important;color:#06140a!important;font-size:15px;font-weight:600}
@media (max-width:1040px){[data-vbrail]{display:none!important}}
@media (max-width:760px){
  [data-hero] p{max-width:none!important}
  [data-hero-fg]>div{right:20px!important;width:auto!important;max-width:none!important}
  [data-hero]>div:nth-child(3){display:none}
  [data-hero]>div:nth-child(2){opacity:.28}
  [data-hero] a[href="#work"],[data-hero] a[href="#contact"]{padding:13px 20px!important;font-size:14.5px!important}
  [data-chrome="header"] a[href="#contact"]{padding:9px 13px!important;font-size:13px!important}
  [data-chrome="theme-btn"]{display:none!important}
  #results>div:first-of-type,#results [style*="repeat(auto-fit"]{gap:10px}
}
/* ---- one grid for every section: 72px edges, even rhythm, cards that line up ---- */
#results,#work,#tools,#clients,#experience,#studio{padding-top:clamp(56px,9vh,104px)!important;padding-bottom:clamp(56px,9vh,104px)!important}
[data-vbux] .vux-card{display:flex;flex-direction:column}
[data-vbux] .vux-body{display:flex;flex-direction:column;flex:1;padding:18px 0 0}
[data-vbux] .vux-foot{margin-top:auto}
@media (max-width:700px){#tools div:has(>[data-vbpipe]){display:none}}   /* at phone width the pipeline was a sideways strip of 8px labels; the cards below say the same */
/* these brand files carry wide empty margins, so their marks read tiny next to the rest */
#clients img[alt="DataFlow Group"]{transform:scale(2.3)}#clients img[alt="Purple Finance"]{transform:scale(1.9)}
#clients img[alt="i30 Learning Centre"]{transform:scale(2)}#clients img[alt="The Hub Bengaluru"]{transform:scale(1.5)}
html.vb-light [data-vbgal] h3{color:#f6f9ff!important}
html.vb-light [data-vbgal] h3~*,html.vb-light [data-vbgal] div>span{color:#a9bcdd}
html.vb-light #experience{background:#f4f6fb!important}
html.vb-light #experience h2{color:#0a0f1e!important}
html.vb-light #experience p{color:#4c5a75}
html.vb-light #tools [style*="rgba(12, 23, 54"]{background:#fff!important}
html.vb-light [data-hero] [data-hero-fg]>div>div:first-child,html.vb-light [data-hero] [data-hero-fg]>div>span:first-child{color:#34415c!important}
html.vb-light,html.vb-light body{background:#f4f6fb}
html.vb-light [data-chrome="loader"]{background:#f4f6fb!important}
html.vb-light [data-chrome="loader"] *{color:#1c2740!important}
html.vb-light [data-hero]{background:radial-gradient(55% 65% at 72% 48%,#E2EAFF 0%,rgba(226,234,255,0) 70%),radial-gradient(30% 35% at 88% 80%,rgba(182,245,0,.10) 0%,rgba(182,245,0,0) 70%),#F4F6FB!important;color:#1c2740!important}
html.vb-light [data-hero]>div:nth-child(1),html.vb-light [data-hero]>div:nth-child(2),html.vb-light [data-hero]>div:nth-child(3){display:none!important}
html.vb-light [data-hero] h1,html.vb-light [data-hero] h1 span{color:#0a0f1e!important}
html.vb-light [data-hero] p{color:#34415c!important}
html.vb-light [data-hero] p:first-of-type{color:#4f7a00!important}
html.vb-light [data-hero] a[href="#contact"]{color:#0a0f1e!important;background:#fff!important;border-color:rgba(16,24,48,.16)!important}
html.vb-light [data-hero] a[href="#work"]{box-shadow:none!important}
html.vb-light [data-hero] span{color:#34415c!important;background-color:transparent}
html.vb-light [data-hero] [data-vbhint]{display:none!important}
html.vb-light [data-vbwork2] .vw2-viewer{background:#e6ebf4;box-shadow:0 40px 60px -44px rgba(20,35,80,.45)}
html.vb-light [data-vbwork2] .vw2-viewer::after{box-shadow:inset 0 0 0 1px rgba(16,24,48,.08)}
html.vb-light [data-vbwork2] .vw2-item:not(.vw2-on) .vw2-meta,html.vb-light [data-vbwork2] .vw2-item:not(.vw2-on) .vw2-num{color:#5b6980}
html.vb-light [data-vbux] .vux-img{background:#e6ebf4;border-color:rgba(16,24,48,.08)}
html.vb-light [data-chrome="menu"]{color:#1c2740}
html.vb-motion.vb-light [data-hero-fg]>div>*{opacity:0}
html.vb-ready.vb-light [data-hero-fg]>div>*{animation:vbUp .9s cubic-bezier(.16,1,.3,1) both}
html.vb-ready.vb-light [data-hero-fg]>div>:nth-child(2){animation-delay:.08s}html.vb-ready.vb-light [data-hero-fg]>div>:nth-child(3){animation-delay:.16s}
html.vb-ready.vb-light [data-hero-fg]>div>:nth-child(4){animation-delay:.24s}html.vb-ready.vb-light [data-hero-fg]>div>:nth-child(n+5){animation-delay:.32s}
/* ---- hero: a showreel. Real stills from the films cut together with slow camera moves; name and buttons over a dark shade ---- */
.vbr{display:none}
html.vb-light [data-hero-fg]{display:none!important}
html.vb-light [data-hero]{background:#05070d!important}
html.vb-light .vbr{position:absolute;inset:0;z-index:4;display:block;overflow:hidden;font-family:'Onest',system-ui,sans-serif}
.vbr-f{position:absolute;inset:0;width:100%;height:100%;max-width:none;object-fit:cover;opacity:0;transform:scale(1.08)}
.vbr-f.on{opacity:1;animation:vbKenA 2.8s linear both}.vbr-f.on.alt{animation-name:vbKenB}
@keyframes vbKenA{from{transform:scale(1.08) translate(-1.2%,.6%)}to{transform:scale(1.2) translate(1.2%,-.8%)}}
@keyframes vbKenB{from{transform:scale(1.2) translate(1%,-.6%)}to{transform:scale(1.08) translate(-1%,.8%)}}
.vbr-v{position:absolute;inset:0;width:100%;height:100%;max-width:none;object-fit:cover;opacity:0;transition:opacity .45s ease;pointer-events:none}
.vbr.live .vbr-v{opacity:1}.vbr.live .vbr-f{visibility:hidden}
.vbr-flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}.vbr-flash.go{animation:vbFlash .28s ease-out}
@keyframes vbFlash{0%{opacity:.18}100%{opacity:0}}
.vbr-shade{position:absolute;inset:0;background:linear-gradient(0deg,rgba(5,7,13,.94) 0%,rgba(5,7,13,.55) 42%,rgba(5,7,13,.25) 70%,rgba(5,7,13,.6) 100%),radial-gradient(120% 90% at 50% 45%,rgba(5,7,13,0) 55%,rgba(5,7,13,.55) 100%)}
.vbr-in{position:absolute;left:clamp(20px,5vw,72px);right:clamp(20px,5vw,72px);bottom:clamp(28px,7vh,72px);display:flex;align-items:flex-end;justify-content:space-between;gap:40px}
html.vb-light [data-hero] .vbr .vbr-kick{display:flex;align-items:center;gap:10px;margin:0 0 18px;font:600 13px/1 'Space Grotesk',sans-serif;letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.78)!important}
html.vb-light [data-hero] .vbr .vbr-kick i{width:8px;height:8px;border-radius:50%;background:#ff3b30!important;animation:vbBlink 1.6s ease-in-out infinite}
@keyframes vbBlink{50%{opacity:.25}}
html.vb-light [data-hero] .vbr .vbr-h{margin:0;font-family:'Space Grotesk',sans-serif;font-weight:600;font-size:clamp(52px,9vw,148px);line-height:.92;letter-spacing:-.05em;color:#fff!important}
html.vb-light [data-hero] .vbr .vbr-p{margin:18px 0 0;max-width:30ch;font-family:'Instrument Serif',serif;font-style:italic;font-size:clamp(22px,2.3vw,34px);line-height:1.15;color:#d9f99d!important}
html.vb-light [data-hero] .vbr .vbr-s{margin:12px 0 0;max-width:52ch;font-size:clamp(15px,1.2vw,18px);line-height:1.45;color:rgba(255,255,255,.86)!important}
.vbr-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}
.vbr-btns a{display:inline-flex;align-items:center;min-height:50px;padding:0 26px;border-radius:100px;font:600 15px/1 'Space Grotesk',sans-serif;text-decoration:none;white-space:nowrap}
html.vb-light [data-hero] .vbr .vbr-btns a:first-child{background:#b6f500!important;color:#06140a!important}
html.vb-light [data-hero] .vbr .vbr-btns a+a{background:rgba(255,255,255,.14)!important;color:#fff!important;backdrop-filter:blur(10px)}
.vbr-side{flex:0 0 260px;text-align:right}
html.vb-light [data-hero] .vbr .vbr-now{display:block;font:600 12px/1.4 'Space Grotesk',sans-serif;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.7)!important}
html.vb-light [data-hero] .vbr .vbr-now b{color:#fff!important;font-weight:600}
.vbr-bars{display:flex;gap:4px;margin-top:12px}
html.vb-light [data-hero] .vbr .vbr-bars span{position:relative;flex:1;height:3px;border-radius:2px;background:rgba(255,255,255,.22)!important;overflow:hidden}
.vbr-bars span:after{content:"";position:absolute;inset:0;background:#fff;transform:scaleX(0);transform-origin:left}
.vbr-bars span.done:after{transform:scaleX(1)}.vbr-bars span.on:after{animation:vbBar 2.8s linear both;animation-delay:var(--vbr-at,0s)}.vbr.wait .vbr-bars span.on:after{animation-play-state:paused}
@keyframes vbBar{to{transform:scaleX(1)}}
html.vb-motion.vb-light .vbr-in>*{opacity:0}
html.vb-ready.vb-light .vbr-in>*{animation:vbUp 1s cubic-bezier(.16,1,.3,1) both}
html.vb-ready.vb-light .vbr-in>.vbr-side{animation-delay:.25s}
/* over the reel the header goes clear with white type; it returns to the frosted bar once the hero is scrolled past */
html.vb-light.vb-ontop [data-chrome="header"]{background:transparent!important;border-bottom-color:transparent!important;backdrop-filter:none!important}
html.vb-light.vb-ontop [data-chrome="header"] a:not([href="#contact"]),html.vb-light.vb-ontop [data-chrome="header"] a:not([href="#contact"]) *,html.vb-light.vb-ontop [data-chrome="header"] button,html.vb-light.vb-ontop [data-chrome="header"] button *{color:#fff!important}
html.vb-light.vb-ontop [data-chrome="header"] button{background:rgba(255,255,255,.14)!important;border-color:rgba(255,255,255,.2)!important}
html.vb-light.vb-ontop [data-chrome="header"] svg [stroke]{stroke:#fff}
html.vb-light.vb-ontop [data-chrome="bar1"],html.vb-light.vb-ontop [data-chrome="bar2"]{background:#fff!important}
@media (max-width:760px){html.vb-light [data-hero] .vbr .vbr-kick{font-size:11px;letter-spacing:.06em;white-space:nowrap}}
@media (max-width:760px){.vbr-in{flex-direction:column;align-items:stretch;gap:26px}.vbr-side{flex:none;text-align:left}.vbr-btns a{padding:0 20px;font-size:14.5px;min-height:48px}}
@media (prefers-reduced-motion:reduce){.vbr-f.on,.vbr-bars span.on:after,.vbr-kick i{animation:none}.vbr-flash{display:none}}
@keyframes vbUp{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){html.vb-light [data-hero]{animation:none!important}html.vb-light [data-hero-fg]>div>*{animation:none!important;opacity:1!important}}
"""

# ---- results: the app-ad numbers lead (all from performance/), then before/after, then the totals ----
RESULTS_BODY = """
  <div class="vbr2">
    <a class="vbr2-lead" data-reveal="fig" href="performance/" data-cursor="Open">
      <span class="vbr2-txt"><span class="vbr2-tag">m.Stock app ads</span>
        <span class="vbr2-huge">28,500+</span>
        <span class="vbr2-cap">people installed the app from ads I made and studied.</span>
        <span class="vbr2-pair"><span><b>4.5&times;</b>bigger monthly budget by July</span><span><b>24%</b>cheaper to win each new user</span></span>
        <span class="vbr2-go">See what made them work &rarr;</span></span>
      <span class="vbr2-ads" aria-hidden="true">
        <span><img src="assets/perf/gold-etf.jpg" alt="" loading="lazy" width="268" height="268"><i>71% cheaper</i></span>
        <span><img src="assets/perf/scalper-mode.jpg" alt="" loading="lazy" width="268" height="268"><i>66% cheaper</i></span>
        <span><img src="assets/perf/ten-orders.jpg" alt="" loading="lazy" width="268" height="268"><i>48% cheaper</i></span>
      </span>
    </a>
    <div class="vbr2-side">
      <div class="vbr2-card" data-reveal="q1"><span class="vbr2-turn"><s>1 day</s><em>&rarr;</em><b>30 min</b></span><p>Custom AI editing cut a full day of podcast work to half an hour.</p><small>Mirae Asset Capital Markets</small></div>
      <div class="vbr2-card" data-reveal="q2"><span class="vbr2-turn"><b>+35%</b><em>output</em></span><p>Studio setups for 150+ channels. Productivity went up 25% too.</p><small>Unacademy</small></div>
    </div>
    <div class="vbr2-row">
      <div class="vbr2-card" data-reveal="f1"><b class="vbr2-num">2,000+</b><h3>Videos produced</h3><p>Educational videos, with my editing team at Unacademy.</p></div>
      <div class="vbr2-card" data-reveal="f2"><b class="vbr2-num">70%</b><h3>Design work automated</h3><p>Of daily design work, run by AI and templates.</p></div>
      <div class="vbr2-card" data-reveal="f3"><b class="vbr2-num">1M+</b><h3>Subs in one month</h3><p>New YouTube subscribers in a single month.</p></div>
    </div>
  </div>
</section>"""

CONTACT = """<section id="contact" class="vbk" data-sec="contact" data-screen-label="Contact">
  <div class="vbk-in">
    <div class="vbk-top">
      <div><span class="vbk-eye">Contact</span>
        <h2><span data-lines="1">Tell me what<br>you're building.</span></h2>
        <p>Ads, films, design or an AI workflow. Send a line about it and I'll reply.</p>
        <div class="vbk-btns"><a class="vbk-main" href="mailto:__EMAIL__">Email me &rarr;</a><a href="tel:__TEL__">Call __PHONE__</a></div></div>
      <ul>
        <li><a href="mailto:__EMAIL__" data-cursor="Copy" data-copy="__EMAIL__"><small>Email</small><b>__EMAIL__</b><i aria-hidden="true">&rarr;</i></a></li>
        <li><a href="__LINKEDIN__" target="_blank" rel="noopener"><small>LinkedIn</small><b>/in/vikasbanjare</b><i aria-hidden="true">&nearr;</i></a></li>
        <li><a href="__BEHANCE__" target="_blank" rel="noopener"><small>Behance</small><b>/vikas-banjare</b><i aria-hidden="true">&nearr;</i></a></li>
        <li><span class="vbk-row"><small>Mumbai</small><b data-clock="1">IST</b></span></li>
      </ul>
    </div>
    <footer><span>&copy; 2026 Vikas Chandra Banjare. Directed, designed, edited and automated in-house.</span><a href="#top" data-cursor="Top">Back to top &uarr;</a></footer>
  </div>
</section>"""

# the dot rail, in page order, as real links with a label on hover and keyboard focus
RAIL = [("hero", "top", "Top"), ("results", "results", "Results"), ("work", "work", "Work"), ("tools", "tools", "Tools"),
        ("clients", "clients", "Brands"), ("starchart", "experience", "Experience"), ("studio", "studio", "Studio"), ("contact", "contact", "Contact")]

NEW_CSS = """
/* ================= site-wide design pass ================= */
:root{--vb-card:rgba(255,255,255,.035);--vb-line:rgba(255,255,255,.10);--vb-ink:#f6f9ff;--vb-body:#a3b3d2;--vb-lime:#b6f500;--vb-shadow:none}
html.vb-light{--vb-card:#fff;--vb-line:rgba(16,24,48,.10);--vb-ink:#0a0f1e;--vb-body:#4c5a75;--vb-lime:#456b00;--vb-shadow:0 1px 2px rgba(16,24,48,.04),0 18px 40px -28px rgba(16,24,48,.28)}
/* one column on every screen width: 1296px, centred */
#results>header,#results>.vbr2,#experience>*:not([style*="position:absolute"]):not([style*="position: absolute"]),#studio>div:last-child,[data-vbwork2] .vw2-wrap{max-width:1296px!important;margin-left:auto!important;margin-right:auto!important}
#clients>header,#clients>[data-client-readout]{max-width:calc(1296px + 2*clamp(20px,5vw,72px))!important}
#clients>header{margin-bottom:26px!important}
/* section labels and secondary text: readable greens and greys */
html.vb-light #results>header span[style*="uppercase"],html.vb-light #clients header>div>span[style*="uppercase"],html.vb-light #studio span[style*="uppercase"],html.vb-light #tools span[style*="uppercase"],html.vb-light #experience span[style*="uppercase"]{color:#456b00!important}
#tools [data-vbstack] span[style*="12.5px"]{font-size:14px!important}
#tools>div>div:last-child>span{color:var(--vb-body)!important;font-size:12.5px!important}

/* results */
.vbr2{position:relative;display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:18px}
.vbr2-side .vbr2-turn{font-size:clamp(46px,4.6vw,68px)}.vbr2-side .vbr2-card p{margin-top:auto;padding-top:20px;font-size:16.5px;color:var(--vb-ink)}.vbr2-side .vbr2-card small{margin-top:0;padding-top:12px;color:var(--vb-body)}
.vbr2-row{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.vbr2-side{display:grid;gap:18px}
.vbr2-card{display:flex;flex-direction:column;padding:28px;border-radius:20px;background:var(--vb-card);border:1px solid var(--vb-line);box-shadow:var(--vb-shadow)}
.vbr2-card h3{margin:14px 0 0;font:600 18px/1.25 'Space Grotesk',sans-serif;letter-spacing:-.02em;color:var(--vb-ink)}
.vbr2-card p{margin:6px 0 0;font-size:15.5px;line-height:1.5;color:var(--vb-body);max-width:36ch}
.vbr2-card small{margin-top:auto;padding-top:18px;font-size:13.5px;font-weight:600;color:var(--vb-ink)}
.vbr2-num{font:400 clamp(56px,5.6vw,84px)/.9 'Instrument Serif',serif;letter-spacing:-.02em;color:var(--vb-lime)}
.vbr2-turn{display:flex;align-items:baseline;flex-wrap:wrap;gap:0 12px;font:400 clamp(40px,3.7vw,56px)/1 'Instrument Serif',serif;letter-spacing:-.02em;color:var(--vb-lime);margin-bottom:8px}
.vbr2-turn b{font-weight:400}.vbr2-turn s{color:var(--vb-body);text-decoration-thickness:1.5px;opacity:.8}.vbr2-turn em{font:500 20px/1 'Space Grotesk',sans-serif;letter-spacing:-.01em;color:var(--vb-body)}
.vbr2-lead{position:relative;display:grid;grid-template-columns:minmax(0,1fr) clamp(170px,17vw,232px);gap:28px;padding:clamp(24px,2.8vw,40px);border-radius:20px;overflow:hidden;text-decoration:none;color:#eaf0ff;background:radial-gradient(90% 120% at 100% 0%,#1d3a1a 0%,rgba(29,58,26,0) 60%),#0a0f1e;border:1px solid rgba(255,255,255,.08)}
.vbr2-txt{display:flex;flex-direction:column;align-items:flex-start}
.vbr2-tag{font:600 13px/1 'Space Grotesk',sans-serif;color:#cfe0ff}
.vbr2-huge{margin-top:auto;padding-top:34px;font:400 clamp(76px,9.4vw,138px)/.86 'Instrument Serif',serif;letter-spacing:-.035em;color:#b6f500}
.vbr2-cap{margin-top:14px;font:500 clamp(18px,1.6vw,22px)/1.35 'Space Grotesk',sans-serif;letter-spacing:-.015em;color:#f6f9ff;max-width:24ch}
.vbr2-pair{display:grid;grid-template-columns:repeat(2,auto);gap:28px;margin-top:26px;padding-top:20px;border-top:1px solid rgba(255,255,255,.16)}
.vbr2-pair span{font-size:14.5px;line-height:1.4;color:#b9c6e0;max-width:18ch}.vbr2-pair b{display:block;font:400 38px/1 'Instrument Serif',serif;color:#f6f9ff;margin-bottom:6px}
.vbr2-go{display:inline-flex;align-items:center;min-height:48px;margin-top:28px;padding:0 22px;border-radius:100px;background:#b6f500;color:#06140a;font:600 15px/1 'Space Grotesk',sans-serif;transition:background .3s ease}
.vbr2-lead:hover .vbr2-go{background:#cbff3d}
.vbr2-ads{display:flex;flex-direction:column;gap:14px;margin:calc(-1*clamp(24px,2.8vw,40px)) 0;justify-content:center;transform:rotate(4deg) scale(1.04)}
.vbr2-ads span{position:relative;display:block}.vbr2-ads img{display:block;width:100%;height:auto;border-radius:14px}
.vbr2-ads i{position:absolute;left:10px;bottom:10px;padding:7px 11px;border-radius:100px;background:#0a0f1e;color:#b6f500;font:600 13px/1 'Space Grotesk',sans-serif}
.vbr2 a:focus-visible,.vbk a:focus-visible,.vbn:focus-visible{outline:3px solid #7fb800;outline-offset:3px}
@media (max-width:980px){.vbr2{grid-template-columns:minmax(0,1fr)}.vbr2-side{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:700px){.vbr2,.vbr2-side,.vbr2-row{gap:12px}.vbr2-side,.vbr2-row{grid-template-columns:minmax(0,1fr)}
  .vbr2-lead{grid-template-columns:minmax(0,1fr);gap:26px}.vbr2-ads{order:-1;flex-direction:row;gap:8px;margin:0;transform:none}.vbr2-ads span{flex:1 1 0;min-width:0}.vbr2-ads img{border-radius:10px}.vbr2-ads i{position:static;display:block;margin-top:8px;padding:0;background:none;font-size:13px}#results>header{gap:14px!important;margin-bottom:28px!important}
  .vbr2-huge{padding-top:20px;font-size:clamp(76px,24vw,104px)}.vbr2-pair{gap:18px}.vbr2-card{padding:22px}
  .vbr2-row .vbr2-card{display:grid;grid-template-columns:118px minmax(0,1fr);column-gap:16px}.vbr2-row .vbr2-num{grid-row:1/3;font-size:46px;line-height:1}.vbr2-row h3{margin:0}.vbr2-row p{margin-top:4px}}

/* tools: same heading as every other section; white cards on the light page */
#tools h2{font-size:clamp(30px,3.7vw,54px)!important;font-weight:600!important;line-height:1.05!important;max-width:none!important;margin:0}
html.vb-light #tools [data-vbtools]>*,html.vb-light #experience [data-exp]{background:#fff!important;border-color:rgba(16,24,48,.10)!important;box-shadow:var(--vb-shadow)}
#tools [data-vbtools] [style*="font-size:13"],#experience [data-exp] [style*="font-size:13"],#tools [data-vbtools] [style*="font-size: 13"],#experience [data-exp] [style*="font-size: 13"],#experience [data-exp] li{font-size:15px!important;line-height:1.55!important}
#tools [data-vbtools] [style*="uppercase"]{letter-spacing:.08em!important}

#tools h2 span{white-space:nowrap}
html:not(.vb-light) #experience [data-exp] [style*="letter-spacing"]:not([style*="Grotesk"]):not([style*="182"]):not([style*="b6f500"]),html:not(.vb-light) #tools [data-vbtools] [style*="uppercase"]:not([style*="b6f500"]):not([style*="182"]){color:#9fb0d0!important}
/* brands: full-strength logos */
#clients [data-reveal="clients-wall"] [style*="opacity"]{opacity:1!important;filter:none!important}
html.vb-light #clients [data-reveal="clients-wall"] [style*="border-radius"]{box-shadow:inset 0 0 0 1px rgba(16,24,48,.08)!important}
#clients [data-client-readout]{margin-bottom:12px!important}

#clients [data-reveal="clients-wall"] [style*="border-radius"]{overflow:hidden}
/* experience: a timeline, newest first */
#experience [data-exp-toggle]{align-self:flex-start;min-height:44px;padding:0;border:0;background:none;cursor:pointer;font-family:inherit;text-align:left}
html.vb-light #experience [data-exp-toggle]{color:#456b00!important}
#experience [data-exp-toggle]:focus-visible{outline:3px solid #7fb800;outline-offset:3px;border-radius:4px}
@media (min-width:1000px){#experience [data-vbexp]{position:relative;padding-top:38px;margin-top:0;align-items:start}
  #experience [data-vbexp]:before{content:"";position:absolute;left:6px;right:0;top:6px;height:2px;background:linear-gradient(90deg,#8fc400,var(--vb-line) 38%,var(--vb-line))}
  #experience [data-exp]{position:relative}
  #experience [data-exp]:before{content:"";position:absolute;left:0;top:-39px;width:12px;height:12px;border-radius:50%;background:#04060d;box-shadow:inset 0 0 0 2px #5d6e8e}
  html.vb-light #experience [data-exp]:before{background:#f4f6fb;box-shadow:inset 0 0 0 2px #7b88a0}
  html #experience [data-exp]:first-child:before,html.vb-light #experience [data-exp]:first-child:before{background:#8fc400;box-shadow:0 0 0 5px rgba(143,196,0,.2)}}

/* studio: numbers and copy share one left edge */
#studio [data-reveal]>div{display:grid!important;grid-template-columns:44px minmax(0,1fr);gap:0!important}
#studio [data-reveal]>div>span{font:400 22px/1 'Instrument Serif',serif!important;letter-spacing:0!important;color:var(--vb-lime)!important}
#studio [data-reveal]>p{margin-left:44px!important;font-size:16.5px!important}

/* contact: the page closes on ink in both themes */
.vbk{position:relative;z-index:2;overflow:hidden;padding:clamp(72px,11vh,128px) clamp(20px,5vw,72px) 28px;background:radial-gradient(70% 90% at 85% 0%,#1d3a1a 0%,rgba(29,58,26,0) 65%),#0a0f1e;font-family:'Onest',system-ui,sans-serif;color:#eaf0ff}
.vbk-in{max-width:1296px;margin:0 auto}
.vbk-top{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:clamp(40px,6vw,96px);align-items:end}
.vbk-eye{font:600 12px/1 'Onest',sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#b6f500}
.vbk h2{margin:20px 0 0;font:600 clamp(42px,6.4vw,96px)/.98 'Space Grotesk',sans-serif;letter-spacing:-.045em;color:#f6f9ff}
.vbk p{margin:22px 0 0;font-size:clamp(16px,1.3vw,19px);line-height:1.5;color:#b9c6e0;max-width:40ch}
.vbk-btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}
.vbk-btns a{display:inline-flex;align-items:center;min-height:54px;padding:0 28px;border-radius:100px;font:600 16px/1 'Space Grotesk',sans-serif;text-decoration:none;color:#f6f9ff;background:rgba(255,255,255,.1);transition:background .3s ease}
.vbk-btns a:hover{background:rgba(255,255,255,.18)}.vbk-btns .vbk-main{background:#b6f500;color:#06140a}.vbk-btns .vbk-main:hover{background:#cbff3d}
.vbk ul{list-style:none;margin:0;padding:0;border-top:1px solid rgba(255,255,255,.16)}
.vbk li{border-bottom:1px solid rgba(255,255,255,.16)}
.vbk li a,.vbk-row{display:grid;grid-template-columns:92px minmax(0,1fr) auto;align-items:center;min-height:66px;color:#f6f9ff;text-decoration:none}
.vbk li small{font-size:14px;color:#a9bcdd}.vbk li b{font:500 clamp(16px,1.35vw,19px)/1.3 'Space Grotesk',sans-serif;letter-spacing:-.01em;overflow-wrap:anywhere}
.vbk li i{font-style:normal;font-size:18px;color:#b6f500;transition:transform .35s cubic-bezier(.2,.7,.3,1)}.vbk li a:hover b{color:#b6f500}.vbk li a:hover i{transform:translateX(5px)}
.vbk footer{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 24px;margin-top:clamp(56px,9vh,104px);padding-top:16px;border-top:1px solid rgba(255,255,255,.12);font-size:14px;color:#a9bcdd}
.vbk footer a{display:inline-flex;align-items:center;min-height:44px;font-weight:600;color:#eaf0ff;text-decoration:none}
@media (max-width:900px){.vbk-top{grid-template-columns:minmax(0,1fr);align-items:start}}

/* dot rail */
[data-vbrail]{gap:0!important;padding:8px 5px!important}
.vbn{position:relative;display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%}
.vbn em{position:absolute;right:38px;padding:8px 12px;border-radius:100px;background:#0a0f1e;color:#fff;font:600 13px/1 'Space Grotesk',sans-serif;white-space:nowrap;opacity:0;transform:translateX(6px);transition:opacity .2s ease,transform .25s ease;pointer-events:none}
.vbn:hover em,.vbn:focus-visible em{opacity:1;transform:none}
html:not(.vb-light) .vbn [data-nav]:not([style*="182, 245"]){background:#6b7fa8!important}

/* menu open over the reel: the bar goes back to dark type, or it vanishes on the light panel */
html.vb-light.vb-ontop.vb-menu [data-chrome="header"] a:not([href="#contact"]),html.vb-light.vb-ontop.vb-menu [data-chrome="header"] a:not([href="#contact"]) *,html.vb-light.vb-ontop.vb-menu [data-chrome="header"] button,html.vb-light.vb-ontop.vb-menu [data-chrome="header"] button *{color:#0a0f1e!important}
html.vb-light.vb-ontop.vb-menu [data-chrome="header"] button{background:rgba(16,24,48,.06)!important;border-color:rgba(16,24,48,.14)!important}
html.vb-light.vb-ontop.vb-menu [data-chrome="header"] svg [stroke]{stroke:#0a0f1e}
html.vb-light.vb-ontop.vb-menu [data-chrome="bar1"],html.vb-light.vb-ontop.vb-menu [data-chrome="bar2"]{background:#0a0f1e!important}
[data-chrome="menu"] a:not([data-menu-link]){display:inline-flex;align-items:center;min-height:44px}
/* gallery is dark in both themes, so its close button stays light */
[data-vbgal-close]{color:#fff!important;border-color:rgba(255,255,255,.4)!important;background:rgba(255,255,255,.12)!important}
[data-vbgal-close]:hover{color:#06140a!important;background:#b6f500!important;border-color:#b6f500!important}
[data-vbgal-close] svg [stroke]{stroke:currentColor}
/* header on phones */
@media (max-width:760px){[data-chrome="header"]{padding-left:20px!important;padding-right:20px!important;gap:8px!important}[data-chrome="header"] a[href="#contact"]{min-height:44px;align-items:center}[data-chrome="header"]>*{min-width:0}[data-chrome="header"] a[href="#top"],[data-chrome="header"]>a:first-child{font-size:16px!important}[data-chrome="menu-btn"]{padding-left:14px!important;padding-right:14px!important;min-height:44px}}

/* reel: shade the corner the words sit in, leave the picture clean elsewhere */
.vbr-shade{background:radial-gradient(95% 105% at 0% 100%,rgba(5,7,13,.94) 0%,rgba(5,7,13,.78) 38%,rgba(5,7,13,0) 78%),linear-gradient(0deg,rgba(5,7,13,.82) 0%,rgba(5,7,13,.12) 38%,rgba(5,7,13,0) 62%,rgba(5,7,13,.62) 100%)}
@media (max-width:760px){.vbr-shade{background:linear-gradient(0deg,rgba(5,7,13,.96) 0%,rgba(5,7,13,.86) 48%,rgba(5,7,13,.12) 74%,rgba(5,7,13,.6) 100%)}}
@media (prefers-reduced-motion:reduce){.vbk li i,.vbn em,.vbr2-go{transition:none}}
"""


JS = r"""
(function () {
  var KEY = 'vb-theme';
  var saved = null;
  try { saved = localStorage.getItem(KEY); if (!saved) { localStorage.setItem(KEY, 'light'); saved = 'light'; } } catch (e) { saved = 'light'; }
  var root = document.documentElement;

  // hero motion: hold the entrance until the loader has gone
  (function () {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
    root.classList.add('vb-motion');
    var n = 0;
    (function ready() {
      var l = document.querySelector('[data-chrome="loader"]'), cs = l && getComputedStyle(l);
      if (!l || cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.1 || n++ > 60) { root.classList.add('vb-ready'); return; }   // ponytail: 6s cap so a stuck loader never hides the hero
      setTimeout(ready, 100);
    })();
  })();
  // showreel: one silent looping video of 12 shots x 2.8 s with hard cuts. The counter, bars and flash follow
  // video.currentTime, so they stay on the cut even after buffering. Until the video is really playing -
  // and for reduced motion, data saver, or any failure - the same 12 shots run as stills with a slow camera move.
  (function () {
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var conn = navigator.connection || {};
    var lean = !!conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
    (function bind(k) {
      var box = document.querySelector('[data-vbr]');
      if (!box) { if (k < 100) { setTimeout(function () { bind(k + 1); }, 100); } return; }
      var f = box.querySelectorAll('.vbr-f'), bars = box.querySelectorAll('.vbr-bars span'), now = box.querySelector('[data-vbr-now]'), flash = box.querySelector('.vbr-flash');
      var v = box.querySelector('[data-vbr-v]'), seg = v ? parseFloat(v.getAttribute('data-seg')) || 2.8 : 2.8;
      var i = -1, timer = null, live = false, raf = 0, seen = false, started = false;
      function pad(n) { return n < 10 ? '0' + n : '' + n; }
      function want(n) { var im = f[n % f.length], src = im.getAttribute('data-src'); if (src && !im.getAttribute('src')) { im.setAttribute('src', src); } }
      function bar(n, at) {   // restart the shot's bar, already 'at' seconds in
        var b = bars[n]; if (!b) { return; }
        b.className = ''; void b.offsetWidth;
        b.style.setProperty('--vbr-at', (-at).toFixed(3) + 's');
        b.className = 'on';
      }
      function show(n, at) {
        var prev = i; i = n;
        if (!live) { if (prev > -1) { f[prev].className = 'vbr-f'; } want(n); f[n].className = 'vbr-f on' + (n % 2 ? ' alt' : ''); want(n + 1); }
        for (var j = 0; j < bars.length; j++) { if (j !== n) { bars[j].className = j < n ? 'done' : ''; } }
        bar(n, at || 0);
        now.innerHTML = '<b>' + pad(n + 1) + '</b> / ' + pad(f.length) + ' &middot; ';
        now.appendChild(document.createTextNode(f[n].getAttribute('data-label') || ''));
        if (prev > -1 && prev !== n && !still) { flash.className = 'vbr-flash'; void flash.offsetWidth; flash.className = 'vbr-flash go'; }
      }
      function stills() { if (!timer && !still) { timer = setInterval(function () { show((i + 1) % f.length, 0); }, seg * 1000); } }
      function tick() {   // video mode: whichever shot the playhead is in is the shot on screen
        var t = v.currentTime || 0, n = Math.floor(t / seg) % f.length;
        if (n !== i) { show(n, t - Math.floor(t / seg) * seg); }
        raf = window.requestAnimationFrame(tick);
      }
      function stop() { if (raf) { window.cancelAnimationFrame(raf); raf = 0; } }
      function fail() {   // back to the stills, from the shot that was showing
        stop(); live = false; box.classList.remove('live'); box.classList.remove('wait');
        if (v) { try { v.pause(); } catch (e) {} v.removeAttribute('src'); try { v.load(); } catch (e) {} v = null; }
        if (i > -1) { want(i); f[i].className = 'vbr-f on'; }
        stills();
      }
      function play() { if (!v) { return; } var p = v.play(); if (p && p.then) { p.then(null, function () { if (!live) { fail(); } }); } }
      function start() {   // first time the hero is on screen: fetch the right size and play muted inline (autoplay-safe)
        if (started || !v) { return; }
        started = true;
        var small = (window.innerWidth || 1280) <= 900 && v.getAttribute('data-src-small');
        v.muted = true; v.defaultMuted = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.playsInline = true;
        v.addEventListener('playing', function () {
          box.classList.remove('wait');
          if (!live) { live = true; if (timer) { clearInterval(timer); timer = null; } box.classList.add('live'); i = -1; }
          else { var t = v.currentTime || 0; bar(i, t - Math.floor(t / seg) * seg); }   // re-sync the bar after a stall
          stop(); tick();
        });
        v.addEventListener('waiting', function () { if (live) { box.classList.add('wait'); } });
        v.addEventListener('pause', stop);
        v.addEventListener('error', fail);
        v.src = small || v.getAttribute('data-src');
        v.load(); play();
        setTimeout(function () { if (v && !live) { fail(); } }, 12000);   // never stuck on a video that will not start
      }
      var hero = document.querySelector('[data-hero]');
      function top() { if (hero && window.pageYOffset < hero.offsetHeight - 80) { root.classList.add('vb-ontop'); } else { root.classList.remove('vb-ontop'); } }
      top(); window.addEventListener('scroll', top, { passive: true });
      show(0, 0);
      if (still) { return; }
      var ok = !lean && v && v.canPlayType && v.canPlayType('video/mp4; codecs="avc1.640028"') !== '';
      if (!ok && v) { v = null; }
      (function go() {
        if (!root.classList.contains('vb-ready')) { setTimeout(go, 100); return; }
        stills();
        if (!v) { return; }
        if (!('IntersectionObserver' in window)) { start(); return; }
        // ponytail: also gates the dark theme, where the reel is display:none and never intersects
        new IntersectionObserver(function (es) {
          seen = es[0].isIntersecting;
          if (seen) { start(); if (live && v && v.paused) { play(); } }
          else if (live && v && !v.paused) { v.pause(); }
        }, { threshold: 0.15 }).observe(box);
      })();
    })(0);
  })();
  function setClass(on) { if (on) { root.classList.add('vb-light'); } else { root.classList.remove('vb-light'); } }
  setClass(saved === 'light');

  var INK = [['rgb(246, 249, 255)', 'rgb(10, 15, 30)'], ['rgb(234, 240, 255)', 'rgb(28, 39, 64)'], ['rgb(207, 224, 255)', 'rgb(39, 54, 90)'], ['rgb(141, 160, 196)', 'rgb(76, 90, 117)'], ['rgb(93, 110, 142)', 'rgb(91, 105, 128)'],
             ['rgb(182, 245, 0)', 'rgb(79, 122, 0)'], ['rgb(127, 212, 255)', 'rgb(15, 110, 170)'], ['rgba(255, 255, 255,', 'rgba(16, 24, 48,'], ['rgb(4, 6, 13)', 'rgb(255, 255, 255)']];
  function conv(v) { for (var i = 0; i < INK.length; i++) { v = v.split(INK[i][0]).join(INK[i][1]); } return v; }
  // Cards in Tools and Experience are drawn by script after the host has themed the page, so they get their own pass.
  function themeLate(light) {
    var els = document.querySelectorAll('#tools [style], #experience [style], #tools svg *');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.tagName === 'IMG') { continue; }
      var st = el.getAttribute('style');
      if (el._vbS === undefined) { el._vbS = st ? undo(st) : st; el._vbF = el.getAttribute('fill'); el._vbK = el.getAttribute('stroke'); }
      if (light) {
        if (el._vbS) { el.setAttribute('style', conv(el.style && el._vbS ? cssRgb(el._vbS) : el._vbS)); }
        if (el._vbF) { el.setAttribute('fill', conv(cssRgb(el._vbF))); }
        if (el._vbK) { el.setAttribute('stroke', conv(cssRgb(el._vbK))); }
      } else {
        if (el._vbS) { el.setAttribute('style', el._vbS); }
        if (el._vbF) { el.setAttribute('fill', el._vbF); }
        if (el._vbK) { el.setAttribute('stroke', el._vbK); }
      }
    }
  }
  var BACK = [['rgb(10, 15, 30)', 'rgb(246, 249, 255)'], ['rgb(12, 18, 34)', 'rgb(243, 247, 255)'], ['rgb(16, 25, 46)', 'rgb(240, 245, 255)'], ['rgb(28, 39, 64)', 'rgb(234, 240, 255)'], ['rgb(39, 54, 90)', 'rgb(207, 224, 255)'], ['rgb(76, 90, 117)', 'rgb(141, 160, 196)'], ['rgb(96, 134, 0)', 'rgb(182, 245, 0)']];
  function undo(v) { for (var i = 0; i < BACK.length; i++) { v = v.split(BACK[i][0]).join(BACK[i][1]); } return v; }   // the host may have themed these before they were first seen
  var HEX = { '#f6f9ff': 'rgb(246, 249, 255)', '#eaf0ff': 'rgb(234, 240, 255)', '#cfe0ff': 'rgb(207, 224, 255)', '#8da0c4': 'rgb(141, 160, 196)', '#5d6e8e': 'rgb(93, 110, 142)', '#b6f500': 'rgb(182, 245, 0)', '#7fd4ff': 'rgb(127, 212, 255)', '#04060d': 'rgb(4, 6, 13)' };
  function cssRgb(s) { s = s.replace(/rgba\(\s*255\s*,\s*255\s*,\s*255\s*,/g, 'rgba(255, 255, 255,').replace(/#[0-9a-fA-F]{6}\b/g, function (h) { return HEX[h.toLowerCase()] || h; }); return s; }

  function minText() {   // nothing below 12px, including text scripts draw later
    var els = document.querySelectorAll('body span, body p, body a, body div, body li, body dt, body b');
    for (var i = 0; i < els.length; i++) {
      var e = els[i];
      if (e.children.length || !e.textContent.trim() || e.closest('[data-chrome="loader"]')) { continue; }
      if (parseFloat(getComputedStyle(e).fontSize) < 12) { e.style.fontSize = '12px'; }
    }
  }
  function tick(light) { themeLate(light); minText(); }

  var tries = 0;
  (function wait() {
    var btn = document.querySelector('[data-chrome="theme-btn"]');
    var nav = document.querySelector('[data-nav]');
    if (!btn || !nav) { if (tries++ < 120) { setTimeout(wait, 100); } return; }
    btn.addEventListener('click', function () {
      setTimeout(function () { var l = false; try { l = localStorage.getItem(KEY) === 'light'; } catch (e) {} setClass(l); tick(l); }, 30);
    });
    // the menu button flips its own label; mirror that as a class so the bar can change colour with it
    var lab = document.querySelector('[data-chrome="menu-btn"]') || document.querySelector('[data-chrome="header"] button:last-of-type');
    if (lab && window.MutationObserver) {
      var flip = function () { if (/close/i.test(lab.textContent)) { root.classList.add('vb-menu'); } else { root.classList.remove('vb-menu'); } };
      new MutationObserver(flip).observe(lab, { childList: true, characterData: true, subtree: true });
    }
    var gone = document.querySelectorAll('[data-nav="os"],[data-nav="launches"]');
    for (var i = 0; i < gone.length; i++) { gone[i].style.display = 'none'; }
    var hints = document.querySelectorAll('[data-hero] *');
    for (i = 0; i < hints.length; i++) { if (!hints[i].children.length && /scroll to dive|drag to explore/i.test(hints[i].textContent)) { var p = hints[i].parentElement; while (p.parentElement && p.parentElement.textContent.trim().length < 60) { p = p.parentElement; } p.setAttribute('data-vbhint', ''); break; } }
    // The host only themes reliably through its own switch, so a light first visit goes through it too.
    (function firstPaint(n) {
      var res = document.getElementById('results');
      var want = false; try { want = localStorage.getItem(KEY) === 'light'; } catch (e) {}
      if (!want || !res) { return; }
      if (getComputedStyle(res).backgroundColor !== 'rgb(4, 6, 13)') { return; }
      btn.click();
      var still = false; try { still = localStorage.getItem(KEY) === 'light'; } catch (e) {}
      if (!still) { btn.click(); }
      if (n > 0) { setTimeout(function () { firstPaint(n - 1); }, 300); }
    })(5);
    function now() { var l = false; try { l = localStorage.getItem(KEY) === 'light'; } catch (e) {} tick(l); }
    setTimeout(now, 500); setTimeout(now, 1500); setTimeout(now, 4000);
  })();
})();
"""


def apply(tpl, manifest, head_anchor, dark_css):
    def sub(a, b, n=-1):
        nonlocal tpl
        assert a in tpl, f"polish anchor missing: {a[:50]}"
        tpl = tpl.replace(a, b, n) if n > 0 else tpl.replace(a, b)

    # copy
    sub("Every craft in orbit.", "Films, design and AI for fintech and edtech brands.")
    sub("Creative lead · 8 years · Video · Design · AI", "Creative lead · Mumbai")
    sub("Bengaluru · working worldwide", "Mumbai · working worldwide")
    m = re.search(r'(<a href="#contact"[^>]*data-cursor="Talk"[^>]*>)[^<]*(</a>)', tpl)
    assert m, "header cta missing"
    tpl = tpl[:m.start()] + m.group(1) + "Work with me" + m.group(2) + tpl[m.end():]

    # shorter page: the node graph and launch pads repeat what the work list already shows
    for sid in ("os", "launches"):
        a, b = _section(tpl, sid)
        tpl = tpl[:a] + tpl[b:]
    # "A closer look" repeats four projects from the work list
    a = tpl.index("A closer look")
    a = tpl.rfind('<div style="position:relative; max-width:1400px; margin:clamp(64px,9vh,120px) auto 0;">', 0, a)
    assert a > 0, "closer look block missing"
    b = tpl.index("</section>", a)
    tpl = tpl[:a] + tpl[b:]

    # experience: cards instead of the hover-only career map
    a = tpl.index('<div data-chart="1"')
    b = tpl.index("<div data-vbexp")
    tpl = tpl[:a] + tpl[b:]
    sub('id="starchart"', 'id="experience"')
    sub("Hover a company to read what I owned there.", "What I owned at each company.")

    # one gutter: header, hero and brands used 56px and 90px against everyone else's 72px
    sub("clamp(20px,4vw,56px)", "clamp(20px,5vw,72px)")
    sub("max-width:1400px; margin:0 auto clamp(", "max-width:1440px; margin:0 auto clamp(")
    sub("padding:0 clamp(20px,5vw,90px)", "padding:0 clamp(20px,5vw,72px)")
    # monogram avatars: a tinted disc, not a lime ring
    sub("border:1px solid rgba(182,245,0,.35); background:rgba(182,245,0,.08)", "border:0; background:rgba(182,245,0,.16)")

    # the homepage leads with ads: UI/UX leaves the scroll and the menu; its row in the work list still opens case-studies/
    a, b = _section(tpl, "uiux")
    tpl = tpl[:a] + tpl[b:]
    tpl, n = re.subn(r'\s*<a href="#uiux" data-menu-link="1"[^>]*>.*?</a>', "", tpl, count=1, flags=re.S)
    assert n == 1, "uiux menu link missing"

    sub("Everyone sells<br>strategy. I ship<br>the thing.", "I make the ad,<br>read the data,<br>make the next one.")

    # results straight after the hero
    a, b = _section(tpl, "results")
    block = tpl[a:b]
    tpl = tpl[:a] + tpl[b:]
    at = tpl.index("<section data-vbwork2")
    tpl = tpl[:at] + block + tpl[at:]

    # the hero kept the dot lit after the next section had already claimed it
    sub("if (this._lightNav && y < vh * 0.5)", "if (this._lightNav && y < vh * 0.4)")
    # the loader only counts, nothing waits on it: about 0.6 s instead of 2
    sub("n + Math.max(0.7, (100 - n) * 0.035)", "n + Math.max(2.4, (100 - n) * 0.1)")
    sub("setTimeout(finish, 340)", "setTimeout(finish, 90)")

    # design pass: new results body, new contact section, dot rail in page order
    a, b = _section(tpl, "results")
    h = tpl.index("</header>", a) + len("</header>")
    assert h < b
    tpl = tpl[:h] + RESULTS_BODY + tpl[b:]
    a, b = _section(tpl, "contact")
    old = tpl[a:b]
    get = lambda rx: re.search(rx, old).group(1)
    new = CONTACT
    for k, v in (("__EMAIL__", get(r'href="mailto:([^"]+)"')), ("__TEL__", get(r'href="tel:([^"]+)"')), ("__PHONE__", get(r'href="tel:[^>]*>([^<]+)<')),
                 ("__LINKEDIN__", get(r'href="(https://www\.linkedin[^"]+)"')), ("__BEHANCE__", get(r'href="(https://www\.behance[^"]+)"'))):
        new = new.replace(k, v)
    tpl = tpl[:a] + new + tpl[b:]
    a = tpl.index('<div ref="{{ navRef }}"')
    b = tpl.index("</div>", a)
    dot = 'style="width:9px; height:9px; border-radius:50%; background:#243357; transition:all .4s ease;"'
    open_tag = tpl[a:tpl.index(">", a)].replace("<div ", "<div data-vbrail ")
    tpl = tpl[:a] + open_tag + ">" + "".join(f'<a class="vbn" href="#{i if i != "top" else ""}" aria-label="{l}"><span data-nav="{k}" {dot}></span><em aria-hidden="true">{l}</em></a>' for k, i, l in RAIL) + tpl[b:]
    sub('<section id="tools" style="', '<section id="tools" data-sec="tools" style="')

    # the numbers on section labels could never match the menu, so the labels lose them
    tpl = re.sub(r">\d{2,3} — ([^<]{2,40}<)", r">\1", tpl)

    # menu in page order
    link = re.compile(r'<a href="#(\w+)" data-menu-link="1"[^>]*>.*?</a>', re.S)
    hits = list(link.finditer(tpl))
    by = {h.group(1): h.group(0) for h in hits}
    order = [k for k in ("results", "work", "tools", "studio", "contact") if k in by]
    assert len(order) == len(hits), f"menu changed: {list(by)}"
    start, end = hits[0].start(), hits[-1].end()
    sep = tpl[hits[0].end():hits[1].start()]
    def renum(s, n):
        return re.sub(r">0\d<", f">{n:02d}<", s, count=1)
    tpl = tpl[:start] + sep.join(renum(by[k], i + 1) for i, k in enumerate(order)) + tpl[end:]

    # hero showreel for the light page (the dark page keeps the host's orbit)
    h = re.search(r'<div ref="\{\{ hostRef \}\}"[^>]*></div>', tpl)
    assert h, "hero host missing"
    close = tpl.index("</section>", h.end())
    tpl = tpl[:close] + HERO_REEL + tpl[close:]

    manifest[POLISH_UUID] = {"mime": "text/javascript", "compressed": False, "data": base64.b64encode(JS.encode()).decode()}
    tpl = tpl.replace(head_anchor, head_anchor + f'\n<script src="{POLISH_UUID}"></script>', 1)
    tpl = tpl.replace("</head>", "<style>" + "".join(light_css(c) for c in dark_css) + CSS + NEW_CSS + "</style></head>", 1)
    return tpl
