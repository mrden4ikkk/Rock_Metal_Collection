#!/usr/bin/env python3
"""Download authorized audio from an Excel music list using yt-dlp on Ubuntu."""
import argparse
import csv
import re
import time
from pathlib import Path

import openpyxl
import yt_dlp


def safe_name(text):
    text = re.sub(r'[\\/:*?"<>|\x00-\x1f]', '_', str(text)).strip().rstrip('.')
    return text[:100] or 'Unknown'


def main():
    parser = argparse.ArgumentParser(description='Download authorized tracks from Excel')
    parser.add_argument('--excel', default='rock_metal_collection.xlsx')
    parser.add_argument('--output', default='Rock_Metal_Collection')
    parser.add_argument('--limit', type=int, default=0, help='0 means all songs')
    parser.add_argument('--delay', type=float, default=2)
    args = parser.parse_args()
    if args.limit < 0 or args.delay < 0:
        parser.error('limit and delay must be nonnegative')
    source = Path(args.excel)
    if not source.is_file():
        parser.error(f'Excel file not found: {source}')
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(source, read_only=True, data_only=True)
    ws = wb['Песни'] if 'Песни' in wb.sheetnames else wb.active
    songs = [(str(r[1]).strip(), str(r[2]).strip()) for r in ws.iter_rows(min_row=2, values_only=True) if len(r) >= 3 and r[1] and r[2]]
    wb.close()
    if args.limit:
        songs = songs[:args.limit]
    print(f'Songs in queue: {len(songs)}')
    log = out / 'download_log.csv'
    with log.open('a', encoding='utf-8', newline='') as fp:
        writer = csv.writer(fp)
        if log.stat().st_size == 0:
            writer.writerow(['artist', 'song', 'status', 'details'])
        for index, (artist, song) in enumerate(songs, 1):
            folder = out / safe_name(artist)
            folder.mkdir(exist_ok=True)
            filename = safe_name(song)
            final = folder / (filename + '.mp3')
            if final.exists() and final.stat().st_size > 0:
                print(f'[{index}/{len(songs)}] SKIP: {artist} - {song}')
                writer.writerow([artist, song, 'skipped', 'already exists'])
                fp.flush()
                continue
            print(f'[{index}/{len(songs)}] {artist} - {song}')
            options = {
                'format': 'bestaudio/best',
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
                'outtmpl': str(folder / (filename + '.%(ext)s')),
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
                'retries': 3,
                'fragment_retries': 3,
            }
            try:
                with yt_dlp.YoutubeDL(options) as ydl:
                    result = ydl.extract_info('ytsearch1:' + artist + ' - ' + song + ' official audio', download=False)
                    entries = (result or {}).get('entries') or []
                    if not entries:
                        raise RuntimeError('no search results')
                    match = entries[0]
                    found = match.get('title', '')
                    print('  Found:', found)
                    # Search is approximate: do not silently substitute a different recording.
                    print('  Automatic download:', found)
                    #answer = input('  Download this result? [y/N/q]: ').strip().lower()
                    #if answer == 'q':
                        #print('Stopped by user.'); break
                    #if answer != 'y':
                        #writer.writerow([artist, song, 'skipped', found]); fp.flush(); continue
                    url = match.get('webpage_url') or match.get('url')
                    if not url:
                        raise RuntimeError('missing video URL')
                    ydl.download([url])
                writer.writerow([artist, song, 'downloaded', found])
            except Exception as exc:
                print('  Error:', exc)
                writer.writerow([artist, song, 'error', str(exc)[:300]])
            fp.flush()
            time.sleep(args.delay)
    print('Done. Log:', log)

if __name__ == '__main__':
    main()
