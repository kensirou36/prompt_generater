# buzz-prompt

バズ動画のURLを分析して、Luma AI (Dream Machine) 向けの動画生成プロンプトを3案生成するツール。

## セットアップ

```bash
cd buzz-prompt
pip install -r requirements.txt
```

`ANTHROPIC_API_KEY` 環境変数を設定しておくこと。
`ffmpeg` / `ffprobe` / `yt-dlp` がPATH上で実行できる必要がある。

## 使い方

```bash
python main.py <VIDEO_URL> [--focus style,motion,story,buzz]
```

### 例

```bash
python main.py https://www.tiktok.com/@user/video/123456
python main.py https://www.youtube.com/watch?v=xxxxxx
python main.py https://x.com/user/status/123 --focus motion,style
```

## 出力

- ターミナルに Conservative / Balanced / Creative の3案を表示
- `output/YYYYMMDD_HHMMSS_prompt.md` にMarkdownで保存

## Luma AI プロンプト形式

ゆるい6要素ガイドライン: Camera Movement, Subject and Action, in Setting/Environment, with Lighting and Mood, Style/Aesthetic
- 自然な文章で40〜80語
- カメラ指示は1つのみ
- ライティング・雰囲気の描写を必ず含める
- 各クリップ9秒 x 2クリップ = 約18秒
