"""Prepare the files of a GitHub release from the current build. Usage: py -3.11 tools/release.py <retro-trans-tools checkout> [commit]
Run tools/build.py, tools/coverage.py, tools/movie_put.py and tools/package.py first, and commit the sources.
Writes work/output/release-v<x>/: the xdelta patch, a .cue, BUILD-MANIFEST.json, VALIDATION.json, readme, licenses and SHA256SUMS.txt.
The release builder of retro-trans-tools encodes the patch, decodes it again and compares the result. Nothing is uploaded."""
import hashlib, json, os, subprocess, sys
from l12 import ROOT
import build
V = build.VERSION; O = os.path.join(ROOT, 'work', 'output'); N = f'Langrisser-I-and-II-English-v{V}'; R = os.path.join(O, f'release-v{V}')
JP1, JP2, EN1 = ('Langrisser I & II (Japan) (Track 1).bin', 'Langrisser I & II (Japan) (Track 2).bin', f'Langrisser I & II (English v{V}) (Track 1).bin')

def sums(path):
    h = [hashlib.sha1(), hashlib.sha256()]
    with open(path, 'rb') as f:
        while b := f.read(1 << 22): [x.update(b) for x in h]
    return h[0].hexdigest(), h[1].hexdigest(), os.path.getsize(path)

def main(rtt, commit=None):
    commit = commit or subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    src, tgt = os.path.join(ROOT, JP1), os.path.join(O, EN1)
    ids = [{'platform': 'PS1', 'kind': 'disc-id', 'id': 'SLPS-00897'}]
    cfg = {'package_ids': ids, 'game_id': 'langrisser-i-and-ii', 'game_name': 'Langrisser I & II', 'platform': 'PS1', 'version': V, 'source_commit': commit,
           'patches': [{'patch': N + '.xdelta', 'edition': 'original', 'language': 'en', 'source_version': 'original', 'source_format': 'bin', 'target_format': 'bin',
                        'source': src, 'target': tgt}]}
    c = os.path.join(ROOT, 'work', 'verify', 'release.json'); os.makedirs(os.path.dirname(c), exist_ok=True); json.dump(cfg, open(c, 'w', encoding='utf-8'))
    subprocess.run([sys.executable, '-m', 'retro_trans.release', 'build', c, '--out', R, '--library', os.path.join(rtt, 'retro_trans', 'resources', 'game-library.json')], cwd=rtt, check=True)
    w = lambda n, t: open(os.path.join(R, n), 'w', encoding='utf-8', newline='\r\n').write(t)
    w(N + '.cue', open(os.path.join(ROOT, 'Langrisser I & II (Japan).cue')).read().replace(JP1, EN1))
    a, b, t2 = sums(src), sums(tgt), sums(os.path.join(ROOT, JP2)); assert a[2] == b[2]
    w(f'README-v{V}.txt', f'''Langrisser I & II English v{V}
PlayStation, Japan, SLPS-00897

WITH RETRO TRANS
1. Get Retro Trans: https://github.com/retro-trans/retro-trans-tools/releases/latest
2. Open Automatic and click Refresh catalog.
3. Select Track 1 of your Japanese disc (the big BIN, not the CUE or a CHD).
4. Choose Latest, name the new file
   {EN1}
   and click Patch. Then go on with step 3 below.

BY HAND
1. You need your own copy of the Japanese disc as BIN/CUE with two tracks.
   Track 1 must be a raw BIN:
   Size     {a[2]:,} bytes
   SHA-1    {a[0]}
   SHA-256  {a[1]}
2. Apply the patch to Track 1 with Delta Patcher, or with xdelta3:
   xdelta3 -d -s "{JP1}" {N}.xdelta "{EN1}"
   SHA-1    {b[0]}
   SHA-256  {b[1]}
3. Put these three files in one folder and open the CUE:
   {N}.cue
   {EN1}
   {JP2}
   Track 2 is the music track of your own disc. The patch does not change it.
   Size     {t2[2]:,} bytes
   SHA-1    {t2[0]}
   If your files have other names, rename them, or edit the names in the CUE with a text editor.

BEFORE YOU PLAY
Start from a cold boot. Do not load an emulator save state made with the Japanese disc.
Back up your memory card. Saves made with the Japanese version have not been tested.

HELP AND FEEDBACK
Discord: https://discord.gg/nZBZfTDfCP
Project: https://github.com/retro-trans/Langrisser-I-and-II

This patch is free. Do not sell it. License terms are in LICENSES-v{V}.txt.
''')
    w(f'LICENSES-v{V}.txt', '\n'.join((f'======== {n} ========\n\n' if n != 'LICENSE.md' else '') + open(os.path.join(ROOT, n), encoding='utf-8').read() for n in ('LICENSE.md', 'LICENSE-TEXT.txt', 'LICENSE-TOOLS.md')))
    open(os.path.join(R, 'SHA256SUMS.txt'), 'w', newline='\n').write(''.join(f'{sums(os.path.join(R, n))[1]}  {n}\n' for n in sorted(os.listdir(R)) if n != 'SHA256SUMS.txt'))
    subprocess.run([sys.executable, '-m', 'retro_trans.release', 'validate', R, '--for-publication', '--repo', 'retro-trans/Langrisser-I-and-II', '--library', os.path.join(rtt, 'retro_trans', 'resources', 'game-library.json')], cwd=rtt, check=True)
    for n in sorted(os.listdir(R)): print(f'{os.path.getsize(os.path.join(R, n)):>12,}  {n}')
if __name__ == '__main__': main(os.path.abspath(sys.argv[1]), *sys.argv[2:3])
