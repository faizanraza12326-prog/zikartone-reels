"""Make today's second Zikartone reel: a short hadith / Qur'an reminder with an Urdu voiceover.

    python make_story.py                    # today's story reel (Pakistan date)
    python make_story.py --date 2026-12-12
    python make_story.py --id arsh-7        # one story by id (for previews)

Writes out/<date>-story.mp4, .txt (caption) and .json (title etc.). The voice is Gemini text-to-speech
(gemini_tts.py, a human-sounding Urdu narrator with a mood for every line) when the GEMINI_API_KEY secret is set,
otherwise Microsoft's free Urdu neural voice (edge-tts). Both need internet (they work on GitHub Actions).
If no voice can be made the script stops, so a reel without voice is never posted.
Set STORY_SILENT=1 to make a preview without voice (timings are estimated)."""
import argparse, asyncio, datetime, json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import audio, stories
from make_reel import SITE, CHROME, pk_today

FPS = 30                                      # 30 real frames a second: smooth motion, no judder
START = datetime.date(2026, 12, 12)          # first story reel
VOICE = os.environ.get('STORY_VOICE', 'ur-PK-AsadNeural')
RATE = os.environ.get('STORY_RATE', '-4%')
ICON = {'fire': '🔥', 'night': '🌙', 'green': '📿', 'dawn': '🕌'}
TAGS = '#zikartone #islamicreels #hadith #islamicreminder #deen #muslim'

def story_for(d):
    n = (d - START).days
    if n < 0: return None, 0
    return stories.S[n % len(stories.S)], n + 1

def tts(text, path):
    import edge_tts
    async def go():
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
    for k in range(3):
        try:
            asyncio.run(go())
            if os.path.getsize(path) > 1000: return
        except Exception as e:
            print('voice attempt', k + 1, 'failed:', e, flush=True)
    raise RuntimeError('Urdu voice could not be made')

def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
    return float(out.strip())

def to_wav(mp3, wav):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ac', '1', '-ar', str(audio.SR), wav], check=True)
    import wave
    with wave.open(wav) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768

# lead-in / tail (seconds) for each kind of segment
LEAD = {'hook': .55, 'intro': .35, 'point': .55, 'end': .3}
TAIL = {'hook': .45, 'intro': .5, 'point': .5, 'end': 2.6}
MINS = {'hook': 3.0, 'intro': 4.0, 'point': 2.8, 'end': 5.0}

def voice_lines(s):
    return [('hook', s['hook_u']), ('intro', s['intro'][1])] + [('point', p[2]) for p in s['points']] + [('end', s['end'][1])]

# how each line should feel: the story's theme sets the mood, a few words in a point can change it
MOOD = {
    'fire': {'hook': 'Tense, low and gripping, like the cold open of a suspense documentary. Slow and weighty.',
             'intro': 'Serious and grave, slowly building tension.',
             'point': 'Serious and heavy, every warning lands with weight. Slightly slower.',
             'end': 'Softer now and caring, a sincere call to repent, ending with hope.'},
    'night': {'hook': 'Hushed and moving, full of wonder, almost a whisper at first.',
              'intro': 'Gentle and heartfelt storytelling.',
              'point': 'Soft, warm and tender, full of mercy.',
              'end': 'Warm and hopeful, with a slight smile in the voice.'},
    'green': {'hook': 'Bright, curious and inviting, like sharing exciting good news with a friend.',
              'intro': 'Friendly and upbeat.',
              'point': 'Friendly, warm and encouraging.',
              'end': 'Cheerful and motivating, smiling.'},
    'dawn': {'hook': 'Calm but striking, with awe in the voice.',
             'intro': 'Calm, reverent and clear.',
             'point': 'Steady, reverent and encouraging.',
             'end': 'Peaceful, warm and gentle.'},
}
TENSE = ('azaab', 'azab', 'jahannam', 'aag', 'qabr', 'gunah', 'zina', 'sood', 'jhoot', 'halaak', 'saza', 'dard', 'khatra')
HAPPY = ('jannat', 'maghfirat', 'rahmat', 'khushi', 'inaam', 'ajar', 'ajr', 'muskura', 'barkat', 'sadqa', 'nijaat')

def moods(s):
    out = []
    roman = [s['hook'] and ' '.join(s['hook']), s['intro'][0]] + [p[1] for p in s['points']] + [s['end'][0]]
    for (kind, _), r in zip(voice_lines(s), roman):
        st = MOOD.get(s['theme'], MOOD['dawn'])[kind]
        low = (r or '').lower()
        if kind == 'point' and any(w in low for w in TENSE) and s['theme'] != 'fire':
            st = 'Serious and heavy, this line is a warning. Slower, lower voice.'
        elif kind == 'point' and any(w in low for w in HAPPY) and s['theme'] == 'fire':
            st = 'Relieved and warm, this line is good news.'
        out.append(st)
    return out

def speakable(t):
    return t.replace('ﷺ', ' صلی اللہ علیہ وسلم ').replace('  ', ' ').strip()

def gemini_voice(s):
    import gemini_tts
    items = [(speakable(t), st) for (_, t), st in zip(voice_lines(s), moods(s))]
    out = []
    for x, sr in gemini_tts.lines(items):
        if sr != audio.SR:
            x = np.interp(np.arange(int(len(x) * audio.SR / sr)) * sr / audio.SR, np.arange(len(x)), x).astype(np.float32)
        out.append(x)
    return out

def build_voice(s, work):
    import sfx
    silent = os.environ.get('STORY_SILENT') == '1'
    segs = []; talks = []
    gv = None
    if not silent and os.environ.get('GEMINI_API_KEY'):
        try: gv = gemini_voice(s)
        except Exception as e: print('Gemini voice not available, using the Microsoft voice:', e, flush=True)
    for i, (kind, text) in enumerate(voice_lines(s)):
        if silent:
            v, n = None, max(1.2, len(text) * 0.075)
        elif gv:
            v = gv[i]; n = len(v) / audio.SR
        else:
            mp3 = os.path.join(work, f'v{i}.mp3'); tts(text, mp3)
            v = to_wav(mp3, mp3[:-4] + '.wav'); n = len(v) / audio.SR
        segs.append((kind, v, max(MINS[kind], LEAD[kind] + n + TAIL[kind])))
        talks.append(round(n, 3))
    total = sum(d for _, _, d in segs)
    voice = np.zeros(int((total + 1) * audio.SR), np.float32)
    fx = np.zeros_like(voice)
    def add(buf, at, x, gain):
        st = max(0, int(at * audio.SR)); buf[st:st + len(x)] += x[:len(buf) - st] * gain
    # like cinematic story reels: a deep drone under everything, one boom at the start, soft whooshes between scenes
    add(fx, 0, sfx.ambience(total, s['theme']), .26)     # quieter background bed
    t = 0
    for kind, v, d in segs:
        if kind == 'hook':
            add(fx, 0, sfx.boom(3.0, 70, 28), .8); add(fx, .02, sfx.whoosh(.8), .25)
        elif kind == 'intro':
            add(fx, t - .3, sfx.whoosh(.6), .22)
        elif kind == 'point':
            add(fx, t - .35, sfx.whoosh(.55), .22); add(fx, t, sfx.hit(1.6) * .5, .35)
        else:
            add(fx, t - .3, sfx.whoosh(.8), .25); add(fx, t + .2, sfx.boom(3.2, 60, 26), .45)
        if v is not None: add(voice, t + LEAD[kind], v, 1.0)
        t += d
    # duck the effects a little while the voice speaks
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode='same')
    duck = 1 - .5 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    voice = voice / (np.abs(voice).max() + 1e-9) if np.abs(voice).max() > 0 else voice
    buf = voice * .9 + fx / (np.abs(fx).max() + 1e-9) * .36 * duck
    buf /= (np.abs(buf).max() + 1e-9); buf *= .9
    raw, wav = os.path.join(work, 'mix.raw.wav'), os.path.join(work, 'mix.wav')
    import wave
    with wave.open(raw, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(audio.SR); w.writeframes((buf * 32000).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '48000', wav], check=True)
    return [d for _, _, d in segs], talks, wav

def render(s, out_mp4):
    from playwright.sync_api import sync_playwright
    work = os.path.join(ROOT, 'out', '_story'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    durs, talks, wav = build_voice(s, work)
    data = {'theme': s['theme'], 'hook': s['hook'], 'badge': s['badge'], 'icon': s.get('icon', ICON[s['theme']]),
            'intro': s['intro'][0], 'points': [[p[0], p[1]] for p in s['points']], 'end': s['end'][0],
            'cta': s['cta'], 'source': s['source'], 'site': SITE, 'durs': durs, 'talks': talks, 'short': s.get('short', s['hook'][0])}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None, args=['--no-sandbox', '--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.add_init_script('window.STORY = ' + json.dumps(data, ensure_ascii=False))
        pg.goto('file://' + os.path.join(ROOT, 'assets', 'story.html'))
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
        total = pg.evaluate('window.TOTAL')
        for i in range(int(total * FPS)):
            pg.evaluate(f'render({i / FPS})')
            pg.screenshot(path=os.path.join(work, f'{i:05d}.jpg'), type='jpeg', quality=88)
        b.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(work, '%05d.jpg'), '-i', wav,
                    '-vf', 'format=yuv420p', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', '-use_editlist', '0', out_mp4], check=True)
    shutil.rmtree(work, ignore_errors=True)
    return sum(durs)

def caption(s):
    hook = ' '.join(w.capitalize() if w.isupper() else w for w in ' '.join(s['hook']).split())
    pts = '\n'.join(f"{i + 1}. {p[1]}" for i, p in enumerate(s['points']))
    return (f"{hook} {ICON[s['theme']]}\n\n{s['intro'][0]}\n\n{pts}\n\n{s['end'][0]}\n\n"
            f"👇 {s['q']}\n🔁 Kisi apne ko bhejo. Neki ka raasta dikhana bhi neki hai.\n\n📚 {s['source']}\n\n"
            f"Qur'an Urdu tarjume ke saath, Hadith aur Duas: {SITE}\n\n" + ' '.join(dict.fromkeys((s['tags'] + ' ' + TAGS).split())))

def title(s):
    hook = ' '.join(w.capitalize() if w.isupper() else w for w in ' '.join(s['hook']).split())
    return f"{hook} | {s['badge'].title()} #Shorts"[:100]

def make(date_str=None, sid=None):
    if sid:
        s = next(x for x in stories.S if x['id'] == sid); no = stories.S.index(s) + 1; date_str = date_str or pk_today().isoformat()
    else:
        s, no = story_for(datetime.date.fromisoformat(date_str))
        if not s:
            print('No story reel before', START); return None
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    base = os.path.join(ROOT, 'out', f'{date_str}-story')
    secs = render(s, base + '.mp4')
    cap = caption(s)
    open(base + '.txt', 'w', encoding='utf8').write(cap)
    json.dump({'date': f'{date_str}-story', 'no': no, 'kind': 'story', 'id': s['id'], 'title': title(s), 'caption': cap},
              open(base + '.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('made', base + '.mp4', f'{secs:.1f}s')
    return base

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--date'); ap.add_argument('--id')
    a = ap.parse_args()
    base = make(a.date or (None if a.id else pk_today().isoformat()), a.id)
    if base and os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write(f'base={base}\n')
