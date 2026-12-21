"""Story reels v2 (14 Dec 2026): a narrated Islamic story over real stock footage, like the big story pages.

    python make_story2.py                     # today's story reel (Pakistan date)
    python make_story2.py --date 2026-12-15
    python make_story2.py --id khwab-4        # one story by id (for previews)

How it works
  1. Script: stories2.py (hook first, then the story, then a question). Same 32 stories and order as v1.
  2. Voice: Gemini TTS, the whole narration in ONE request, a mood for every line (gemini_tts.whole).
     Fallback: Microsoft's free Urdu voice line by line (edge-tts).
  3. Timing: speech recognition (faster-whisper) finds when every word is spoken. The script is lined up
     with what was heard, so the captions and the scene cuts follow the real voice. Fallback: the quiet
     parts of the audio (pauses) are skipped and the words are spread over the spoken parts.
  4. Video (v3, 21 Dec 2026, STORY_STYLE=anim, the default): every line gets its own code-drawn animated scene
     (scenes2d.py: parallax layers, stars, lanterns, flames, rain, waves; no people, no text).
     STORY_STYLE=stock uses the old stock clips: every line gets its own stock clip (assets/clips.txt, Pexels, checked by hand: no women, no
     music, no text or watermark), slow pan, darker cinematic grade, a dip to black at each cut.
  5. On top (ASS subtitles, libass): the hook in big letters, karaoke captions in Roman Urdu (the word
     being spoken lights up), the source, and an end card.
  6. Sound: only the voice (owner, 21 Dec 2026: no background noise). STORY_SFX=1 brings back the old ambience.
Writes out/<date>-story.mp4, .txt (post caption) and .json (title etc.), like make_story.py."""
import argparse, datetime, difflib, hashlib, json, os, random, re, shutil, subprocess, sys, time, urllib.request, wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import sfx, stories, stories2
STYLE = os.environ.get('STORY_STYLE', 'anim')
from make_reel import SITE, pk_today

W, H, FPS = 1080, 1920, 30
SR = sfx.SR
START = datetime.date(2026, 12, 12)
LEAD = .35                                     # silence before the first word
TAIL = 2.4                                     # end card after the last word
CLIPS_URL = 'https://videos.pexels.com/video-files/'
CACHE = os.environ.get('STORY_CLIP_CACHE', os.path.join(ROOT, '.clips'))
TAGS = '#zikartone #islamicreels #hadith #islamicreminder #deen #muslim #islamicstory'
ICON = {'fire': '🔥', 'night': '🌙', 'green': '📿', 'dawn': '🕌'}

# ---------- script ----------

def year_bank():
    """Reviewed year stories (assets/year_stories.json): every item checked against its hadith text."""
    p = os.path.join(ROOT, 'assets', 'year_stories.json')
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else []

def from_v1(s1):
    raw = stories2.RAW[s1['id']]
    return dict(id=s1['id'], theme=s1['theme'], source=s1['source'], badge=s1['badge'], cta=s1['cta'], q=s1['q'],
                tags=s1['tags'], cover=raw['cover'], post=raw['post'], beats=stories2.beats(s1['id']))

def from_year(y):
    return dict(id=y['id'], theme=y['theme'], source=y['ref'], badge=y['badge'], cta=y['cta'], q=y['q'], tags=y['tags'],
                cover=y['cover'], post=y['post'], beats=[tuple(b) for b in y['beats']])

def all_stories():
    """Day 1-32: the 32 first stories, then the reviewed year stories. 365 days in all, then it starts again."""
    return [from_v1(x) for x in stories.S] + [from_year(y) for y in year_bank()]

def story_for(d):
    n = (d - START).days
    if n < 0: return None, 0
    S = all_stories()
    return S[n % len(S)], n + 1

MOOD = {
    'fire': ('Tense, low and gripping, like the cold open of a suspense documentary. Slow and weighty.',
             'Serious and heavy, a grave story being told. Every warning lands with weight.',
             'Softer now and caring, a sincere call to come back to Allah, ending with hope.'),
    'night': ('Hushed and moving, full of wonder, drawing the listener in.',
              'Gentle, warm and heartfelt storytelling, full of mercy.',
              'Warm and hopeful, with a slight smile in the voice.'),
    'green': ('Curious and inviting, like sharing surprising good news with a friend.',
              'Friendly, warm and encouraging storytelling.',
              'Cheerful and motivating, smiling.'),
    'dawn': ('Calm but striking, with awe in the voice.',
             'Calm, reverent and clear storytelling.',
             'Peaceful, warm and gentle.'),
}
TENSE = ('azaab', 'aag', 'qabr', 'gunah', 'zina', 'sood', 'jhoot', 'shaitan', 'dajjal', 'fitna', 'maut', 'kufr', 'shirk', 'bohtan', 'ghussa')
HAPPY = ('jannat', 'rehmat', 'maaf', 'khazana', 'nekiyan', 'sawab', 'hifazat', 'salamati', 'muskura', 'sadqa')
BASE_STYLE = ('Speak in natural, fluent Pakistani Urdu with correct Urdu pronunciation (not Hindi, not Arabic-style), '
              'like a professional Urdu storyteller recording an Islamic story reel in a studio. Human pacing with natural '
              'breaths and short pauses between sentences. Never rush. ')

def moods(s, beats):
    hook, mid, end = MOOD.get(s['theme'], MOOD['dawn'])
    out = []
    for i, (_, roman, _) in enumerate(beats):
        low = roman.lower()
        if i == 0: st = hook
        elif i == len(beats) - 1: st = end
        elif any(w in low for w in TENSE) and s['theme'] != 'fire': st = 'Serious and heavy, this line is a warning. Slower, lower voice.'
        elif any(w in low for w in HAPPY) and s['theme'] == 'fire': st = 'Relieved and warm, this line is good news.'
        else: st = mid
        out.append(st)
    return out

def speakable(t):
    return t.replace('ﷺ', ' صلی اللہ علیہ وسلم ').replace('  ', ' ').strip()

# ---------- voice ----------

def to_mono(path, sr=SR):
    raw = path + '.raw'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', raw], check=True)
    x = np.fromfile(raw, '<i2').astype(np.float32) / 32768; os.remove(raw); return x

def save_wav(path, x, sr):
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes())

def resample(x, sr_from, sr_to):
    if sr_from == sr_to: return x.astype(np.float32)
    n = int(len(x) * sr_to / sr_from)
    return np.interp(np.arange(n) * sr_from / sr_to, np.arange(len(x)), x).astype(np.float32)

def voice(s, beats, work):
    """Returns (voice at SR, known beat spans or None, label)."""
    items = [(speakable(u), BASE_STYLE + st) for (_, _, u), st in zip(beats, moods(s, beats))]
    if os.environ.get('GEMINI_API_KEY') and os.environ.get('STORY_SILENT') != '1':
        try:
            import gemini_tts
            x, sr = gemini_tts.whole(items)
            return resample(x, sr, SR), None, 'gemini'
        except Exception as e:
            print('Gemini voice not available, using the Microsoft voice:', e, flush=True)
    if os.environ.get('STORY_SILENT') == '1':
        # preview without voice: quiet bursts as long as the words would take
        parts, spans, t = [], [], 0.0
        for _, _, u in beats:
            n = int(SR * max(1.2, len(u) * .075)); y = np.zeros(n, np.float32)
            for k in range(0, n, int(SR * .3)): y[k:k + int(SR * .2)] = .05 * np.sin(np.arange(min(int(SR * .2), n - k)) * .05)
            parts += [y, np.zeros(int(SR * .3), np.float32)]; spans.append((t, t + n / SR)); t += n / SR + .3
        return np.concatenate(parts), spans, 'silent'
    from make_story import tts
    parts, spans, t = [], [], 0.0
    for i, (_, _, u) in enumerate(beats):
        mp3 = os.path.join(work, f'v{i}.mp3'); tts(speakable(u), mp3)
        y = to_mono(mp3); a = np.abs(y); idx = np.where(a > .01)[0]
        if len(idx): y = y[max(0, idx[0] - 600):idx[-1] + 2000]
        parts += [y, np.zeros(int(SR * .32), np.float32)]; spans.append((t, t + len(y) / SR)); t += len(y) / SR + .32
    return np.concatenate(parts), spans, 'edge'

# ---------- timing ----------

AR_MARKS = re.compile('[ً-ٰٟۖ-ۭ]')
def norm_ur(w):
    w = AR_MARKS.sub('', w)
    w = w.replace('ي', 'ی').replace('ى', 'ی').replace('ك', 'ک').replace('ه', 'ہ').replace('ة', 'ہ').replace('ۃ', 'ہ').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    return re.sub(r'[^\w]', '', w)

def whisper_words(x, work, prompt):
    """[(word, start, end)] from faster-whisper, or None."""
    try:
        from faster_whisper import WhisperModel
    except Exception as e:
        print('speech recognition not installed:', e, flush=True); return None
    try:
        p16 = os.path.join(work, 'v16.wav'); save_wav(p16, resample(x, SR, 16000), 16000)
        name = os.environ.get('STORY_WHISPER', 'small')
        t0 = time.time()
        m = WhisperModel(name, device='cpu', compute_type='int8', download_root=os.environ.get('STORY_WHISPER_DIR'))
        segs, _ = m.transcribe(p16, language='ur', word_timestamps=True, beam_size=1, vad_filter=False,
                               condition_on_previous_text=False, initial_prompt=prompt[:400])
        out = [(w.word.strip(), w.start, w.end) for sg in segs for w in (sg.words or []) if w.word.strip()]
        print(f'speech recognition ({name}): {len(out)} words in {time.time() - t0:.0f}s', flush=True)
        return out or None
    except Exception as e:
        print('speech recognition failed:', e, flush=True); return None

def align(script_words, heard):
    """Start/end time of every script word, from the recognised words (character-level match)."""
    A, aw = [], []
    for i, w in enumerate(script_words):
        for ch in norm_ur(w): A.append(ch); aw.append(i)
    B, bt = [], []
    for w, s0, e0 in heard:
        n = norm_ur(w)
        for j, ch in enumerate(n):
            B.append(ch); bt.append(s0 + (e0 - s0) * (j + .5) / max(1, len(n)))
    sm = difflib.SequenceMatcher(None, ''.join(A), ''.join(B), autojunk=False)
    times = [[] for _ in script_words]; matched = 0
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): times[aw[a + k]].append(bt[b + k]); matched += 1
    q = matched / max(1, len(A))
    st = np.array([min(t) if t else np.nan for t in times]); en = np.array([max(t) if t else np.nan for t in times])
    return st, en, q

def voiced_map(x, script_words, t0=0.0, t1=None):
    """Fallback timing: spread the words (by letters) over the parts of the audio where someone speaks."""
    t1 = len(x) / SR if t1 is None else t1
    seg = x[int(t0 * SR):int(t1 * SR)]
    hop = int(SR * .02); fr = max(1, len(seg) // hop)
    e = np.array([np.sqrt(np.mean(seg[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(fr)])
    on = e > max(.004, np.percentile(e, 70) * .15)
    cum = np.cumsum(on) / max(1, on.sum())
    tl = t0 + np.arange(fr) * .02
    L = np.array([len(norm_ur(w)) + 1 for w in script_words], float); c = np.concatenate([[0], np.cumsum(L)]) / L.sum()
    st = np.interp(c[:-1], cum, tl); en = np.interp(c[1:], cum, tl)
    return st, en

def fill(st, en, total):
    """Fill words that were not heard by interpolation and keep the order."""
    idx = np.arange(len(st)); ok = ~np.isnan(st)
    if ok.sum() == 0: return None
    st = np.interp(idx, idx[ok], st[ok]); ok2 = ~np.isnan(en)
    en = np.interp(idx, idx[ok2], en[ok2]) if ok2.any() else st + .3
    st = np.maximum.accumulate(st); en = np.maximum(en, st + .08)
    return np.clip(st, 0, total), np.clip(en, 0, total)

def timing(x, beats, spans, work):
    """For each beat: list of (roman_word, start, end) and the beat start time (voice time, before LEAD)."""
    uw = [w for _, _, u in beats for w in speakable(u).split()]
    owner = [i for i, (_, _, u) in enumerate(beats) for _ in speakable(u).split()]
    total = len(x) / SR
    st = en = None; how = ''
    if spans is None:
        heard = whisper_words(x, work, ' '.join(speakable(u) for _, _, u in beats))
        if heard:
            st, en, q = align(uw, heard)
            print(f'script matched to the voice: {q:.0%} of letters', flush=True)
            if q >= .45:
                r = fill(st, en, total)
                if r: st, en = r; how = f'speech recognition ({q:.0%})'
            else: st = en = None
        if st is None:
            st, en = voiced_map(x, uw); how = 'pauses in the audio'
    else:
        st, en = np.zeros(len(uw)), np.zeros(len(uw))
        for b, (a0, a1) in enumerate(spans):
            ids = [i for i, o in enumerate(owner) if o == b]
            s2, e2 = voiced_map(x, [uw[i] for i in ids], a0, a1)
            st[ids], en[ids] = s2, e2
        how = 'line by line voice'
    print('caption timing from', how, flush=True)
    out, starts = [], []
    for b, (_, roman, u) in enumerate(beats):
        ids = [i for i, o in enumerate(owner) if o == b]
        bs, be = st[ids[0]], en[ids[-1]]
        starts.append(bs)
        # urdu timeline for this beat: letter fraction -> time
        L = np.array([len(norm_ur(uw[i])) + 1 for i in ids], float); cu = np.concatenate([[0], np.cumsum(L)]) / L.sum()
        tu = np.concatenate([[st[i] for i in ids], [be]])
        rw = roman.split()
        Lr = np.array([len(re.sub(r'\W', '', w)) + 1 for w in rw], float); cr = np.concatenate([[0], np.cumsum(Lr)]) / Lr.sum()
        out.append([(w, float(np.interp(cr[k], cu, tu)), float(np.interp(cr[k + 1], cu, tu))) for k, w in enumerate(rw)])
    return out, starts

# ---------- clips ----------

def load_clips():
    by = {}
    for l in open(os.path.join(ROOT, 'assets', 'clips.txt'), encoding='utf8'):
        if not l.strip() or l.startswith('#'): continue
        tag, cid, secs, f = l.split()
        by.setdefault(tag, []).append((cid, float(secs), f))
    return by

_FAILS = [0]
def get_clip(f):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f.replace('/', '_'))
    if os.path.exists(p) and os.path.getsize(p) > 50000: return p
    if _FAILS[0] >= 6: return None          # the clip site is down: stop trying, the reel falls back quickly
    for k in range(3):
        try:
            req = urllib.request.Request(CLIPS_URL + f, headers={'User-Agent': 'Mozilla/5.0 (zikartone-reels)'})
            with urllib.request.urlopen(req, timeout=120) as r, open(p + '.part', 'wb') as o: shutil.copyfileobj(r, o)
            os.replace(p + '.part', p); _FAILS[0] = 0; return p
        except Exception as e:
            print('clip download failed', f, e, flush=True); time.sleep(3 * (k + 1))
    _FAILS[0] += 1
    return None

def pick_clips(s, beats, day=''):
    # seeded by story AND date: when a story comes round again next year it gets other clips
    by = load_clips(); rnd = random.Random(int(hashlib.md5((s['id'] + day).encode()).hexdigest()[:8], 16)); used = set(); out = []
    for tag, _, _ in beats:
        pool = [c for c in by[tag] if c[0] not in used] or by[tag]
        c = rnd.choice(pool); used.add(c[0]); out.append(c)
    return out, rnd

def segment(src, d, out, i, rnd, secs):
    """One scene: the clip cut to d seconds, cover-cropped to 1080x1920 with a slow pan, graded darker."""
    off = rnd.uniform(0, max(0, secs - d - .2)) if secs > d + .5 else 0
    pan = ['(iw-ow)*t/{d}', '(iw-ow)*(1-t/{d})', '(iw-ow)/2', '(iw-ow)/2'][i % 4].format(d=max(d, .1))
    pny = ['(ih-oh)/2', '(ih-oh)/2', '(ih-oh)*t/{d}', '(ih-oh)*(1-t/{d})'][i % 4].format(d=max(d, .1))
    vf = (f"scale={int(W * 1.1)}:{int(H * 1.1)}:force_original_aspect_ratio=increase,crop={int(W * 1.1)}:{int(H * 1.1)},"
          f"fps={FPS},crop={W}:{H}:x='{pan}':y='{pny}',"
          f"eq=brightness=-0.035:contrast=1.07:saturation=0.88,vignette=PI/4.6,"
          f"fade=t=in:st=0:d={.45 if i == 0 else .16},format=yuv420p")
    if src:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '-1', '-ss', f'{off:.2f}', '-i', src, '-t', f'{d:.3f}', '-an', '-vf', vf]
    else:   # clip missing: dark moving gradient so the reel still works
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'gradients=s={int(W * 1.1)}x{int(H * 1.1)}:c0=0x101418:c1=0x2a2014:speed=0.01:r={FPS}',
               '-t', f'{d:.3f}', '-vf', vf]
    cmd += ['-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out]
    subprocess.run(cmd, check=True)

# ---------- captions (ASS) ----------

def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def ass_esc(t):
    t = t.replace('\\', '').replace('{', '(').replace('}', ')')
    # the caption fonts have no ﷺ, Amiri Quran has it
    return t.replace('ﷺ', '{\\fnZK Arabic\\fs124}ﷺ{\\fnZK Caption\\fs92}')

def build_ass(s, cover, words, beat_starts, total, path):
    gold = '&H004DD3FF&'   # ASS colours are BGR
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,ZK Caption,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,70,70,0,1
Style: Hook,ZK Hook,138,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,8,4,8,60,60,330,1
Style: Brand,ZK Small,34,&H40FFFFFF,&H00FFFFFF,&H80000000,&H00000000,0,0,0,0,100,100,6,0,1,2,0,8,60,60,110,1
Style: Src,ZK Small,36,&H20FFFFFF,&H00FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,1,0,1,3,0,2,80,80,300,1
Style: Cta,ZK Hook,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,6,3,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    def add(st, en, style, text, layer=0):
        if en > st: ev.append(f'Dialogue: {layer},{ass_time(st)},{ass_time(en)},{style},,0,0,0,,{text}')
    voice_end = max(w[2] for b in words for w in b)
    hook_end = max(2.6, beat_starts[1] - .05 if len(beat_starts) > 1 else 2.6)
    # hook: two big lines, pop in, second line gold
    l1, l2 = (cover + [''])[:2]
    add(0, hook_end, 'Hook', '{\\fad(120,220)\\fscx118\\fscy118\\t(0,260,\\fscx100\\fscy100)}' + ass_esc(l1.upper()) +
        '\\N{\\c' + gold + '}' + ass_esc(l2.upper()), 2)
    add(0, total, 'Brand', 'ZIKARTONE')
    add(hook_end, total, 'Src', '{\\fad(300,0)}' + ass_esc(s['source']))
    # karaoke captions: 2-3 words at a time, the spoken word in gold and a little bigger
    flat = [w for b in words for w in b]
    groups, cur = [], []
    for k, w in enumerate(flat):
        cur.append(k)
        new_beat = k + 1 < len(flat) and any(k + 1 == sum(len(b) for b in words[:j]) for j in range(1, len(words)))
        if len(cur) >= 3 or re.search(r'[.,?!:]$', w[0]) or new_beat or k == len(flat) - 1:
            groups.append(cur); cur = []
    for gi, g in enumerate(groups):
        g_end = flat[g[-1]][2]
        nxt = flat[groups[gi + 1][0]][1] if gi + 1 < len(groups) else voice_end + .5
        g_end = max(g_end, min(nxt, g_end + .6))
        for j, k in enumerate(g):
            st = flat[k][1] if j else min(flat[k][1], flat[k][1])
            en = flat[g[j + 1]][1] if j + 1 < len(g) else g_end
            if j == 0 and gi > 0: st = max(st, flat[groups[gi - 1][-1]][2])
            parts = []
            for kk in g:
                t = ass_esc(flat[kk][0])
                parts.append('{\\c' + gold + '\\fscx112\\fscy112}' + t + '{\\c&H00FFFFFF&\\fscx100\\fscy100}' if kk == k else t)
            pos = '{\\pos(540,1180)' + ('\\fad(70,0)' if j == 0 else '') + '}'
            add(LEAD + st, LEAD + en, 'Cap', pos + ' '.join(parts), 1)
    # end card
    add(LEAD + voice_end + .2, total, 'Cta', '{\\fad(250,0)\\pos(540,880)}' + ass_esc(s['cta']) + '\\N{\\fs44\\c' + gold + '}@zikartone.official', 3)
    open(path, 'w', encoding='utf8').write(head + '\n'.join(ev) + '\n')

def fonts_dir(work):
    """libass needs TTF/OTF: unpack the woff2 fonts once, with names the subtitle styles use."""
    from fontTools.ttLib import TTFont
    d = os.path.join(work, 'fonts'); os.makedirs(d, exist_ok=True)
    src = os.path.join(ROOT, 'assets', 'fonts')
    for f, fam in (('poppins-latin-800-normal.woff2', 'ZK Caption'), ('anton-latin-400-normal.woff2', 'ZK Hook'),
                   ('poppins-latin-600-normal.woff2', 'ZK Small'), ('amiri-quran-arabic-400-normal.woff2', 'ZK Arabic')):
        p = os.path.join(src, f)
        if not os.path.exists(p): continue
        ft = TTFont(p); ft.flavor = None
        for rec in ft['name'].names:
            if rec.nameID in (1, 4, 16): rec.string = fam
            if rec.nameID == 6: rec.string = fam.replace(' ', '')
            if rec.nameID in (2, 17): rec.string = 'Regular'
        if 'OS/2' in ft: ft['OS/2'].fsSelection = (ft['OS/2'].fsSelection & ~0b100001) | 0b1000000
        ft.save(os.path.join(d, fam.replace(' ', '') + '.ttf'))
    return d

# ---------- sound ----------

def mix(x, cut_times, total, theme, path):
    n = int((total + .5) * SR)
    v = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    def add(buf, at, y, g):
        a = max(0, int(at * SR)); m = min(len(y), len(buf) - a)
        if m > 0: buf[a:a + m] += y[:m] * g
    add(v, LEAD, x / (np.abs(x).max() + 1e-9), 1.0)
    if os.environ.get('STORY_SFX') != '1':      # voice only
        buf = v / (np.abs(v).max() + 1e-9) * .9
        raw = path + '.raw.wav'; save_wav(raw, buf, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '48000', path], check=True)
        return
    add(fx, 0, sfx.ambience(total, theme), .24)
    add(fx, 0, sfx.boom(3.0, 70, 28), .75)
    for t in cut_times[1:]: add(fx, t - .25, sfx.whoosh(.5), .2)
    add(fx, max(0, total - TAIL), sfx.chime(2.2), .25)
    env = np.convolve(np.abs(v), np.ones(4410) / 4410, mode='same')
    duck = 1 - .5 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    buf = v * .9 + fx / (np.abs(fx).max() + 1e-9) * .34 * duck
    buf /= (np.abs(buf).max() + 1e-9); buf *= .9
    raw = path + '.raw.wav'; save_wav(raw, buf, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '48000', path], check=True)

# ---------- the reel ----------

def render(s, out_mp4, day=''):
    work = os.path.join(ROOT, 'out', '_story2'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    beats = s['beats']
    x, spans, how = voice(s, beats, work)
    words, starts = timing(x, beats, spans, work)
    voice_end = LEAD + len(x) / SR
    total = voice_end + TAIL
    # scene cuts a moment before each line starts
    cuts = [0.0] + [max(.5, LEAD + st - .12) for st in starts[1:]]
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c > cuts[i - 1] + .8]
    durs = [b - a for a, b in zip(cuts, cuts[1:] + [total])]
    clips, rnd = pick_clips(s, beats, day)
    clips = clips[:len(cuts)]
    segs, by, got = [], load_clips(), 0
    if STYLE == 'anim':
        import scenes2d
        srnd = random.Random(int(hashlib.md5(('scene' + s['id'] + day).encode()).hexdigest()[:8], 16))
        for i, d in enumerate(durs):
            p = os.path.join(work, f's{i:02d}.mp4')
            try:
                scenes2d.render_scene(beats[i][0], d, p, i, srnd, first=(i == 0)); segs.append(p); got += 1; continue
            except Exception as e:
                print('animated scene failed, using a stock clip:', beats[i][0], e, flush=True)
            cid, secs, f = clips[i]; src = get_clip(f); got += bool(src)
            segment(src, d, p, i, rnd, secs); segs.append(p)
        clips = []
        print(f'{got} animated scenes, {len(segs)} scenes', flush=True)
    for i, ((cid, secs, f), d) in enumerate(zip(clips, durs)):
        p = os.path.join(work, f's{i:02d}.mp4')
        src = get_clip(f)
        if not src:   # try the other clips of the same scene
            for c2, s2, f2 in by[beats[i][0]]:
                src = get_clip(f2)
                if src: secs = s2; break
        got += bool(src)
        segment(src, d, p, i, rnd, secs); segs.append(p)
    if got < len(segs) * .7: raise RuntimeError(f'only {got} of {len(segs)} stock clips could be downloaded')
    if clips: print(f'{got} stock clips, {len(segs)} scenes', flush=True)
    lst = os.path.join(work, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in segs))
    bg = os.path.join(work, 'bg.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', bg], check=True)
    ass = os.path.join(work, 'cap.ass'); build_ass(s, s['cover'], words, starts, total, ass)
    wav = os.path.join(work, 'mix.wav'); mix(x, cuts, total, s['theme'], wav)
    fd = fonts_dir(work)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', bg, '-i', wav,
                    '-vf', f"ass={ass}:fontsdir={fd}", '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest',
                    '-movflags', '+faststart', out_mp4], check=True)
    json.dump({'voice': how, 'cuts': cuts, 'words': words}, open(out_mp4[:-4] + '.timing.json', 'w'), ensure_ascii=False)
    if os.environ.get('STORY_KEEP_WORK') != '1': shutil.rmtree(work, ignore_errors=True)
    return total

def caption(s):
    return (f"{s['post']} {ICON.get(s['theme'], '🌙')}\n\n"
            f"👇 {s['q']}\n🔁 Kisi apne ko bhejo. Neki ka raasta dikhana bhi neki hai.\n\n📚 {s['source']}\n\n"
            f"Qur'an Urdu tarjume ke saath, Hadith aur Duas: {SITE}\n\n" + ' '.join(dict.fromkeys((s['tags'] + ' ' + TAGS).split())))

def title(s):
    c = ' '.join(s['cover']).title()
    return f"{c} | {s['badge'].title()} #Shorts"[:100]

def make(date_str=None, sid=None):
    if sid:
        S = all_stories(); s = next(x for x in S if x['id'] == sid); no = S.index(s) + 1; date_str = date_str or pk_today().isoformat()
    else:
        s, no = story_for(datetime.date.fromisoformat(date_str))
        if not s:
            print('No story reel before', START); return None
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    base = os.path.join(ROOT, 'out', f'{date_str}-story')
    secs = render(s, base + '.mp4', date_str)
    cap = caption(s)
    open(base + '.txt', 'w', encoding='utf8').write(cap)
    json.dump({'date': f'{date_str}-story', 'no': no, 'kind': 'story', 'id': s['id'], 'title': title(s), 'caption': cap},
              open(base + '.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('made', base + '.mp4', f'{secs:.1f}s', flush=True)
    return base

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--date'); ap.add_argument('--id')
    a = ap.parse_args()
    base = make(a.date or (None if a.id else pk_today().isoformat()), a.id)
    if base and os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write(f'base={base}\n')
