"""Human-sounding Urdu voice for story reels with Gemini text-to-speech.

Needs the GitHub secret GEMINI_API_KEY. Every line of the reel gets its own mood (tense, warm, friendly...)
through a style note, and the whole reel is made in ONE request (the free tier allows only a few TTS
requests a day). The audio is then cut back into the reel's lines at the long pauses between them.
If that does not work, each line is asked for separately. If Gemini fails, make_story.py falls back to
the old Microsoft voice, so a reel is never posted without a voice.

Env: GEMINI_API_KEY, STORY_GEMINI_VOICE (default Charon), STORY_GEMINI_MODEL (default gemini-3.8-flash-tts)."""
import base64, io, json, os, time, urllib.request, urllib.error, wave
import numpy as np

URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
VOICE = os.environ.get('STORY_GEMINI_VOICE', 'Charon')
MODELS = [m for m in [os.environ.get('STORY_GEMINI_MODEL'), 'gemini-3.8-flash-tts', 'gemini-2.5-pro-preview-tts'] if m]

BASE = ('Speak in natural, fluent Pakistani Urdu with correct Urdu pronunciation (not Hindi, not Arabic-style), '
        'like a professional Urdu documentary narrator recording in a studio. Human pacing with natural breaths. ')

def _post(body, key, tries=2):
    data = json.dumps(body).encode()
    for k in range(tries):
        req = urllib.request.Request(URL, data=data, method='POST',
                                     headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            print('Gemini TTS HTTP', e.code, msg, flush=True)
            if e.code in (400, 401, 403, 404): raise RuntimeError(f'gemini {e.code}')
            time.sleep(8 * (k + 1))
        except Exception as e:
            print('Gemini TTS error', e, flush=True); time.sleep(5)
    raise RuntimeError('gemini failed')

def _audio(resp):
    blocks = [c for st in resp.get('steps', []) if st.get('type') == 'model_output'
              for c in st.get('content', []) if c.get('type') == 'audio' and c.get('data')]
    if not blocks:
        # older response shape (generateContent style), just in case
        for cand in resp.get('candidates', []):
            for p in cand.get('content', {}).get('parts', []):
                if p.get('inlineData', {}).get('data'): blocks.append({'data': p['inlineData']['data']})
    if not blocks: raise RuntimeError('no audio in response')
    raw = base64.b64decode(blocks[-1]['data'])
    if raw[:4] == b'RIFF':
        with wave.open(io.BytesIO(raw)) as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
            if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
    else:
        sr = 24000; x = np.frombuffer(raw, '<i2').astype(np.float32) / 32768
    return x, sr

def _body(model, items):
    return {'model': model,
            'input': [{'type': 'user_input', 'content': [
                {'type': 'text', 'text': t, 'annotations': [{'type': 'speech_metadata', 'style': BASE + st}]} for t, st in items]}],
            'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': VOICE}]}}

def _split(x, sr, n):
    """Cut the audio into n parts at the n-1 longest pauses (in time order)."""
    if n == 1: return [x]
    hop = int(sr * .02); frames = len(x) // hop
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(frames)])
    th = max(.008, np.percentile(e, 60) * .12)
    quiet = e < th; gaps = []; i = 0
    while i < frames:
        if quiet[i]:
            j = i
            while j < frames and quiet[j]: j += 1
            if i > 0 and j < frames: gaps.append((j - i, i, j))
            i = j
        else: i += 1
    gaps = sorted(gaps, reverse=True)[:n - 1]
    if len(gaps) < n - 1 or min(g[0] for g in gaps) * .02 < .3: raise RuntimeError('pauses not found')
    cuts = sorted(((a + b) // 2) * hop for _, a, b in gaps)
    parts = np.split(x, cuts)
    return [_trim(p, sr) for p in parts]

def _trim(p, sr):
    a = np.abs(p); idx = np.where(a > .01)[0]
    if not len(idx): return p
    s = max(0, idx[0] - int(.05 * sr)); e = min(len(p), idx[-1] + int(.12 * sr))
    return p[s:e]

def lines(items):
    """items: [(urdu_text, style)] -> list of (float32 mono array, sample_rate)."""
    key = os.environ.get('GEMINI_API_KEY')
    if not key: raise RuntimeError('GEMINI_API_KEY not set')
    last = None
    for model in MODELS:
        try:
            # one request for the whole reel, a long pause after each line
            resp = _post(_body(model, [(t + ' <long pause>', st) for t, st in items]), key)
            x, sr = _audio(resp)
            try:
                parts = _split(x, sr, len(items))
                print(f'Gemini voice ({model}, {VOICE}): 1 request, {len(parts)} lines', flush=True)
                return [(p, sr) for p in parts]
            except Exception as e:
                print('could not cut the reel audio into lines:', e, '- asking line by line', flush=True)
            out = []
            for t, st in items:
                out.append(_audio(_post(_body(model, [(t, st)]), key))); time.sleep(2)
            print(f'Gemini voice ({model}, {VOICE}): {len(out)} requests', flush=True)
            return [(_trim(p, sr), sr) for p, sr in out]
        except Exception as e:
            last = e; print('model', model, 'failed:', e, flush=True)
    raise RuntimeError(f'Gemini voice failed: {last}')
