"""캐러셀 슬라이드(JPG) → 릴스용 세로 영상(1080x1920 MP4).

  python reel.py output/work/002_xlookup      # → output/work/002_xlookup/reel.mp4

- 슬라이드를 세로 화면 가운데에 놓고 위아래는 배경색으로 채움
- 표지 2.5초, 본문은 글자 수에 따라 5~9초 (읽을 시간)
- 배경음악: 자체 합성한 밝은 고정 5곡, 게시 성공 때만 다음 곡으로 이동
"""
import json, os, shutil, subprocess, sys, zlib
from pathlib import Path

import yaml

import music

ROOT = Path(__file__).parent
COVER_SEC, SLIDE_SEC = 2.5, 5.5


def make_reel(folder):
    folder = Path(folder)
    key = folder.parent.name
    content = {}
    bg = yaml.safe_load((ROOT / "accounts.yaml").read_text(encoding="utf-8"))["accounts"][key]["theme"]["bg"]
    for location in ("queue", "content"):
        source = ROOT / location / key / (folder.name + ".json")
        if source.exists():
            content = json.loads(source.read_text(encoding="utf-8"))
            if content.get("art_direction"):
                from editorial import PALETTES
                bg = PALETTES[content["art_direction"]["palette"]][0]
            break
    imgs = sorted(folder.glob("[0-9][0-9].jpg"))
    if not imgs:
        raise ValueError("릴스로 만들 슬라이드가 없습니다")
    ffmpeg = os.getenv("FFMPEG_BINARY") or shutil.which("ffmpeg")
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    lst = folder / "reel_list.txt"
    lines = []
    durations = [COVER_SEC]
    for slide in content.get("slides", []):
        visual = slide.get("visual", {})
        words = slide.get("heading", "") + slide.get("body", "") + slide.get("prompt", "") + visual.get("text", "")
        durations.append(round(min(9, max(5.5, len(words) / 18)), 2))
    durations.append(4.0)
    if len(durations) != len(imgs):
        durations = [COVER_SEC] + [SLIDE_SEC] * (len(imgs)-1)
    for i, f in enumerate(imgs):
        lines += [f"file '{f.resolve().as_posix()}'", f"duration {durations[i]}"]
    lines.append(f"file '{imgs[-1].resolve().as_posix()}'")  # concat 마지막 프레임 유지용
    lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = folder / "reel.mp4"
    total = sum(durations)
    track = music.next_track()
    bgm = ROOT / 'branding/music' / f'{track:02d}.m4a'
    if not bgm.is_file():
        raise FileNotFoundError(f"배경음 {track} 파일이 없습니다")
    vf = (f"scale=1080:1350,pad=1080:1920:0:285:color={bg.lstrip('#')},"
          "format=yuv420p,fps=30")
    af = f"volume=0.85,afade=t=out:st={total - 1.5:.2f}:d=1.5"
    subprocess.run([
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-stream_loop", "-1", "-i", str(bgm),
        "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.2f}", "-movflags", "+faststart",
        str(out)], check=True)
    lst.unlink()
    (folder / 'reel_meta.json').write_text(json.dumps({
        'music_track': track, 'music_name': music.TRACKS[track-1]['name'],
        'duration': total, 'slide_durations': durations,
        'audio_source': 'branding/music (original procedural synthesis)'
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print("릴스:", out)
    return out


if __name__ == "__main__":
    for d in sys.argv[1:]:
        make_reel(d)
