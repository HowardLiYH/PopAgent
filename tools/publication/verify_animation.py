#!/usr/bin/env python3
"""Inspect presentation outputs and frozen claims without running research code."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/animated-overview'
MEDIA = ROOT / 'assets/financial-risk-control/video'
BASE = 'da376683ec2c8b0f144c893bc57f41bd65f9124e'


def run(args):
    return subprocess.run(args, cwd=ROOT, check=True, capture_output=True).stdout


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    script = json.loads((DOC / 'script.json').read_text())
    timing = json.loads((DOC / 'timeline.json').read_text())
    assert timing['duration_seconds'] == script['duration_seconds'] == 58
    assert [q['text'] for q in timing['cues']] == [s for scene in script['scenes'] for s in scene['sentences']]
    assert len(timing['scenes']) == 6
    for previous, current in zip(timing['cues'], timing['cues'][1:]):
        assert 0 <= previous['start'] < previous['end'] <= current['start']
    assert timing['cues'][-1]['end'] <= 58
    vtt = (MEDIA / 'animation-en.vtt').read_text()
    transcript = (MEDIA / 'animation-transcript.md').read_text()
    for cue in timing['cues']:
        assert cue['text'] in vtt and cue['text'] in transcript

    figures = json.loads((ROOT / 'docs/v2/paper_completion/figures/sources.json').read_text())
    inputs = {path: sha(ROOT / path) for path in figures['inputs']}
    assert inputs == figures['inputs'], 'Frozen figure inputs changed'
    diagnostic = json.loads((ROOT / 'artifacts/v2/pc-control-001/diagnostic_summary.json').read_text())
    primary = diagnostic['primary']
    assert primary['dates'] == 364
    assert f"{primary['difference']:.6f}" == '-0.000668'
    assert [f'{v:+.6f}' for v in primary['intervals']['14']['interval']] == ['-0.003251', '+0.001852']
    assert primary['cap_neither'] == 1 and primary['cap_one'] == primary['cap_both'] == 0
    assert min(diagnostic['diagnostic'], key=lambda k: diagnostic['diagnostic'][k]['regret']) == 'B2'
    accounts = json.loads((ROOT / 'artifacts/v2/pc-control-001/operational.json').read_text())
    risky = [r for r in accounts if r['model'] != 'cash']
    assert len(risky) == 12 and len({(r['model'], r['cost_multiplier']) for r in risky}) == 12
    assert all(r['final_equity'] < 10000 and r['days'] == 365 for r in risky)

    base_files = run(['git', 'ls-tree', '-r', '--name-only', BASE]).decode().splitlines()
    changed = run(['git', 'diff', '--name-only', BASE]).decode().splitlines()
    allowed = {'README.md', 'docs/v2/REPOSITORY_PRESENTATION.md'}
    assert not ((set(changed) & set(base_files)) - allowed), 'Existing scientific files changed'

    media = {}
    for suffix in ('', '-captioned'):
        path = MEDIA / f'financial-risk-control-animation{suffix}.mp4'
        probe = json.loads(run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)]))
        video = next(s for s in probe['streams'] if s['codec_type'] == 'video')
        audio = next(s for s in probe['streams'] if s['codec_type'] == 'audio')
        assert (video['codec_name'], video['pix_fmt'], video['width'], video['height']) == ('h264', 'yuv420p', 1920, 1080)
        assert video['r_frame_rate'] == '30/1' and int(video['nb_frames']) == 1740
        assert abs(float(probe['format']['duration']) - 58) < .05
        assert audio['codec_name'] == 'aac' and audio['sample_rate'] == '48000'
        run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-f', 'null', '-'])
        audio_hash = run(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:a:0', '-f', 'hash', '-hash', 'sha256', '-']).decode().strip()
        blob = path.read_bytes()
        assert blob.find(b'moov') < blob.find(b'mdat'), 'MP4 must support fast start'
        media[path.name] = {'bytes': len(blob), 'sha256': sha(path), 'duration': float(probe['format']['duration']),
                            'frames': int(video['nb_frames']), 'decoded_audio_hash': audio_hash, 'full_decode': 'passed'}
    assert len({m['decoded_audio_hash'] for m in media.values()}) == 1
    build = json.loads((DOC / 'build.json').read_text())
    assert build['script_sha256'] == sha(DOC / 'script.json')
    assert build['builder_sha256'] == sha(ROOT / 'tools/publication/build_animation.py')
    report = {'status': 'passed', 'baseline': BASE, 'preserved_preexisting_files': len(base_files)-len(allowed),
              'allowed_preexisting_edits': sorted(allowed), 'frozen_inputs': inputs,
              'paper_sha256': sha(ROOT / 'docs/v2/paper_completion/paper.pdf'),
              'claim_checks': '364 dates; rounded primary estimate and interval; no caps; pooled minimum; all 12 risky endpoints below start',
              'caption_cues': len(timing['cues']), 'media': media,
              'scope': 'Presentation verification only; no new scientific calculations or model execution.'}
    (DOC / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
