name: Pakaya Auto Affiliate Bot

on:
  workflow_dispatch:
  schedule:
    # Jadwal Reguler Harian: 11:30, 16:30, dan 19:30 WIB (UTC+7)
    - cron: '30 4,9,12 * * *'
    # Jadwal Ekstra Tanggal Kembar: 08:30 & 21:30 WIB (UTC+7)
    - cron: '30 1,14 1 1 *'
    - cron: '30 1,14 2 2 *'
    - cron: '30 1,14 3 3 *'
    - cron: '30 1,14 4 4 *'
    - cron: '30 1,14 5 5 *'
    - cron: '30 1,14 6 6 *'
    - cron: '30 1,14 7 7 *'
    - cron: '30 1,14 8 8 *'
    - cron: '30 1,14 9 9 *'
    - cron: '30 1,14 10 10 *'
    - cron: '30 1,14 11 11 *'
    - cron: '30 1,14 12 12 *'

permissions:
  contents: write

jobs:
  run-bot:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install Libraries
        run: |
          pip install gspread edge-tts moviepy==1.0.3 Pillow requests google-auth google-api-python-client
      - name: Run Bot from Google Sheets & Multi-Platform Upload
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          YOUTUBE_TOKEN_JSON: ${{ secrets.YOUTUBE_TOKEN_JSON }}
          GOOGLE_SHEET_URL: ${{ secrets.GOOGLE_SHEET_URL }}
          GSHEET_CREDENTIALS_JSON: ${{ secrets.GSHEET_CREDENTIALS_JSON }}
          CATALOG_PUBLIC_URL: ${{ secrets.CATALOG_PUBLIC_URL }}
          FB_PAGE_ID: ${{ secrets.FB_PAGE_ID }}
          FB_PAGE_ACCESS_TOKEN: ${{ secrets.FB_PAGE_ACCESS_TOKEN }}
          THREADS_USER_ID: ${{ secrets.THREADS_USER_ID }}
          THREADS_ACCESS_TOKEN: ${{ secrets.THREADS_ACCESS_TOKEN }}
          IG_USER_ID: ${{ secrets.IG_USER_ID }}
          IG_ACCESS_TOKEN: ${{ secrets.IG_ACCESS_TOKEN }}
          TELEGRAM_BOT_TOKEN: ${{ secrets.TELEGRAM_BOT_TOKEN }}
          TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}
          DISCORD_WEBHOOK_URL: ${{ secrets.DISCORD_WEBHOOK_URL }}
        run: python bot.py
      - name: Simpan Katalog index.html ke Repo (GitHub Pages)
        run: |
          git config --global user.name "github-actions[bot]"
          git config --global user.email "github-actions[bot]@users.noreply.github.com"
          git add index.html
          git diff --staged --quiet || git commit -m "Update katalog produk otomatis"
          git pull --rebase || true
          git push
