# BizGuard Voice

Voice-first security guard for small Indian businesses (clinics, shops, small factories, CA offices).
BizGuard spots a problem, calls the owner in Hindi, Tamil or English, and talks them through the fix one step at a time. The owner only says "ho gaya". New passwords are typed on the device and never spoken, stored or shown.

Built for the Scaler x Wispr Flow "India Runs on Voice" hackathon. Theme: Livelihoods and small business.

## Run it (one command, no API keys)

    docker compose up

Open http://localhost:8080 in Chrome (speech recognition needs Chrome or Edge). No Docker? Serve the `public` folder with any static server.

## Try it

1. Open the Demo panel and press a detection event (CCTV default password, WhatsApp on unknown device, fake GST email, router default password).
2. Press Answer. BizGuard says the family code word first, then the alert, then the steps.
3. Reply by voice, or by button, or by typing. Say "ho gaya", "phir se", "dheere", "samajh nahi aaya", "phas gaya", or "Tamil" / "English" to switch language.
4. Press "Drop the call now" mid-fix, then start the fix again: it resumes at the same step.

## What happens when things go wrong

| Situation | Behaviour |
|---|---|
| Unclear or low confidence speech (below 0.6) | Asks again, then suggests moving closer, then shows buttons |
| Silence | "Are you there?" after 8 s, pauses the fix after 20 more seconds |
| Owner speaks a password, PIN or OTP | Stops them, shows only dots, stores nothing |
| Call drops | Step is saved, next call resumes there |
| "Done" said too early | Asks "Is it really done?" before moving on |
| Stuck twice | Simulated WhatsApp picture guide and a human helper is flagged |
| Hinglish or Tanglish answers | Matched by meaning across languages |

## Files

- `public/index.html`, `style.css`: UI (home, incoming call, call card)
- `public/i18n.js`: all spoken text, fix scripts and intent words in three languages
- `public/app.js`: voice loop, intent matching, fix state machine, setup, Monday report, storage
- `docker-compose.yml`: nginx serving `public`

## How it was built

Built with Claude. Every prompt was dictated with Wispr Flow, which cleaned up and refined the spoken prompt before it went to Claude.

## Honest limits of this prototype

Detection is simulated through the Demo panel. The phone call is a browser call card, not a real phone call. Browser speech quality for Hindi and Tamil depends on the device's voices. Data is kept in the browser only.
