"""Five fixed, bright original instrumental cues; no third-party recordings or samples."""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
TRACKS = [
    {"id": 1, "name": "기분 좋은 출근길", "style": "bright-pop", "bpm": 108, "tone": "piano", "key": 0, "seed": 101},
    {"id": 2, "name": "퇴근 버튼", "style": "light-disco", "bpm": 118, "tone": "pluck", "key": 2, "seed": 202},
    {"id": 3, "name": "작은 발견", "style": "marimba-pop", "bpm": 112, "tone": "marimba", "key": 5, "seed": 303},
    {"id": 4, "name": "한 번에 완료", "style": "fresh-synthpop", "bpm": 124, "tone": "synth", "key": 7, "seed": 404},
    {"id": 5, "name": "가벼운 발걸음", "style": "piano-bounce", "bpm": 102, "tone": "bell", "key": 9, "seed": 505},
]
ROOT = Path(__file__).parent


def next_track(log=None):
    """Only a successfully published reel advances the 1→2→3→4→5 rotation."""
    path = Path(log) if log else ROOT / 'posted.jsonl'
    last = 0
    if path.exists():
        for line in path.read_text('utf-8').splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item.get('type') == 'reel' and item.get('music_track') in range(1, 6):
                last = item['music_track']
    return last % 5 + 1


def add(buf, when, sound, gain=1., pan=0.):
    start = max(0, int(when * SR))
    n = min(len(sound), len(buf)-start)
    if n > 0:
        gains = np.array([np.sqrt((1-pan)/2), np.sqrt((1+pan)/2)])
        buf[start:start+n] += sound[:n, None] * gain * gains


def tone(midi, duration, kind='piano'):
    t = np.arange(int(duration*SR)) / SR
    f = 440 * 2 ** ((midi-69)/12)
    if kind == 'marimba':
        y = np.sin(2*np.pi*f*t)*np.exp(-5*t) + .35*np.sin(2*np.pi*4*f*t)*np.exp(-14*t)
    elif kind == 'bell':
        y = np.sin(2*np.pi*f*t)*np.exp(-3*t)+.19*np.sin(2*np.pi*3*f*t)*np.exp(-7*t)
    elif kind == 'synth':
        y = sum(np.sin(2*np.pi*f*h*t)/(h*h) for h in (1,2,3,4,5))*np.exp(-3*t)
    elif kind == 'bass':
        y = (np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*2*f*t))*np.exp(-3.5*t)
    else:
        decay = 5 if kind == 'pluck' else 2.5
        y = sum(np.sin(2*np.pi*f*h*t)*np.exp(-(decay+h*.7)*t)/(h*h*.7) for h in (1,2,3,4))
    attack = np.minimum(1, t/.006)
    release = np.minimum(1, (duration-t)/.045)
    return y*attack*release


def drum(kind, rng):
    t = np.arange(int(.24*SR))/SR
    if kind == 'kick':
        return np.sin(2*np.pi*np.cumsum(48+105*np.exp(-t*35))/SR)*np.exp(-t*18)
    noise = rng.standard_normal(len(t))
    high = noise - np.convolve(noise, np.ones(5)/5, mode='same')
    if kind == 'hat':
        return high*np.exp(-t*85)*.16
    return (high*.23+np.sin(2*np.pi*185*t)*.12)*np.exp(-t*29)


def make(seconds=60, track=1):
    cfg = TRACKS[track-1]
    rng = np.random.default_rng(cfg['seed'])
    beat = 60/cfg['bpm']
    out = np.zeros((int(seconds*SR),2))
    # Original short motifs and common major-key harmony, no imported audio.
    roots = [[0,7,9,5], [0,5,2,7], [5,0,7,0], [0,9,5,7], [0,4,5,7]][track-1]
    motifs = [[0,2,4,2,7,4,2,4], [4,7,9,7,4,2,0,2], [0,4,7,4,2,4,2,0], [7,9,7,4,2,4,7,4], [0,2,4,7,4,2,4,0]]
    scale = [0,2,4,5,7,9,11,12,14,16]
    for bar in range(int(seconds/(beat*4))+1):
        start = bar*beat*4
        degree = roots[bar%4]
        minor = degree in (2,4,9)
        chord = [degree,degree+(3 if minor else 4),degree+7]
        # Different voicing and rhythm for all five fixed tracks.
        chord_hits = (0,1.5,3) if track in (1,5) else (0.5,1.5,2.5,3.5) if track == 2 else (0,2)
        for hit in chord_hits:
            for j,note in enumerate(chord):
                add(out,start+hit*beat,tone(60+cfg['key']+note,beat*1.2,cfg['tone']),.085,(j-1)*.3)
        bass_hits = (0,1.5,2,3.5) if track == 2 else (0,2,3)
        for hit in bass_hits:
            add(out,start+hit*beat,tone(36+cfg['key']+degree,beat*.8,'bass'),.20)
        kicks = (0,1,2,3) if track in (2,4) else (0,2.5)
        for hit in kicks:
            add(out,start+hit*beat,drum('kick',rng),.36)
        for hit in (1,3):
            add(out,start+hit*beat,drum('snare',rng),.36 if track != 3 else .2)
        for hit in np.arange(.5 if track==2 else 0,4,.5):
            swing = .07 if track==5 and hit%1 else 0
            add(out,start+(hit+swing)*beat,drum('hat',rng),.3 if hit%1 else .16,.25)
        # A repeated hook with an answering phrase every other bar.
        for j,note in enumerate(motifs[track-1]):
            if (track in (1,5) and j in (3,7)) or (track==3 and j==6):
                continue
            shift = 2 if bar%4 == 3 and j>3 else 0
            note = min(scale, key=lambda x: abs(x-(note+shift)))
            add(out,start+j*.5*beat,tone(72+cfg['key']+note,beat*.72,cfg['tone']),.105 if track!=4 else .085,(-.16 if j%2 else .16))
    fade = min(int(SR*.35),len(out)//2)
    out[:fade] *= np.linspace(0,1,fade)[:,None]
    end = min(int(SR*1.2),len(out)//2)
    out[-end:] *= np.linspace(1,0,end)[:,None]
    out = np.tanh(out*.95)
    out *= .8/(np.max(np.abs(out))+1e-9)
    return (out*32767).astype(np.int16)


def save(path, seconds=60, seed=0, track=None):
    d = make(seconds, track or (seed%5+1))
    with wave.open(str(path),'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
    return path


if __name__ == '__main__':
    save(sys.argv[1], float(sys.argv[2]) if len(sys.argv)>2 else 60, track=int(sys.argv[3]) if len(sys.argv)>3 else 1)
