"""One-time job: make a library of illustrated (animated-style) background scenes for the story reels with Gemini.

    python gen_scenes.py                 # every scene not made yet
    SCENES_LIMIT=6 python gen_scenes.py  # only a few (quota test)

Output: assets/scenes/pending/<tag>_<nn>.jpg (1080x1920). Nothing is used in a reel until it is checked by hand
and listed in assets/scenes.txt (the approved list). Rules for every image: no people or faces at all, no women,
no living beings' faces, no text, letters or calligraphy, no watermark, nothing un-Islamic (no crosses, idols,
statues, music instruments). Qur'an and Makkah scenes are NOT made here (AI draws wrong Arabic text): those keep
the stock clips. Needs GEMINI_API_KEY. Safe to run again: finished images are kept."""
import base64, io, json, os, re, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(ROOT, 'assets', 'scenes', 'pending')
API = 'https://generativelanguage.googleapis.com/v1beta'
KEY = os.environ.get('GEMINI_API_KEY', '')

STYLE = ("Vertical 9:16 background art for an animated Islamic story film. Stylized hand-painted 2.5D animation "
         "background, soft volumetric light, gentle depth haze, rich but calm colours, cinematic composition with "
         "empty space in the middle and lower third for subtitles. Strictly: no people, no human figures, no "
         "silhouettes, no faces, no hands, no animals' faces close up, no text, no letters, no Arabic or any "
         "calligraphy, no signs, no numbers, no logos, no watermark, no crosses, no statues, no musical instruments.")

# tag -> subjects. Each subject is made in two lights, so 3 subjects = 6 images per tag.
SUBJECTS = {
    'desert': ['endless rolling sand dunes with wind blowing fine sand off the crests',
               'a lonely desert path between rocky hills, a few palm trees far away',
               'an old caravan camp in the desert with tents and a small fire, nobody there'],
    'mosque': ['a white mosque with a dome and two minarets seen across a quiet courtyard',
               'inside an old mosque: rows of arches, carpet with simple patterns, hanging lanterns',
               'a small village mosque of mud brick with a short minaret under palm trees'],
    'night': ['a crescent moon over a sleeping old town with flat roofs, many stars',
              'a starry night sky above dark desert hills, the milky way glowing',
              'an open window at night looking at the moon, a small oil lamp on the sill'],
    'storm': ['dark storm clouds rolling over a plain with lightning far away',
              'a huge dust storm approaching across the desert',
              'rough grey sea under storm clouds with heavy waves'],
    'fire': ['a large fire burning in the dark with sparks rising into black smoke',
             'glowing embers and flames close up, deep red and orange',
             'a burning field at night under a red sky'],
    'rain': ['gentle rain falling on green palm gardens, puddles reflecting the sky',
             'rain clouds over dry cracked land, the first drops falling',
             'rain on an old stone courtyard with a small water channel'],
    'light': ['rays of golden light breaking through clouds over a valley',
              'soft light pouring through tall arched windows into an empty hall',
              'a bright dawn light rising behind mountains, mist in the valley'],
    'sea': ['a calm endless sea at sunset with gentle waves',
            'a wooden sailing boat alone on a wide sea, seen from far',
            'deep blue ocean water from just above the surface, light rays below'],
    'dark': ['a dark empty cave opening, a thin beam of light at the entrance',
             'a dark forest of bare trees in fog at night',
             'a deep dark well seen from above, faint light at the bottom'],
    'prayer': ['a single prayer mat facing a mihrab niche in a quiet mosque, morning light',
               'rows of empty prayer mats in a mosque hall, soft lamps',
               'a prayer mat on a rooftop at dawn, the sky turning orange'],
    'garden': ['a lush paradise-like garden with rivers, fruit trees and flowers',
               'a green orchard of date palms with a small stream',
               'a courtyard garden with a fountain, roses and orange trees'],
    'water': ['a clear spring of water flowing over smooth stones',
              'a quiet oasis pool surrounded by palm trees',
              'a clay water jug and cup beside a well, morning light'],
    'city': ['an old walled Arabian city of mud-brick houses at sunset, no people',
             'a narrow empty market street of an old town with closed wooden stalls',
             'a modern city skyline at night with many lights'],
    'time': ['an hourglass with falling sand on a wooden table, soft light',
             'the sun moving across the sky over a desert, long shadows',
             'autumn leaves falling from a tree, the sky changing from day to evening'],
    'lamp': ['an old brass oil lamp glowing on a dark wooden shelf',
             'many hanging glass lanterns glowing in a dark arched corridor',
             'a single candle-like oil lamp in a dark room, warm glow'],
    'money': ['a small leather pouch with plain unmarked gold coins spilling out, no symbols on the coins',
              'a wooden chest of plain unmarked gold and silver coins in dim light',
              'plain unmarked coins on an old wooden table next to a simple scale'],
    'road': ['a long empty road through hills toward the horizon at sunrise',
             'a stony path splitting in two directions in a valley',
             'an old caravan trail winding through mountains'],
}
LIGHTS = ['warm golden-hour light', 'cool blue night or pre-dawn light']

def items():
    out = []
    for tag, subs in SUBJECTS.items():
        n = 0
        for s in subs:
            for l in LIGHTS:
                n += 1; out.append((f'{tag}_{n:02d}', tag, f'{s}, {l}.'))
    return out

def models():
    req = urllib.request.Request(f'{API}/models?pageSize=200', headers={'x-goog-api-key': KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        ms = [m['name'].split('/')[-1] for m in json.loads(r.read().decode()).get('models', [])
              if 'generateContent' in m.get('supportedGenerationMethods', [])]
    pref = [m for m in os.environ.get('SCENE_MODELS', '').split(',') if m]
    img = [m for m in ms if 'image' in m and 'lite' not in m] + [m for m in ms if 'nano-banana' in m]
    def ver(m):
        v = re.findall(r'(\d+(?:\.\d+)?)', m); return float(v[0]) if v else 0
    img = sorted(dict.fromkeys(img), key=lambda m: (('preview' in m), -ver(m)))
    print('image models:', img, flush=True)
    return pref + [m for m in img if m not in pref]

def make(model, prompt):
    body = {'contents': [{'role': 'user', 'parts': [{'text': STYLE + '\nScene: ' + prompt}]}],
            'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': '9:16'}}}
    req = urllib.request.Request(f'{API}/models/{model}:generateContent', data=json.dumps(body).encode(), method='POST',
                                 headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=240) as r:
        d = json.loads(r.read().decode())
    for c in d.get('candidates', []):
        for p in c.get('content', {}).get('parts', []):
            if p.get('inlineData', {}).get('data'):
                return base64.b64decode(p['inlineData']['data'])
    raise RuntimeError('no image in answer: ' + json.dumps(d)[:300])

def save(raw, path):
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    W, H = 1080, 1920
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im.crop((x, y, x + W, y + H)).save(path, quality=86)

def main():
    if not KEY: sys.exit('GEMINI_API_KEY not set')
    os.makedirs(OUTDIR, exist_ok=True)
    ms = models(); limit = int(os.environ.get('SCENES_LIMIT', '0') or 0); done = 0
    log = os.path.join(ROOT, 'assets', 'scenes', 'made.json')
    made = json.load(open(log)) if os.path.exists(log) else {}
    for sid, tag, prompt in items():
        if os.path.exists(os.path.join(OUTDIR, sid + '.jpg')) or sid in made: continue
        if limit and done >= limit: break
        tries = 0
        while ms and tries < 4:
            tries += 1
            try:
                raw = make(ms[0], prompt); save(raw, os.path.join(OUTDIR, sid + '.jpg'))
                made[sid] = {'model': ms[0], 'prompt': prompt}; done += 1
                print(sid, 'made with', ms[0], flush=True); time.sleep(6); break
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:400].replace('\n', ' ')
                print('HTTP', e.code, ms[0], msg[:200], flush=True)
                if e.code in (429, 403, 404, 400):   # no or spent quota on this model, or not allowed: next model
                    if e.code == 429 and 'PerMinute' in msg and 'PerDay' not in msg: time.sleep(65); continue
                    ms.pop(0); continue
                time.sleep(20)
            except Exception as e:   # e.g. the model answered without an image (safety block): skip this scene
                print(sid, 'failed on', ms[0], str(e)[:200], flush=True); break
        if not ms:
            print('no image model left today; run again tomorrow', flush=True); break
    json.dump(made, open(log, 'w'), indent=1)
    print('made', done, 'this run;', len(made), 'of', len(items()), 'in total', flush=True)

if __name__ == '__main__':
    main()
