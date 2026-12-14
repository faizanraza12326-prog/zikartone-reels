"""Human-sounding Urdu voice for story reels with Gemini text-to-speech.

Needs the GitHub secret GEMINI_API_KEY. Every line of the reel gets its own mood (tense, warm, friendly...)
through a style note. Each line is its own request (7 a day), so every scene gets exactly its own
audio. If Gemini fails, make_story.py falls back to the old Microsoft voice for the whole reel, so a
reel is never posted without a voice.

Env: GEMINI_API_KEY, STORY_GEMINI_VOICE (default Charon), STORY_GEMINI_MODEL (default gemini-3.8-flash-tts)."""
import base64, io, json, os, time, urllib.request, urllib.error, wave
import numpy as np

URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
VOICE = os.environ.get('STORY_GEMINI_VOICE', 'Charon')
MODELS = [m for m in [os.environ.get('STORY_GEMINI_MODEL'), 'gemini-3.8-flash-tts', 'gemini-2.5-pro-preview-tts'] if m]

BASE = ('Speak in natural, fluent Pakistani Urdu with correct Urdu pronunciation (not Hindi, not Arabic-style), '
        'like a professional Urdu documentary narrator recording in a studio. Human pacing with natural breaths. '
        'Short natural pauses only. ')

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

def _trim(p, sr):
    a = np.abs(p); idx = np.where(a > .01)[0]
    if not len(idx): return p
    s = max(0, idx[0] - int(.05 * sr)); e = min(len(p), idx[-1] + int(.12 * sr))
    return p[s:e]

def lines(items):
    """items: [(urdu_text, style)] -> list of (float32 mono array, sample_rate).

    One request per line. Asking for the whole reel at once and cutting it at the pauses put the
    wrong audio under the wrong scene (13 Dec preview), because the narrator also pauses inside
    lines. A reel has 7 lines, so this is 7 requests a day."""
    key = os.environ.get('GEMINI_API_KEY')
    if not key: raise RuntimeError('GEMINI_API_KEY not set')
    last = None
    for model in MODELS:
        try:
            out = []
            for i, (t, st) in enumerate(items):
                if i: time.sleep(2)
                x, sr = _audio(_post(_body(model, [(t, st)]), key))
                out.append((_trim(x, sr), sr))
            print(f'Gemini voice ({model}, {VOICE}): {len(out)} lines, one request each', flush=True)
            return out
        except Exception as e:
            last = e; print('model', model, 'failed:', e, flush=True)
    raise RuntimeError(f'Gemini voice failed: {last}')


def whole(items):
    """items: [(urdu_text, style)] -> (float32 mono array, sample_rate) for the whole narration in ONE request.

    Used by the v2 story reels (make_story2.py). Nothing is cut here: the reel finds where every word is
    spoken with speech recognition afterwards, so pauses inside lines no longer matter."""
    key = os.environ.get('GEMINI_API_KEY')
    if not key: raise RuntimeError('GEMINI_API_KEY not set')
    last = None
    for model in MODELS:
        try:
            resp = _post(_body(model, items), key)
            blocks = [c for st in resp.get('steps', []) if st.get('type') == 'model_output'
                      for c in st.get('content', []) if c.get('type') == 'audio' and c.get('data')]
            parts = []
            for b in blocks or [None]:
                one = {'steps': [{'type': 'model_output', 'content': [b]}]} if b else resp
                parts.append(_audio(one))
            sr = parts[0][1]
            x = np.concatenate([p for p, _ in parts])
            print(f'Gemini voice ({model}, {VOICE}): 1 request, {len(blocks)} audio part(s), {len(x) / sr:.1f}s', flush=True)
            return _trim(x, sr), sr
        except Exception as e:
            last = e; print('model', model, 'failed:', e, flush=True)
    raise RuntimeError(f'Gemini voice failed: {last}')
