# Records a silent screen demo of BizGuard Voice in headless Chrome (captions on screen, no audio).
import asyncio, subprocess, time, glob, shutil, os
from playwright.async_api import async_playwright
PACE = 45
srv = subprocess.Popen(['python3','-m','http.server','8099','-d','/home/claude/pehredar/public'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)

CAP_JS = """(t)=>{let d=document.getElementById('cap');if(!d){d=document.createElement('div');d.id='cap';
d.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:99;background:#000c;color:#fff;font:600 26px Arial;padding:16px 40px;text-align:center';document.body.appendChild(d);}
d.textContent=t;}"""

async def cap(p, t): return  # no burned-in captions by default
async def count(p): return await p.evaluate("document.querySelectorAll('#transcript p.guide').length")
async def last_len(p): return await p.evaluate("(()=>{const e=document.querySelectorAll('#transcript p.guide');return e.length?e[e.length-1].textContent.length:0})()")

async def settle(p):
    # wait until Pehredar has finished speaking its latest line(s) and is listening
    prev = -1
    while True:
        c = await count(p)
        if c != prev:
            prev = c; L = await last_len(p)
            await p.wait_for_timeout(max(1200, L*PACE) + 300)
            continue
        return
async def say(p, text, hold=900):
    await settle(p)
    await p.wait_for_timeout(hold)
    await p.type('#typeBox', text, delay=70)
    await p.wait_for_timeout(300)
    await p.press('#typeBox','Enter')

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1280,'height':720}, record_video_dir='/tmp/vid', record_video_size={'width':1280,'height':720})
        p = await ctx.new_page()
        await p.goto(f'http://localhost:8099/?fast=1&pace={PACE}')
        await p.evaluate("document.getElementById('demo').open=true")
        await cap(p, 'Small clinics and shops run on CCTV, a router and WhatsApp, with no IT person.')
        await p.wait_for_timeout(2500)

        await cap(p, 'It found the clinic CCTV still on its default password. It calls the owner.')
        await p.click('[data-event=cctv]'); await p.wait_for_timeout(5000)
        await p.click('#answer')
        await cap(p, 'It opens with a family code word, so the owner knows the call is real.')
        await say(p, 'haan karo')
        await cap(p, 'The owner replies in Hinglish. It understands.')
        await settle(p)
        await cap(p, 'Hospital noise: a mumbled answer. It does not guess, it asks again.')
        await say(p, 'hmm kya blah')
        await cap(p, 'Steps one to three: the owner just says "ho gaya". It double checks first.')
        await say(p, 'ho gaya'); await say(p, 'haan')
        await say(p, 'ho gaya'); await say(p, 'haan')
        await say(p, 'ho gaya'); await say(p, 'haan')
        await cap(p, 'Step four is the password. If the owner starts saying it aloud, it stops them.')
        await say(p, 'password hai 4821', hold=1500)
        await cap(p, 'It shows dots and stores nothing. The password is typed on the DVR only.')
        await say(p, 'ho gaya', hold=1500); await say(p, 'haan')
        await settle(p); await p.wait_for_timeout(3500)
        await cap(p, 'The issue turns green. Fixed in minutes, by voice.')
        await p.wait_for_timeout(4000)

        await cap(p, 'If the call drops mid-fix, the step is saved.')
        await p.click('[data-event=whatsapp]'); await p.wait_for_timeout(3000)
        await p.click('#answer')
        await say(p, 'haan'); await say(p, 'ho gaya'); await say(p, 'haan')
        await settle(p); await p.wait_for_timeout(2000)
        await p.click('#hangup'); await p.wait_for_timeout(2500)
        await cap(p, 'The next call picks up at step two, not step one.')
        await p.click('#issues .issue button'); await p.wait_for_timeout(1500)
        await p.click('#answer'); await settle(p); await p.wait_for_timeout(2500)
        await p.click('#hangup'); await p.wait_for_timeout(1500)

        # the other two problem types are raised and left for later, so all four are visible on the board
        await p.click('[data-event=phishing]'); await p.wait_for_timeout(2200)
        await p.click('#decline'); await p.wait_for_timeout(1200)
        await p.click('[data-event=router]'); await p.wait_for_timeout(2200)
        await p.click('#decline'); await p.wait_for_timeout(1500)
        await p.evaluate("document.getElementById('demo').open=false"); await p.wait_for_timeout(1000)
        await cap(p, 'Hindi, Tamil and English today. No API keys, one command to start.')
        await p.click('#langs button[data-lang=ta]'); await p.wait_for_timeout(3500)
        await p.click('#langs button[data-lang=en]'); await p.wait_for_timeout(3500)
        await p.wait_for_timeout(2000)
        await ctx.close(); await b.close()
asyncio.run(main()); srv.kill()
