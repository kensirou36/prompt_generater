#!/bin/bash
# buzz-prompt セットアップスクリプト

echo "📦 依存パッケージをインストール中..."
pip install -r requirements.txt

# yt-dlp のパスを確認・追加
if ! command -v yt-dlp &> /dev/null; then
  export PATH="$PATH:$HOME/.local/bin"
  echo "export PATH=\"\$PATH:\$HOME/.local/bin\"" >> ~/.bashrc
  echo "export PATH=\"\$PATH:\$HOME/.local/bin\"" >> ~/.zshrc 2>/dev/null || true
fi

# ffmpeg の確認
if ! command -v ffmpeg &> /dev/null; then
  echo "⚠️  ffmpeg が見つかりません。インストールしてください:"
  echo "   macOS:  brew install ffmpeg"
  echo "   Ubuntu: sudo apt install ffmpeg"
  echo "   Windows: https://ffmpeg.org/download.html"
else
  echo "✓ ffmpeg: $(ffmpeg -version 2>&1 | head -1 | awk '{print $3}')"
fi

echo ""
echo "✅ セットアップ完了！"
echo ""
echo "使い方:"
echo "  export ANTHROPIC_API_KEY=your-key-here"
echo "  python main.py <VIDEO_URL>"
