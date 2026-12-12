"""Optional. Rebuild the listening room's static waveform previews with ffmpeg."""
from array import array
import json
import subprocess

from sol_json import entry_files, path, read


def analyse(src, width=96, rate=8000):
    pcm = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', path(src), '-ac', '1', '-ar', str(rate),
        '-f', 's16le', '-',
    ])
    samples = array('h', pcm)
    n = len(samples)
    # Local RMS preserves differences in loudness on heavily limited recordings.
    # A small peak contribution keeps short percussive attacks visible.
    peaks = []
    for i in range(width):
        window = samples[i*n//width:(i+1)*n//width]
        rms = (sum(x*x for x in window) / max(1, len(window))) ** .5
        peaks.append(rms + .08 * max(map(abs, window), default=0))
    ceiling = max(peaks) or 1
    return {'seconds': round(n / rate, 2),
            'peaks': [round(100 * peak / ceiling) for peak in peaks]}


if __name__ == '__main__':
    previews = {}
    for file in entry_files():
        for entry in read(file):
            src = (entry.get('audio') or {}).get('src')
            if src:
                previews[src] = analyse(src)
    with open(path('assets/waveforms.json'), 'w', encoding='utf-8') as output:
        json.dump(previews, output, ensure_ascii=False, separators=(',', ':'))
        output.write('\n')
    print(f'Prepared {len(previews)} recording previews.')
