"""Speech recognition of the movie sound, several models side by side. py -3.11 tools/movie_listen.py <model> [vad 0|1] -> work/source/movie/asr_<model>.json (local only)"""
import glob, json, os, sys, time
from l12 import ROOT
D = os.path.join(ROOT, 'work', 'source', 'movie'); H = os.path.expanduser('~/.cache/huggingface/hub')
M = {'v3': 'models--Systran--faster-whisper-large-v3', 'v2': 'models--Systran--faster-whisper-large-v2', 'kotoba': 'models--kotoba-tech--kotoba-whisper-v2.0-faster'}
for d in glob.glob(os.path.join(sys.prefix, 'Lib', 'site-packages', 'nvidia', '*', 'bin')): os.add_dll_directory(d); os.environ['PATH'] = d + os.pathsep + os.environ['PATH']
from faster_whisper import WhisperModel
k = sys.argv[1]; vad = sys.argv[2:] != ['0']; p = glob.glob(os.path.join(H, M[k], 'snapshots', '*'))[0]
m = WhisperModel(p, device='cuda', compute_type='int8_float16'); out = {}; t = time.time()
for f in sorted(glob.glob(D + '/*.wav')):
    n = os.path.basename(f)[:-4]
    s, _ = m.transcribe(f, language='ja', beam_size=5, vad_filter=vad, condition_on_previous_text=False, word_timestamps=k != 'kotoba')
    out[n] = [(round(x.start, 2), round(x.end, 2), round(x.avg_logprob, 2), round(x.no_speech_prob, 2), x.text.strip()) for x in s]
    json.dump(out, open(f'{D}/asr_{k}{"" if vad else "_novad"}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(n, len(out[n]), round(time.time() - t), flush=True)
