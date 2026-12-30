"""Listen again to stretches of the movies, without the silence filter and with the names as a hint. py -3.11 tools/movie_relisten.py <v3|v2|kotoba> name:from-to[,from-to] ..."""
import glob, os, sys, wave
import numpy as np
from l12 import ROOT
D = os.path.join(ROOT, 'work', 'source', 'movie'); H = os.path.expanduser('~/.cache/huggingface/hub')
M = {'v3': 'models--Systran--faster-whisper-large-v3', 'v2': 'models--Systran--faster-whisper-large-v2', 'kotoba': 'models--kotoba-tech--kotoba-whisper-v2.0-faster'}
for d in glob.glob(os.path.join(sys.prefix, 'Lib', 'site-packages', 'nvidia', '*', 'bin')): os.add_dll_directory(d); os.environ['PATH'] = d + os.pathsep + os.environ['PATH']
from faster_whisper import WhisperModel
NAMES = 'ラングリッサー、アルハザード、カオス、ルシリス、ジェシカ、ボーゼル、バルディア、ダルシス、ディゴス、レディン、クリス、ナーム、エルウィン、リアナ、ラーナ、ヘイン、レオン、エグベルト、ベルンハルト、イメルダ、バルガス、キース、ソニア、レスター、ロウガ、エルフ。'
m = WhisperModel(glob.glob(os.path.join(H, M[sys.argv[1]], 'snapshots', '*'))[0], device='cuda', compute_type='int8_float16')
for a in sys.argv[2:]:
    n, r = a.split(':'); w = wave.open(f'{D}/{n}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype('f4') / 32768
    for q in r.split(','):
        u, v = map(float, q.split('-')); y = x[int(u * 16000):int(v * 16000)]; y = y / max(.05, np.abs(y).max()) * .9
        for hint in ((None,) if os.environ.get('PLAIN') else (NAMES,)):
            s, _ = m.transcribe(y, language='ja', beam_size=5, vad_filter=False, condition_on_previous_text=False, initial_prompt=hint, no_speech_threshold=.8, log_prob_threshold=-1.5, word_timestamps=True, temperature=0.0, max_new_tokens=110, repetition_penalty=1.05)
            print(f'{n} {u:g}-{v:g}', 'hint ' if hint else 'plain', ' / '.join(f'{u + t.start:.1f}-{u + t.end:.1f}({t.avg_logprob:.1f}) {t.text.strip()}' for t in s), flush=True)
