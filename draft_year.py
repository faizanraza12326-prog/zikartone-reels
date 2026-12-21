"""One-time job: draft a year of story-reel scripts with Gemini, from real hadith text only.

    python draft_year.py            # drafts every hadith in assets/year_sources.json not drafted yet

Input  assets/year_sources.json : 333 sahih hadith (Bukhari, Muslim, Nawawi 40, Qudsi 40) with Arabic, English
                                and (when available) Urdu text and the exact reference.
Output assets/year_drafts.json  : one script per hadith + an automatic second check by Gemini.
The drafts are NOT used for posting until they are reviewed (assets/year_stories.json is the reviewed file).
Needs GEMINI_API_KEY. Safe to stop and run again: finished items are kept."""
import json, os, re, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'assets', 'year_sources.json')
OUT = os.path.join(ROOT, 'assets', 'year_drafts.json')
API = 'https://generativelanguage.googleapis.com/v1beta'
KEY = os.environ.get('GEMINI_API_KEY', '')
SCENES = 'desert, mosque, night, storm, fire, rain, light, sea, dark, quran, prayer, makkah, garden, water, city, time, lamp, money, road'

WRITE = """You write scripts for short Islamic story reels (Instagram/TikTok/YouTube Shorts) for a Pakistani audience.
You get ONE authentic hadith. Turn it into a gripping 35-60 second narrated story in Urdu.

STRICT RULES (religious accuracy comes first):
1. Use ONLY what is in the hadith text given. Do not add names, places, numbers, events, reasons, rewards or
   punishments that are not in the text. Do not mix in other hadith or verses. Do not exaggerate.
2. You may add: one hook line at the start (a question or a short striking line drawn from the hadith itself),
   short storyteller links ("Phir kya hua?"), and at the end one practical line and a call to comment/share.
   These added lines must not make any religious claim that is not in the hadith.
3. When the Prophet is named write "Nabi ﷺ" (Roman) and "نبی صلی اللہ علیہ وسلم" (Urdu). Never show or describe his
   face or body. For companions write their names as in the text.
4. Do NOT add your own explanation, tafseer, consequence or moral claim (e.g. "one small deed can decide your
   fate") unless the hadith itself says it. Keep every word of the hadith's meaning exact: units, numbers and
   images exactly as in the text (e.g. dust is "mitti", not "qabr ki mitti"; a fathom/ba' is "baa' (dono baazu
   phailane jitna)", not "do haath").
4b. Do not make a separate dull beat like "X se riwayat hai"; weave the narrator into the story line instead.
    Make the hook beat strong and curious. If the hadith is mainly a rule, keep it exact and simple.
5. Urdu: natural, respectful Pakistani Urdu script (not Hindi words). Roman Urdu: EXACTLY the same sentence (same
   meaning, same names) in the common
   Pakistani Roman spelling (e.g. "Nabi ﷺ ne farmaya", "Allah", "jannat", "namaz").
6. 6 to 10 beats. Beat 1 is the hook. The last beat asks viewers to comment or share. Each beat is 1-2 short sentences.
7. scene for each beat: one of [{scenes}]. Never use people-focused scenes for women.
8. cover: two short ALL CAPS Roman Urdu lines (max 22 characters each) that make people stop scrolling.
9. post: one or two Roman Urdu sentences for the post caption that tease the story WITHOUT repeating the video text.
10. theme: fire (warning), night (mercy, dua, hope), green (good deeds, rewards), dawn (prayer, worship, manners).

Return JSON only:
{{"cover":["...","..."],"theme":"...","post":"...","q":"one Roman Urdu question for the comments","cta":"SHORT ALL CAPS CALL TO ACTION",
 "tags":"#4 #relevant #hashtags #here","beats":[{{"scene":"...","roman":"...","urdu":"...","from":"the exact words of the hadith text this beat is based on, or HOOK/LINK/ENDING"}}]}}

HADITH ({ref}):
Arabic: {ar}
English: {en}
{en2}{ur}"""

CHECK = """You are a careful hadith reviewer. Compare the script with the hadith text.
For EVERY beat say if its religious content is fully supported by the hadith text (paraphrase is fine).
Hooks, links and endings are fine if they add no new religious claim.
Flag: anything added (names, numbers, rewards, punishments, places, reasons), anything changed in meaning,
anything exaggerated, wrong attribution (e.g. saying the Prophet said something a companion said), mistranslation.
Return JSON only: {{"ok": true/false, "problems": [{{"beat": n, "issue": "..."}}]}}

HADITH ({ref}):
Arabic: {ar}
English: {en}

SCRIPT:
{script}"""

NOJSON = set()
def call(model, prompt, tries=4):
    for k in range(tries):
        gc = {'temperature': 0.4} if model in NOJSON else {'temperature': 0.4, 'responseMimeType': 'application/json'}
        body = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': gc}).encode()
        req = urllib.request.Request(f'{API}/models/{model}:generateContent', data=body, method='POST',
                                     headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read().decode())
            txt = ''.join(p.get('text', '') for c in d.get('candidates', []) for p in c.get('content', {}).get('parts', []))
            txt = re.sub(r'^```(json)?|```$', '', txt.strip()).strip()
            if not txt.startswith('{'): txt = txt[txt.find('{'):txt.rfind('}') + 1]
            return json.loads(txt)
        except urllib.error.HTTPError as e:
            full = e.read().decode(); msg = full[:200]; print('HTTP', e.code, model, msg.replace(chr(10), ' ')[:160], flush=True)
            if e.code == 400 and 'JSON mode' in msg and model not in NOJSON:
                NOJSON.add(model); continue
            if e.code == 404: raise RuntimeError('DAILY_QUOTA ' + model)   # model retired: drop it like a spent one
            if e.code in (400, 401, 403): raise
            if e.code == 429 and ('perday' in full.lower().replace('_', '') or 'per day' in full.lower() or 'limit: 0' in full.lower()):
                raise RuntimeError('DAILY_QUOTA ' + model)
            if e.code == 429 and k == tries - 1: raise RuntimeError('DAILY_QUOTA ' + model)  # still blocked after 3 waits: spent for today
            time.sleep((10 if e.code >= 500 else 30) * (k + 1))
            if e.code >= 500 and k >= 1: break   # overloaded: let the caller switch model
        except Exception as e:
            print('error', e, flush=True); time.sleep(10 * (k + 1))
    raise RuntimeError('gemini failed')

def pick_model():
    req = urllib.request.Request(f'{API}/models?pageSize=200', headers={'x-goog-api-key': KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        ms = json.loads(r.read().decode()).get('models', [])
    ok = [m['name'].split('/')[-1] for m in ms if 'generateContent' in m.get('supportedGenerationMethods', [])]
    bad = ('tts', 'image', 'live', 'embed', 'audio', 'lite', 'vision', 'learnlm', 'gemma', 'robotics', 'computer')
    good = [m for m in ok if 'gemini' in m and not any(b in m for b in bad)]
    def ver(m):
        v = re.findall(r'gemini-(\d+(?:\.\d+)?)', m); return float(v[0]) if v else 0
    pref = os.environ.get('DRAFT_MODEL')
    if pref: return pref
    flash = sorted([m for m in good if re.fullmatch(r'gemini-\d+(\.\d+)?-flash', m)], key=ver, reverse=True)
    flash = flash or sorted([m for m in good if 'flash' in m], key=ver, reverse=True)
    pro = sorted([m for m in good if 'pro' in m], key=ver, reverse=True)
    print('models:', ', '.join(ok), flush=True)
    return (pro if os.environ.get('DRAFT_PRO') == '1' else []) or flash or pro or good

def pick_checker(ok_models, writer):
    """The free tier counts requests per model, so the second check uses a different (lite) model when there is one."""
    def ver(m):
        v = re.findall(r'gemini-(\d+(?:\.\d+)?)', m); return float(v[0]) if v else 0
    lite = sorted([m for m in ok_models if re.fullmatch(r'gemini-\d+(\.\d+)?-flash-lite', m)], key=ver, reverse=True)
    return os.environ.get('CHECK_MODEL') or (lite[0] if lite else writer)

def ver(m):
    v = re.findall(r'gemini-(\d+(?:\.\d+)?)', m); return float(v[0]) if v else 0

def model_lists(names):
    """Free quota is counted per model per day, so when one model is spent the next one takes over."""
    bad = ('tts', 'image', 'live', 'embed', 'audio', 'vision', 'learnlm', 'gemma', 'robotics', 'computer', 'native')
    good = [m for m in names if m.startswith('gemini') and not any(b in m for b in bad)]
    flash = sorted([m for m in good if re.fullmatch(r'gemini-\d+(\.\d+)?-flash', m)], key=ver, reverse=True)
    pro = sorted([m for m in good if re.fullmatch(r'gemini-\d+(\.\d+)?-pro', m)], key=ver, reverse=True)
    lite = sorted([m for m in good if re.fullmatch(r'gemini-\d+(\.\d+)?-flash-lite', m)], key=ver, reverse=True)
    extra = [m for m in ('gemini-flash-latest', 'gemini-pro-latest') if m in good]
    writers = [m for m in (os.environ.get('DRAFT_MODEL', '').split(',') + flash + pro + extra) if m and ver(m) >= 2.5 or m in extra]
    checkers = [m for m in (os.environ.get('CHECK_MODEL', '').split(',') + lite + ['gemini-flash-lite-latest'] + flash) if m and (m in good or m in os.environ.get('CHECK_MODEL', ''))]
    dedup = lambda xs: [x for i, x in enumerate(xs) if x and x not in xs[:i]]
    return dedup(writers), dedup(checkers)

def main():
    if not KEY: sys.exit('GEMINI_API_KEY not set')
    src = json.load(open(SRC, encoding='utf8'))
    out = json.load(open(OUT, encoding='utf8')) if os.path.exists(OUT) else {}
    req = urllib.request.Request(f'{API}/models?pageSize=200', headers={'x-goog-api-key': KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        names = [m['name'].split('/')[-1] for m in json.loads(r.read().decode()).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    writers, checkers = model_lists(names)
    print('writers:', writers, '- checkers:', checkers, flush=True)
    if not writers or not checkers: sys.exit('no usable Gemini model')
    limit = int(os.environ.get('DRAFT_LIMIT', '0') or 0); done = 0; t_end = time.time() + float(os.environ.get('DRAFT_MINUTES', '150')) * 60
    for s in src:
        if s['id'] in out and out[s['id']].get('script'): continue
        if limit and done >= limit or time.time() > t_end: break
        p = WRITE.format(scenes=SCENES, ref=s['ref'], ar=s['ar'], en=s['en'],
                         en2=(f"English (Riyad as-Salihin wording): {s['en2']}\n" if s.get('en2') else ''),
                         ur=(f"Urdu translation: {s['ur']}\n" if s.get('ur') else ''))
        sc = ck = None; busy = 0
        while writers and checkers and (sc is None or ck is None):
            model, checker = writers[0], (checkers[0] if checkers[0] != writers[0] or len(checkers) == 1 else checkers[1])
            try:
                if sc is None: sc = call(model, p); time.sleep(4)
                ck = call(checker, CHECK.format(ref=s['ref'], ar=s['ar'], en=s['en'], script=json.dumps(sc, ensure_ascii=False, indent=1)))
            except Exception as e:
                m = str(e)
                if 'DAILY_QUOTA' in m:
                    spent = m.split()[-1]; print(spent, 'is spent for today, switching model', flush=True)
                    writers = [x for x in writers if x != spent]; checkers = [x for x in checkers if x != spent]
                    continue
                busy += 1
                if busy < 4:   # model overloaded (503) or broken answer: try the next model in the list
                    if sc is None: writers = writers[1:] + writers[:1]
                    else: checkers = checkers[1:] + checkers[:1]
                    print('trying another model:', writers[0] if sc is None else checkers[0], flush=True); continue
                print(s['id'], 'failed:', e, flush=True); break
        if not writers or not checkers:
            print('all models spent for today; the next scheduled run continues', flush=True); break
        if sc is None or ck is None: continue
        out[s['id']] = {'model': model, 'checker': checker, 'script': sc, 'check': ck}
        done += 1
        print(f"{s['id']}: {len(sc.get('beats', []))} beats, check ok={ck.get('ok')} ({len(out)}/{len(src)})", flush=True)
        if done % 10 == 0: json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        time.sleep(4)
    json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('drafted', len(out), 'of', len(src), flush=True)

if __name__ == '__main__':
    main()
