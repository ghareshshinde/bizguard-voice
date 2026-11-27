"""Renders the animated intro/problem/agitate/solution/outro scenes of the BizGuard Voice demo video.

Each scene is an HTML page with CSS animations. Frames are rendered deterministically: every frame
sets the Web Animations clock to t, then takes a screenshot. ffmpeg then turns the frames into an mp4.
Run: python3 tools/make_slides.py  (needs playwright + google-chrome + ffmpeg)
"""
import os, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

FPS = 25
OUT = os.path.join(os.path.dirname(__file__), '..', 'submission', 'scenes')
os.makedirs(OUT, exist_ok=True)

EASE = 'cubic-bezier(.2,.8,.2,1)'
BASE = """
*{box-sizing:border-box;margin:0}
body{width:1280px;height:720px;overflow:hidden;font-family:'Inter','Arial',sans-serif;position:relative}
.abs{position:absolute}
@keyframes up{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%%{opacity:0;transform:scale(.8)}100%%{opacity:1;transform:none}}
@keyframes left{from{opacity:0;transform:translateX(-60px)}to{opacity:1;transform:none}}
@keyframes right{from{opacity:0;transform:translateX(80px)}to{opacity:1;transform:none}}
.a{animation-timing-function:%(e)s;animation-fill-mode:both;animation-duration:.7s}
""" % {'e': EASE}

SHIELD = """<svg viewBox="0 0 64 72" width="%d" height="%d"><path d="M32 4 6 14v20c0 17 11 29 26 34 15-5 26-17 26-34V14z" fill="%s"/><path d="M21 36l8 8 15-17" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

def shield(size, fill, tick):
    return SHIELD % (size, int(size * 72 / 64), fill, tick)

# ---------- scene 1: introduction (complete on frame 0, only the background moves) ----------
S1 = """<style>%(base)s
body{background:linear-gradient(160deg,#07131c,#0b3b5c)}
@keyframes drift1{from{transform:translate(0,0)}to{transform:translate(120px,60px)}}
@keyframes drift2{from{transform:translate(0,0)}to{transform:translate(-100px,-50px)}}
@keyframes ring{from{transform:scale(.6);opacity:.5}to{transform:scale(1.6);opacity:0}}
@keyframes sheen{from{left:-30%%}to{left:130%%}}
.orb{width:520px;height:520px;border-radius:50%%;filter:blur(70px)}
.o1{background:#1a6fa8;opacity:.45;left:-120px;top:-140px;animation:drift1 3.5s linear both}
.o2{background:#ffc94d;opacity:.16;right:-140px;bottom:-200px;animation:drift2 3.5s linear both}
.wrap{left:90px;top:0;height:720px;display:flex;flex-direction:column;justify-content:center;right:90px}
.tag{font-size:28px;font-weight:700;color:#9fd0ee;letter-spacing:2px}
.ev{font-size:76px;font-weight:800;line-height:1.1;margin:18px 0 10px;color:#ffc94d}
.rd{font-size:32px;color:#cfe3f1;margin-bottom:46px}
.pj{font-size:56px;font-weight:800;color:#fff;display:flex;align-items:center;gap:22px}
.ds{font-size:32px;color:#cfe3f1;margin-top:12px}
.me{font-size:26px;color:#8fa8b9;margin-top:36px}
.rings{right:110px;top:30px;width:260px;height:260px}
.rings i{position:absolute;inset:0;border:3px solid #ffc94d;border-radius:50%%;animation:ring 2.4s linear infinite}
.shine{position:absolute;top:0;width:18%%;height:100%%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.35),transparent);animation:sheen 1.2s .9s ease-in-out both}
.evw{position:relative;display:inline-block;overflow:hidden;align-self:flex-start}
</style>
<div class="abs orb o1"></div><div class="abs orb o2"></div>
<div class="abs rings"><i></i><i style="animation-delay:-.8s"></i><i style="animation-delay:-1.6s"></i>
<div class="abs" style="left:70px;top:60px">%(sh)s</div></div>
<div class="abs wrap">
<div class="tag">SCALER x WISPR FLOW</div>
<div class="evw"><div class="ev">India Runs on Voice</div><div class="shine"></div></div>
<div class="rd">Round 2 build submission  |  Theme: Livelihoods and small business</div>
<div class="pj">%(sh2)s BizGuard Voice</div>
<div class="ds">A voice-first security guard for small businesses.</div>
<div class="me">Gharesh Shinde</div></div>
""" % {'base': BASE, 'sh': shield(130, '#ffc94d', '#0b3b5c'), 'sh2': shield(52, '#ffc94d', '#0b3b5c')}

# ---------- scene 2: problem (alarm black, count-up number, ring fill) ----------
S2 = """<style>%(base)s
body{background:radial-gradient(ellipse at 20%% 30%%,#3a0d12 0%%,#0b0b10 60%%);color:#fff}
@keyframes grid{from{background-position:0 0}to{background-position:0 80px}}
.grid{inset:0;background-image:linear-gradient(rgba(255,80,60,.09) 1px,transparent 1px);background-size:100%% 40px;animation:grid 5.5s linear both}
@keyframes flash{0%%,100%%{opacity:0}50%%{opacity:.35}}
.flash{inset:0;background:#ff2d1a;animation:flash .5s 2.1s both}
.lbl{left:90px;top:96px;font-size:26px;font-weight:700;letter-spacing:3px;color:#ffb020}
.num{left:90px;top:150px;font-size:140px;font-weight:900;line-height:1;color:#fff}
.num span{color:#ff4b3a}
.sub{left:94px;top:330px;width:640px;font-size:38px;font-weight:700;line-height:1.25}
.ring{right:90px;top:110px;width:300px;height:300px}
.ring svg{transform:rotate(-90deg)}
@keyframes dash{from{stroke-dashoffset:565}to{stroke-dashoffset:492}}
.ring circle.f{animation:dash 1.4s 1.6s %(e)s both}
.rc{right:90px;top:110px;width:300px;height:300px;display:flex;align-items:center;justify-content:center;font-size:84px;font-weight:900}
.rcap{right:90px;top:430px;width:300px;text-align:center;font-size:28px;color:#ffd9d4;font-weight:600}
.mute{left:94px;top:510px;font-size:28px;color:#b9a9ad;width:700px;line-height:1.35}
.src{left:94px;top:662px;font-size:20px;color:#8a7a7e}
</style>
<div class="abs grid"></div><div class="abs flash"></div>
<div class="abs lbl a" style="animation-name:fade">VOICE-FIRST SECURITY</div>
<div class="abs num a" style="animation-name:up;animation-delay:.2s"><b id="n1">0.00</b><span> lakh</span></div>
<div class="abs sub a" style="animation-name:up;animation-delay:.6s">attacks on Indian small businesses in six months.</div>
<div class="abs ring a" style="animation-name:pop;animation-delay:1.3s"><svg width="300" height="300" viewBox="0 0 220 220"><circle cx="110" cy="110" r="90" fill="none" stroke="#2a1a1e" stroke-width="20"/><circle class="f" cx="110" cy="110" r="90" fill="none" stroke="#ffb020" stroke-width="20" stroke-linecap="round" stroke-dasharray="565" stroke-dashoffset="565"/></svg></div>
<div class="abs rc a" style="animation-name:fade;animation-delay:1.3s"><b id="n2">0</b>%%</div>
<div class="abs rcap a" style="animation-name:up;animation-delay:2.2s">have a security policy</div>
<div class="abs mute a" style="animation-name:up;animation-delay:3.0s">Nobody has time to read a dashboard. Small clinics and shops run on CCTV, a router and WhatsApp, with no IT person.</div>
<div class="abs src a" style="animation-name:fade;animation-delay:3.6s">Source: Kaspersky, Jan to Jun 2026</div>
""" % {'base': BASE, 'e': EASE}

# ---------- scene 3: agitate (dark crimson, three mock UI cards arriving one by one) ----------
S3 = """<style>%(base)s
body{background:linear-gradient(180deg,#14060a,#2a0a10);color:#fff}
@keyframes sweep{from{top:-10%%}to{top:110%%}}
.scan{left:0;right:0;height:120px;background:linear-gradient(180deg,transparent,rgba(255,60,50,.10),transparent);animation:sweep 3s linear both}
.h{left:70px;top:48px;font-size:26px;font-weight:700;letter-spacing:3px;color:#ff6b5b}
.t{left:70px;top:90px;font-size:50px;font-weight:800;width:1100px;line-height:1.15}
.card{top:210px;width:360px;height:300px;border-radius:18px;background:#1d1217;border:1px solid #4a2630;overflow:hidden}
.c1{left:70px}.c2{left:460px}.c3{left:850px}
.cap{top:526px;width:360px;font-size:24px;color:#ffd9d4;font-weight:600}
.cam{position:absolute;inset:0;background:linear-gradient(135deg,#0d1a20,#16303a)}
.cam:before{content:'';position:absolute;left:40px;right:40px;bottom:0;height:150px;background:#0a1318;border-radius:10px 10px 0 0}
.cam:after{content:'';position:absolute;left:120px;bottom:100px;width:70px;height:110px;background:#050b0e;border-radius:35px 35px 0 0}
@keyframes blink{50%%{opacity:.15}}
.live{position:absolute;left:14px;top:14px;font-size:16px;font-weight:700;display:flex;gap:8px;align-items:center}
.live i{width:12px;height:12px;border-radius:50%%;background:#ff3b30;animation:blink 1s infinite}
.chip{position:absolute;left:14px;right:14px;bottom:14px;background:#ff3b30;color:#fff;border-radius:10px;padding:10px 12px;font-size:18px;font-weight:700}
.wa{background:#0b1f1a}.wah{background:#128c7e;padding:16px 18px;font-size:22px;font-weight:700}
.row{padding:16px 18px;border-bottom:1px solid #1d3a33;font-size:20px;color:#cfe;display:flex;justify-content:space-between;align-items:center}
.bad{background:#3a1218;color:#ff8a7d;font-weight:700}
.tagx{background:#ff3b30;color:#fff;border-radius:8px;padding:4px 9px;font-size:15px;font-weight:700}
.em{background:#f4f4f6;color:#222}.emh{padding:16px 18px;border-bottom:1px solid #ddd;font-size:17px;color:#555}
.emb{padding:16px 18px;font-size:23px;font-weight:800;line-height:1.25}
.btn{margin:12px 18px;display:inline-block;background:#1a56db;color:#fff;border-radius:8px;padding:12px 22px;font-size:20px;font-weight:700}
@keyframes cur{0%%{transform:translate(120px,90px);opacity:0}30%%{opacity:1}70%%{transform:translate(0,0)}85%%{transform:translate(0,0) scale(.85)}100%%{transform:translate(0,0);opacity:1}}
.cursor{position:absolute;left:100px;top:235px;width:28px;height:28px;animation:cur 1.4s 3.1s ease-in-out both}
@keyframes bad{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:none}}
.line{left:70px;top:620px;font-size:29px;font-weight:700;color:#fff;width:1140px}
.line b{color:#ff6b5b}
</style>
<div class="abs scan"></div>
<div class="abs h a" style="animation-name:fade">ONE MISTAKE IS ENOUGH</div>
<div class="abs t a" style="animation-name:up;animation-delay:.1s">Three small things that happen every week.</div>

<div class="abs card c1 a" style="animation-name:up;animation-delay:.7s"><div class="cam"></div><div class="live"><i></i>LIVE  Clinic camera</div><div class="chip a" style="animation-name:bad;animation-delay:1.5s">Unknown viewer: 103.x.x.x</div></div>
<div class="abs cap c1 a" style="animation-name:fade;animation-delay:1.0s;left:70px">A stranger watching your clinic camera</div>

<div class="abs card c2 wa a" style="animation-name:up;animation-delay:1.6s"><div class="wah">WhatsApp Business  |  Linked devices</div><div class="row"><span>Your phone</span><span>Active</span></div><div class="row bad a" style="animation-name:fade;animation-delay:2.3s"><span>Windows PC, Mumbai</span><span class="tagx">Not yours</span></div></div>
<div class="abs cap c2 a" style="animation-name:fade;animation-delay:1.9s;left:460px">Your WhatsApp Business on someone else's device</div>

<div class="abs card c3 em a" style="animation-name:up;animation-delay:2.5s"><div class="emh">From: gst-refund@gov-in.xyz</div><div class="emb">Notice: GST penalty. Pay today to avoid action.</div><div class="btn">View notice</div></div>
<div class="abs cursor a" style="animation-name:cur;left:935px;top:385px"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M4 2l16 9-7 2-3 7z" fill="#111" stroke="#fff" stroke-width="1.5"/></svg></div>
<div class="abs cap c3 a" style="animation-name:fade;animation-delay:2.8s;left:850px">A fake GST notice that gets clicked</div>

<div class="abs line a" style="animation-name:up;animation-delay:4.2s">A default password. A fake GST email. <b>Nobody notices until it is too late.</b></div>
""" % {'base': BASE}

# ---------- scene 4: solution (calm light teal, phone call + chat bubbles) ----------
S4 = """<style>%(base)s
body{background:linear-gradient(135deg,#e9fbf3,#bdeedc);color:#0b2e2a}
@keyframes blobm{from{transform:translate(0,0) scale(1)}to{transform:translate(-60px,40px) scale(1.15)}}
.blob{width:560px;height:560px;border-radius:50%%;background:#6fd6b4;opacity:.35;filter:blur(60px);right:-120px;top:-120px;animation:blobm 6s ease-in-out both}
.lab{left:80px;top:96px;font-size:26px;font-weight:800;letter-spacing:3px;color:#0f9275}
.hd{left:80px;top:140px;width:640px;font-size:54px;font-weight:800;line-height:1.12}
.s1{left:80px;top:372px;font-size:30px;color:#235a52;font-weight:600;width:700px;white-space:nowrap}
.s2{left:80px;top:446px;font-size:36px;font-weight:700}
.s2 b{background:#0f9275;color:#fff;border-radius:12px;padding:2px 16px}
.note{left:80px;top:566px;font-size:24px;color:#235a52;display:flex;gap:12px;align-items:center;width:640px}
.phone{left:800px;top:50px;width:340px;height:620px;border-radius:44px;background:#0d1b1f;border:8px solid #12302f;overflow:hidden;box-shadow:0 30px 60px rgba(8,60,50,.35)}
.call{inset:0;background:linear-gradient(180deg,#0f3b36,#07211f);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff}
@keyframes callout{to{opacity:0;transform:scale(1.05)}}
.call{animation:callout .5s 1.7s both}
@keyframes rp{from{transform:scale(.7);opacity:.7}to{transform:scale(1.7);opacity:0}}
.av{position:relative;width:120px;height:120px;border-radius:50%%;background:#0f9275;display:flex;align-items:center;justify-content:center}
.av i{position:absolute;inset:0;border:3px solid #3fe0b4;border-radius:50%%;animation:rp 1.2s linear infinite}
.cn{font-size:26px;font-weight:700;margin-top:26px}.cs{font-size:18px;color:#9ad9c8;margin-top:6px}
.chat{inset:0;padding:70px 16px 16px;display:flex;flex-direction:column;gap:14px}
.ch{position:absolute;left:0;right:0;top:0;background:#0f9275;color:#fff;font-weight:700;font-size:19px;padding:22px 18px 12px}
.b{max-width:250px;border-radius:16px;padding:12px 14px;font-size:19px;line-height:1.3}
.bot{background:#fff;color:#0b2e2a;align-self:flex-start}
.me{background:#0f9275;color:#fff;align-self:flex-end;font-weight:700}
.ok{align-self:center;background:#d8f7ea;color:#0a6e57;font-weight:800;border-radius:30px;padding:10px 18px;font-size:20px}
.chat{background:#eaf4f1}
</style>
<div class="abs blob"></div>
<div class="abs lab a" style="animation-name:fade">THE FIX</div>
<div class="abs hd a" style="animation-name:up;animation-delay:.15s">BizGuard Voice calls the owner and talks them through it.</div>
<div class="abs s1 a" style="animation-name:up;animation-delay:1.0s">Hindi, Tamil or English. One step at a time.</div>
<div class="abs s2 a" style="animation-name:up;animation-delay:1.8s">The owner only says <b>'ho gaya'</b>.</div>
<div class="abs note a" style="animation-name:up;animation-delay:3.4s">%(lock)s<span>Passwords are typed on the device, never spoken to us.</span></div>
<div class="abs phone a" style="animation-name:right;animation-delay:.3s">
<div class="abs chat"><div class="ch">BizGuard Voice</div>
<div class="b bot a" style="animation-name:up;animation-delay:2.2s">Namaste. Aapke camera ka password default hai. Badalte hain?</div>
<div class="b me a" style="animation-name:up;animation-delay:3.0s">haan</div>
<div class="b bot a" style="animation-name:up;animation-delay:3.6s">Camera app kholiye. Settings, phir Password.</div>
<div class="b me a" style="animation-name:up;animation-delay:4.4s">ho gaya</div>
<div class="ok a" style="animation-name:pop;animation-delay:5.0s">Fixed. Shabash!</div></div>
<div class="abs call"><div class="av"><i></i><i style="animation-delay:-.6s"></i>%(sh)s</div><div class="cn">BizGuard Voice</div><div class="cs">Incoming call  |  Hindi</div></div>
</div>
""" % {'base': BASE, 'sh': shield(60, '#fff', '#0f9275'),
       'lock': '<svg viewBox="0 0 24 24" width="30" height="30"><rect x="4" y="10" width="16" height="11" rx="3" fill="#0f9275"/><path d="M8 10V7a4 4 0 018 0v3" fill="none" stroke="#0f9275" stroke-width="2.5"/></svg>'}

# ---------- scene 5: outro (brand navy again, centred layout, question reveals word by word) ----------
words = 'Which password in your business is still the default?'.split()
wspans = ''.join('<span class="w a" style="animation-name:up;animation-delay:%.2fs">%s</span> ' % (0.5 + i * 0.16, w) for i, w in enumerate(words))
S5 = """<style>%(base)s
body{background:radial-gradient(ellipse at 50%% 40%%,#0e4f7a 0%%,#07131c 70%%);color:#fff;text-align:center}
@keyframes zoom{from{transform:scale(1)}to{transform:scale(1.06)}}
.bg{inset:0;background:radial-gradient(circle at 50%% 120%%,rgba(255,201,77,.25),transparent 55%%);animation:zoom 9.5s linear both}
.ev{left:0;right:0;top:70px;font-size:22px;font-weight:700;letter-spacing:3px;color:#9fd0ee}
.q{left:120px;right:120px;top:150px;font-size:66px;font-weight:800;line-height:1.18}
.w{display:inline-block}
.nm{left:0;right:0;top:420px;font-size:42px;font-weight:800;color:#ffc94d}
.fl{left:0;right:0;top:482px;font-size:28px;color:#cfe3f1}
.gh{background:#fff;color:#07131c;font-size:30px;font-weight:800;border-radius:40px;padding:14px 36px}
.ghw{left:0;right:0;top:560px;display:flex;justify-content:center}
</style>
<div class="abs bg"></div>
<div class="abs ev a" style="animation-name:fade">OUR BUILD FOR SCALER x WISPR FLOW: INDIA RUNS ON VOICE</div>
<div class="abs q">%(w)s</div>
<div class="abs nm a" style="animation-name:up;animation-delay:3.0s">Gharesh Shinde</div>
<div class="abs fl a" style="animation-name:up;animation-delay:3.3s">BizGuard Voice: a voice-first security guard for small businesses</div>
<div class="abs ghw a" style="animation-name:pop;animation-delay:3.8s"><div class="gh">github.com/ghareshshinde/bizguard-voice</div></div>
""" % {'base': BASE, 'w': wspans}


# ---------- scene 6: recap (indigo, three ticks draw in) ----------
def tick_row(i, text, delay):
    return ('<div class="row a" style="animation-name:left;animation-delay:%.2fs"><svg width="64" height="64" viewBox="0 0 64 64"><circle class="c" cx="32" cy="32" r="28" fill="none" stroke="#ffc94d" stroke-width="5" stroke-dasharray="176" stroke-dashoffset="176" style="animation:draw .6s %.2fs %s both"/>'
            '<path class="k" d="M19 33l9 9 17-20" fill="none" stroke="#ffc94d" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="50" stroke-dashoffset="50" style="animation:draw .4s %.2fs %s both"/></svg><span>%s</span></div>'
            % (delay, delay + .1, EASE, delay + .55, EASE, text))
S6 = """<style>%(base)s
body{background:linear-gradient(135deg,#1b1740,#3a2f8f);color:#fff}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
.halo{width:700px;height:700px;right:-220px;top:-260px;border-radius:50%%;border:2px dashed #ffffff22;animation:spin 20s linear both}
.halo2{width:460px;height:460px;right:-100px;top:-140px;border-radius:50%%;border:2px dashed #ffffff18;animation:spin 14s linear reverse both}
.lab{left:90px;top:90px;font-size:26px;font-weight:800;letter-spacing:3px;color:#b8b0ff}
.rows{left:90px;top:190px;width:1100px;display:flex;flex-direction:column;gap:34px}
.row{display:flex;align-items:center;gap:26px;font-size:48px;font-weight:800;line-height:1.15}
.row small{display:block;font-size:26px;font-weight:500;color:#cfcaff}
.fin{left:90px;top:610px;font-size:32px;font-weight:700;color:#ffc94d}
</style>
<div class="abs halo"></div><div class="abs halo2"></div>
<div class="abs lab a" style="animation-name:fade">WHAT YOU JUST SAW</div>
<div class="abs rows">%(r1)s%(r2)s%(r3)s</div>
<div class="abs fin a" style="animation-name:up;animation-delay:3.0s">Detect. Call. Guide. In the owner's own language.</div>
""" % {'base': BASE, 'r1': tick_row(1, 'It spots the problem<small>CCTV, WhatsApp, fake email, router</small>', .5),
       'r2': tick_row(2, 'It calls the owner<small>Hindi, Tamil or English, with a family code word</small>', 1.3),
       'r3': tick_row(3, 'It guides one step at a time<small>The owner says "ho gaya". Passwords are never spoken</small>', 2.1)}

# ---------- scene 7: impact (warm cream, before and after cards, segment chips) ----------
S7 = """<style>%(base)s
body{background:linear-gradient(135deg,#fff8ec,#ffe9bf);color:#2a2112}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.lab{left:80px;top:70px;font-size:26px;font-weight:800;letter-spacing:3px;color:#c27a00}
.hd{left:80px;top:112px;width:1100px;font-size:50px;font-weight:800;line-height:1.15}
.card{top:290px;width:470px;height:190px;border-radius:22px;padding:26px 30px;font-size:30px;font-weight:700;line-height:1.3}
.card small{display:block;font-size:20px;letter-spacing:2px;margin-bottom:10px;font-weight:800}
.bef{left:80px;background:#e9e3d6;color:#6b604b}
.aft{left:690px;background:#0f9275;color:#fff;box-shadow:0 14px 30px #0f927544}
.arrow{left:576px;top:350px;font-size:70px;color:#c27a00;font-weight:900}
.chips{left:80px;top:530px;display:flex;gap:16px}
.chp{background:#fff;border-radius:40px;padding:12px 26px;font-size:26px;font-weight:700;box-shadow:0 4px 14px #c27a0030}
.chp b{color:#0f9275;font-size:18px;margin-left:8px}
.bar{left:80px;top:490px;width:1120px;height:4px;background:#c27a00;transform-origin:left;animation:grow 1.2s 3.2s %(e)s both}
.met{left:80px;top:628px;font-size:26px;color:#6b5a30}
.met b{color:#2a2112}
</style>
<div class="abs lab a" style="animation-name:fade">WHY IT MATTERS</div>
<div class="abs hd a" style="animation-name:up;animation-delay:.1s">Owners fix the problem themselves, in minutes, with no IT person.</div>
<div class="abs card bef a" style="animation-name:left;animation-delay:.9s"><small>BEFORE</small>An English dashboard alert that nobody reads.</div>
<div class="abs arrow a" style="animation-name:pop;animation-delay:1.7s">&rarr;</div>
<div class="abs card aft a" style="animation-name:right;animation-delay:2.0s"><small>WITH BIZGUARD</small>A phone call in your language. Fixed by voice.</div>
<div class="abs bar"></div>
<div class="abs chips">
<div class="chp a" style="animation-name:up;animation-delay:3.6s">Clinics<b>FIRST</b></div>
<div class="chp a" style="animation-name:up;animation-delay:3.8s">CA offices<b>FIRST</b></div>
<div class="chp a" style="animation-name:up;animation-delay:4.0s">Shops</div>
<div class="chp a" style="animation-name:up;animation-delay:4.2s">Small factories</div></div>
<div class="abs met a" style="animation-name:fade;animation-delay:4.8s">The one number we will track: <b>percent of detected problems fixed within 24 hours.</b></div>
""" % {'base': BASE, 'e': EASE}

# ---------- scene 8: what is next (charcoal, timeline draws in, single ask) ----------
S8 = """<style>%(base)s
body{background:linear-gradient(180deg,#10151b,#1a232d);color:#fff}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.lab{left:90px;top:80px;font-size:26px;font-weight:800;letter-spacing:3px;color:#3fe0b4}
.hd{left:90px;top:122px;font-size:50px;font-weight:800}
.line{left:90px;top:300px;width:1100px;height:6px;border-radius:3px;background:linear-gradient(90deg,#3fe0b4,#ffc94d);transform-origin:left;animation:grow 2.2s .4s %(e)s both}
.n{top:276px;width:52px;height:52px;border-radius:50%%;background:#10151b;border:6px solid #3fe0b4}
.t{top:350px;width:330px;font-size:26px;line-height:1.35;color:#cfdbe3}
.t b{display:block;font-size:32px;color:#fff;margin-bottom:8px}
.ask{left:90px;top:560px;background:#ffc94d;color:#1a232d;font-size:32px;font-weight:800;border-radius:60px;padding:18px 40px}
</style>
<div class="abs lab a" style="animation-name:fade">WHAT IS NEXT</div>
<div class="abs hd a" style="animation-name:up;animation-delay:.1s">From a working prototype to 30 real businesses.</div>
<div class="abs line"></div>
<div class="abs n a" style="animation-name:pop;animation-delay:.4s;left:90px"></div>
<div class="abs n a" style="animation-name:pop;animation-delay:1.5s;left:480px"></div>
<div class="abs n a" style="animation-name:pop;animation-delay:2.6s;left:870px"></div>
<div class="abs t a" style="animation-name:up;animation-delay:.7s;left:90px"><b>Today</b>Working voice loop. Detection and the phone call are simulated.</div>
<div class="abs t a" style="animation-name:up;animation-delay:1.8s;left:480px"><b>Month 1</b>30 clinics and CA offices in Pune, free in return for weekly feedback.</div>
<div class="abs t a" style="animation-name:up;animation-delay:2.9s;left:870px"><b>Month 2 to 3</b>A small monthly fee. Vendors and CAs resell to their clients.</div>
<div class="abs ask a" style="animation-name:pop;animation-delay:3.9s">Looking for: pilot clinics, feedback and mentors</div>
""" % {'base': BASE, 'e': EASE}

COUNTERS = """
window.__seek=function(t){
 document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000});
 const ease=x=>1-Math.pow(1-x,3);
 const n1=document.getElementById('n1');
 if(n1){const p=Math.min(1,Math.max(0,(t-.3)/1.5));n1.textContent=(4.52*ease(p)).toFixed(2)}
 const n2=document.getElementById('n2');
 if(n2){const p=Math.min(1,Math.max(0,(t-1.6)/1.4));n2.textContent=Math.round(13*ease(p))}
};
"""

# (name, html, base duration the animations were designed for, played duration).
# The ratio slows the whole scene down so a narrator can keep pace; the hold after the last reveal grows too.
SCENES = [('s1', S1, 3.5, 4.5), ('s2', S2, 5.5, 8.0), ('s3', S3, 6.0, 9.0), ('s4', S4, 6.0, 9.0),
          ('s6', S6, 4.5, 7.0), ('s7', S7, 7.0, 10.0), ('s8', S8, 6.0, 8.5), ('s5', S5, 9.5, 10.0)]

def main():
    only = sys.argv[1:]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1280, 'height': 720})
        for name, html, base, dur in SCENES:
            if only and name not in only:
                continue
            d = '/tmp/frames_' + name
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            pg.set_content('<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>' + html + '<script>' + COUNTERS + '</script></body></html>')
            pg.wait_for_timeout(300)
            n = int(dur * FPS)
            k = dur / base
            for i in range(n):
                pg.evaluate('t=>window.__seek(t)', i / FPS / k)
                pg.screenshot(path='%s/%05d.jpg' % (d, i), type='jpeg', quality=95)
            out = os.path.join(OUT, name + '.mp4')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', d + '/%05d.jpg',
                            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-an', out], check=True)
            print(name, n, 'frames')
        b.close()

if __name__ == '__main__':
    main()
