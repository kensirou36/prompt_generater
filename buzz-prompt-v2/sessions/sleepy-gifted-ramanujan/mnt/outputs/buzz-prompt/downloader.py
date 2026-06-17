"""動画ダウンロード（yt-dlp ラッパー）"""
import os
import subprocess
import tempfile
from pathlib import Path


def download_video(url: str, output_dir: str) -> str:
    """
    URLから動画をダウンロードして保存パスを返す。
    対応: YouTube, TikTok, X(Twitter), Instagram
    """
    output_path = os.path.join(output_dir, "%(id)s.%(ext)s")
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--max-filesize", "100m",
        "-f", "bestvideo[height<=720]+bestaudio/best[height<=720]/best",
        "--merge-output-format", "mp4",
        "-o", output_path,
        "--quiet",
        url,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp エラー:\n{result.stderr}")

    # ダウンロードされたファイルを探す
    files = list(Path(output_dir).glob("*.mp4"))
    if not files:
        files = list(Path(output_dir).glob("*.mkv")) + list(Path(output_dir).glob("*.webm"))
    if not files:
        raise FileNotFoundError("動画ファイルが見つかりません")

    return str(files[0])
