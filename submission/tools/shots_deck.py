"""Fresh phone screens (390x844 @2x, light, Kazakh UI) for the pitch deck. Output: build/shots_deck/*.png"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = 'https://izden.vercel.app'
OUT = Path(__file__).resolve().parents[1] / 'build/shots_deck'
OUT.mkdir(parents=True, exist_ok=True)

def shot(p, name, wait=450):
    p.wait_for_timeout(wait); p.screenshot(path=str(OUT / f'{name}.png')); print('shot', name)

def to(p, sel, top=150):
    p.evaluate("([s,t]) => { const e = document.querySelector(s); scrollTo(0, e.getBoundingClientRect().top + scrollY - t); }", [sel, top]); p.wait_for_timeout(250)

def click_center(p, sel):
    bx = p.locator(sel).first.bounding_box(); p.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2); p.wait_for_timeout(350)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, locale='kk-KZ')
    p = c.new_page()
    p.goto(SITE + '/'); p.evaluate("localStorage.clear(); localStorage.setItem('izden.theme','\"light\"')"); p.reload()
    p.evaluate("navigator.serviceWorker.ready"); p.wait_for_timeout(1500)
    p.click('[data-lang="kk"]'); p.wait_for_timeout(500)
    shot(p, 'home')
    p.fill('#onb input[name=name]', 'Айгерім'); p.click('#onb button[type=submit]'); p.wait_for_selector('tr[data-ev="b2:r4"]')
    # 1. evidence picked
    to(p, 'tr[data-ev="b2:r3"]', 210); click_center(p, 'tr[data-ev="b2:r4"]')
    shot(p, 'q1_picked')
    # 2. wrong conclusion: trap
    click_center(p, '#qpanel [data-opt="a"]'); click_center(p, '#check')
    p.evaluate("document.getElementById('qpanel').scrollTop = 0")
    to(p, 'tr[data-ev="b2:r3"]', 210)
    shot(p, 'q1_trap')
    p.evaluate("document.getElementById('qpanel').scrollTop = 170"); shot(p, 'q1_hint')
    # finish q1, go to q2: guessed
    p.evaluate("document.getElementById('show-ev').click()"); p.wait_for_timeout(300)
    p.evaluate("document.querySelector('#qpanel [data-opt=\"b\"]').click()"); p.wait_for_timeout(200)
    p.evaluate("document.getElementById('check').click()"); p.wait_for_timeout(300)
    p.evaluate("document.getElementById('next').click()"); p.wait_for_timeout(500)
    to(p, '[data-ev="b4:s1"]', 160); click_center(p, '[data-ev="b4:s1"]')
    click_center(p, '#qpanel [data-opt="c"]'); click_center(p, '#check')
    p.evaluate("document.getElementById('qpanel').scrollTop = 0")
    shot(p, 'q2_guessed')
    to(p, 'tr[data-ev="b3:r1"]', 160); click_center(p, 'tr[data-ev="b3:r1"]')
    p.evaluate("document.getElementById('qpanel').scrollTop = 0"); shot(p, 'q2_proved')
    # teacher
    p.goto(SITE + '/#/teacher'); p.wait_for_selector('#demo'); p.click('#demo'); p.wait_for_selector('.kpi-guess')
    to(p, '#report h2', 70); shot(p, 'teacher')
    p.evaluate("document.querySelector('a[href^=\"#/trap/\"]').scrollIntoView({block:'center'})"); p.wait_for_timeout(200)
    p.click('a[href^="#/trap/"]'); p.wait_for_timeout(600); shot(p, 'tomorrow')
    b.close()
