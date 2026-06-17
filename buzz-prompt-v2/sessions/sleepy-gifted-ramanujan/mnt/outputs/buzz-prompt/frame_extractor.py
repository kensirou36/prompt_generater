"""動画フレーム抽出（ffmpeg ラッパー）"""
import os
import subprocess
from pathlib import Path


def extract_frames(video_path: str, output_dir: str, num_frames: int = 10) -> list[str]:
    """
    動画から均等間隔でフレームを抽出して画像パスリストを返す。
    冒頭・中盤・終盤を必ずカバーする。
    """
    # 動画の長さを取得
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", video_path],
        capture_output=True, text=True
    )
    if probe.returncode != 0 or not probe.stdout.strip():
        duration = 30.0  # フォールバック
    else:
        duration = float(probe.stdout.strip())

    # フレームを抽出するタイムスタンプを計算（均等間隔）
    timestamps = []
    for i in range(num_frames):
        # 0.05 ~ 0.95 の範囲で均等に分布
        t = duration * (0.05 + 0.9 * i / (num_frames - 1))
        timestamps.append(t)

    frame_paths = []
    for i, ts in enumerate(timestamps):
        out_path = os.path.join(output_dir, f"frame_{i:02d}.jpg")
        cmd = [
            "ffmpeg", "-ss", str(ts), "-i", video_path,
            "-frames:v", "1", "-q:v", "2",
            "-vf", "scale=720:-1",
            out_path, "-y", "-loglevel", "error"
        ]
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode == 0 and os.path.exists(out_path):
            frame_paths.append(out_path)

    if not frame_paths:
        raise RuntimeError("フレームの抽出に失敗しました")

    return frame_paths
