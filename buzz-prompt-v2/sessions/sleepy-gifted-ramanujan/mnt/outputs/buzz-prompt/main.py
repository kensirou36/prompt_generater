#!/usr/bin/env python3
"""
buzz-prompt: バズ動画 → Luma AI (Dream Machine) プロンプト生成ツール
Usage: python main.py <URL> [--focus style,motion,story,buzz]
"""
import argparse
import os
import shutil
import sys
import tempfile
from datetime import datetime

from downloader import download_video
from frame_extractor import extract_frames
from analyzer import analyze_frames
from prompt_builder import build_prompts

RESET   = "\033[0m"
BOLD    = "\033[1m"
CYAN    = "\033[96m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
MAGENTA = "\033[95m"
DIM     = "\033[2m"


def print_header():
    print(f"\n{CYAN}{BOLD}╔══════════════════════════════════════════════╗")
    print(f"║       buzz-prompt  x  Luma AI                ║")
    print(f"╚══════════════════════════════════════════════╝{RESET}\n")


def print_step(n, total, msg):
    print(f"{DIM}[{n}/{total}]{RESET} {msg}...")


def print_prompt_block(label, color, data):
    clip1   = data["clip1"]
    clip2   = data["clip2"]
    desc_ja = data["description_ja"]
    wc1     = len(clip1.split())
    wc2     = len(clip2.split())
    sep = "-" * 50
    print(f"\n{color}{BOLD}-- {label} {sep[:max(0,46-len(label))]}{RESET}")
    print(f"{DIM}{desc_ja}{RESET}")
    print(f"\n{color}> Clip 1/2  (9 sec){RESET}")
    print(clip1)
    print(f"{DIM}({wc1} words){RESET}")
    print(f"\n{color}> Clip 2/2  (9 sec){RESET}")
    print(clip2)
    print(f"{DIM}({wc2} words){RESET}")


def save_markdown(url, analysis, prompts, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(output_dir, f"{ts}_prompt.md")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Luma AI プロンプト生成結果\n\n")
        f.write(f"**生成日時**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
        f.write(f"**元動画**: {url}  \n")
        f.write("**合計尺**: 約18秒（9秒 x 2クリップ）\n\n")
        f.write("---\n\n")
        f.write("## 動画分析\n\n")
        f.write(f"**映像スタイル**: {analysis.get('visual_style', 'N/A')}\n\n")
        f.write(f"**モーション**: {analysis.get('motion', 'N/A')}\n\n")
        f.write(f"**ストーリー構成**: {analysis.get('story', 'N/A')}\n\n")
        f.write(f"**バズ要因**: {analysis.get('buzz_factors', 'N/A')}\n\n")
        f.write(f"**総評**: {analysis.get('overall', 'N/A')}\n\n")
        f.write("---\n\n")
        f.write("## Luma AI プロンプト 3案（各2クリップ = 約18秒）\n\n")

        for key, label in [
            ("conservative", "Conservative（忠実再現）"),
            ("balanced",     "Balanced（バランス型）"),
            ("creative",     "Creative（クリエイティブ）"),
        ]:
            p   = prompts[key]
            wc1 = len(p["clip1"].split())
            wc2 = len(p["clip2"].split())
            f.write(f"### {label}\n\n")
            f.write(f"> {p['description_ja']}\n\n")
            f.write(f"**Clip 1/2 — Opening (9 sec)**  *{wc1} words*\n\n")
            f.write(f"```\n{p['clip1']}\n```\n\n")
            f.write(f"**Clip 2/2 — Payoff (9 sec)**  *{wc2} words*\n\n")
            f.write(f"```\n{p['clip2']}\n```\n\n")

    return out_path


def main():
    parser = argparse.ArgumentParser(
        description="バズ動画を分析してSeedance 2.0プロンプトを生成します"
    )
    parser.add_argument("url", help="動画URL (YouTube/TikTok/X/Instagram)")
    parser.add_argument(
        "--focus", default="style,motion,story,buzz",
        help="分析重点 (カンマ区切り): style,motion,story,buzz"
    )
    parser.add_argument(
        "--frames", type=int, default=10,
        help="抽出フレーム数 (デフォルト: 10)"
    )
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\nERROR: ANTHROPIC_API_KEY が設定されていません。", file=sys.stderr)
        print("  export ANTHROPIC_API_KEY=your-key-here", file=sys.stderr)
        sys.exit(1)

    focus = [f.strip() for f in args.focus.split(",")]
    total_steps = 5

    print_header()
    print(f"{DIM}URL: {args.url}{RESET}\n")

    tmpdir = tempfile.mkdtemp(prefix="buzz_prompt_")
    try:
        print_step(1, total_steps, "動画をダウンロード中")
        video_path = download_video(args.url, tmpdir)
        print(f"   OK {os.path.basename(video_path)}")

        print_step(2, total_steps, f"キーフレームを抽出中 ({args.frames}枚)")
        frame_paths = extract_frames(video_path, tmpdir, args.frames)
        print(f"   OK {len(frame_paths)}枚 抽出完了")

        print_step(3, total_steps, "Claude Vision で動画を分析中")
        analysis = analyze_frames(frame_paths, focus)
        print("   OK 分析完了")

        print_step(4, total_steps, "Luma AI プロンプトを生成中 (3案 x 2クリップ = 約18秒)")
        prompts = build_prompts(analysis, args.url)
        print("   OK 生成完了")

        print_step(5, total_steps, "結果を保存中")
        output_dir  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        saved_path  = save_markdown(args.url, analysis, prompts, output_dir)
        print(f"   OK 保存: {saved_path}\n")

        print(f"\n{BOLD}{'-'*50}{RESET}")
        print(f"{BOLD}動画分析サマリー{RESET}")
        print(f"{DIM}{analysis.get('overall', '')}{RESET}")

        print_prompt_block("Conservative（忠実再現）", GREEN,   prompts["conservative"])
        print_prompt_block("Balanced（バランス型）",   YELLOW,  prompts["balanced"])
        print_prompt_block("Creative（クリエイティブ）", MAGENTA, prompts["creative"])

        print(f"\n{BOLD}{'-'*50}{RESET}")
        print(f"Markdown保存先: {DIM}{saved_path}{RESET}\n")

    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
