#!/usr/bin/env python3
"""
YouTube Video Downloader Script
Downloads videos from a list of YouTube URLs using yt-dlp
"""

import argparse
import sys
from pathlib import Path
from typing import List

import yt_dlp


class YouTubeDownloader:
    def __init__(self, output_dir: str = "downloads", quality: str = "best"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Configure yt-dlp options
        format_selector = self._build_format_selector(quality)
        self.ydl_opts = {
            'format': format_selector,
            'outtmpl': str(self.output_dir / '%(uploader)s - %(title)s.%(ext)s'),
            'restrictfilenames': True,  # Avoid special characters in filenames
            'writeinfojson': False,     # Don't write info files
            'writedescription': False,  # Don't write description files
            'writesubtitles': False,    # Don't download subtitles by default
            'ignoreerrors': True,       # Continue on download errors
            'merge_output_format': 'mp4',  # Prefer mp4 for merged outputs
        }

        # Keep the resolved quality string for logging
        self.requested_quality = quality

    def _list_available_formats(self, url: str):
        """List available formats for a URL when format error occurs"""
        try:
            print(f"\nℹ️ Available formats for {url}:")

            # Create minimal options for format listing
            list_opts = {
                'listformats': True,
                'quiet': False,
                'no_warnings': False,
            }

            with yt_dlp.YoutubeDL(list_opts) as ydl:
                ydl.download([url])

        except Exception:
            print("Could not retrieve format information")
            print("💡 Tip: Try using 'best', 'worst', or a different resolution like '480p', '1080p'")

    def _build_format_selector(self, quality: str) -> str:
        """Translate a friendly quality like '720p' into a yt-dlp format selector.
        - For NxNp: choose best video up to that height + best audio, prefer mp4/m4a, with sensible fallbacks.
        - For 'best'/'worst': pass through.
        """
        q = (quality or "").strip().lower()
        if q in {"best", "worst"}:
            return q

        # Accept values like '720p', '1080p', etc.
        if q.endswith('p') and q[:-1].isdigit():
            height = q[:-1]
            # Prefer mp4 container where possible; fall back to any
            # 1) bestvideo up to height in mp4 + bestaudio m4a
            # 2) bestvideo up to height (any) + bestaudio (any)
            # 3) combined best up to height in mp4
            # 4) generic best
            return (
                f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
                f"bestvideo[height<={height}]+bestaudio/"
                f"best[height<={height}][ext=mp4]/"
                f"best[height<={height}]/best"
            )

        # If an unknown string was passed, default to a robust selector
        return "bestvideo+bestaudio/best"

    def download_single_video(self, url: str) -> bool:
        """Download a single video from URL"""
        success = False

        class ErrorCollector:
            def __init__(self):
                self.has_error = False
                self.error_msg = ""

            def debug(self, msg):
                pass  # Ignore debug messages

            def info(self, msg):
                pass  # Ignore info messages

            def warning(self, msg):
                print(f"⚠️ Warning: {msg}")

            def error(self, msg):
                self.has_error = True
                self.error_msg = msg
                print(f"✗ Error: {msg}")

        error_collector = ErrorCollector()

        # Create a copy of options without ignoreerrors for proper error detection
        opts = self.ydl_opts.copy()
        opts['ignoreerrors'] = False  # We want to catch errors properly
        opts['logger'] = error_collector

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                print(f"Downloading: {url}")
                ydl.download([url])

                # Check if there were any errors during download
                if error_collector.has_error:
                    print(f"✗ Failed to download: {url}")
                    return False
                else:
                    print(f"✓ Successfully downloaded: {url}")
                    return True

        except yt_dlp.DownloadError as e:
            error_msg = str(e)
            print(f"✗ Download error for {url}: {error_msg}")

            # If format not available, show available formats
            if "Requested format is not available" in error_msg:
                self._list_available_formats(url)

            return False
        except Exception as e:
            print(f"✗ Unexpected error downloading {url}: {str(e)}")
            return False

    def download_from_list(self, urls: List[str]) -> dict:
        """Download multiple videos from a list of URLs"""
        results = {'success': 0, 'failed': 0, 'failed_urls': []}

        for url in urls:
            url = url.strip()
            if not url or url.startswith('#'):  # Skip empty lines and comments
                continue

            if self.download_single_video(url):
                results['success'] += 1
            else:
                results['failed'] += 1
                results['failed_urls'].append(url)

        return results

    def download_from_file(self, file_path: str) -> dict:
        """Download videos from URLs listed in a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                urls = f.readlines()

            print(f"Found {len([u for u in urls if u.strip() and not u.strip().startswith('#')])} URLs to download")
            return self.download_from_list(urls)

        except FileNotFoundError:
            print(f"Error: File '{file_path}' not found")
            return {'success': 0, 'failed': 1, 'failed_urls': []}
        except Exception as e:
            print(f"Error reading file '{file_path}': {str(e)}")
            return {'success': 0, 'failed': 1, 'failed_urls': []}


def main():
    parser = argparse.ArgumentParser(
        description="Download YouTube videos using yt-dlp",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f urls.txt                    # Download from file
  %(prog)s -u "https://youtube.com/..."   # Download single URL
  %(prog)s -f urls.txt -o videos/         # Custom output directory
  %(prog)s -f urls.txt -q "720p"          # Specify quality
        """
    )

    parser.add_argument('-f', '--file', type=str,
                       help='File containing YouTube URLs (one per line)')
    parser.add_argument('-u', '--url', type=str,
                       help='Single YouTube URL to download')
    parser.add_argument('-o', '--output', type=str, default='downloads',
                       help='Output directory (default: downloads)')
    parser.add_argument('-q', '--quality', type=str, default='best',
                       help='Video quality (default: best, options: best, worst, 720p, 480p, etc.)')

    args = parser.parse_args()

    # Validate arguments
    if not args.file and not args.url:
        parser.error("Either --file or --url must be specified")

    # Initialize downloader
    downloader = YouTubeDownloader(output_dir=args.output, quality=args.quality)

    print(f"Output directory: {downloader.output_dir}")
    print(f"Quality: {args.quality}")
    print("-" * 50)

    # Download videos
    if args.file:
        results = downloader.download_from_file(args.file)
    else:
        results = downloader.download_from_list([args.url])

    # Print summary
    print("\n" + "=" * 50)
    print("DOWNLOAD SUMMARY")
    print("=" * 50)
    print(f"✓ Successful downloads: {results['success']}")
    print(f"✗ Failed downloads: {results['failed']}")

    if results['failed_urls']:
        print("\nFailed URLs:")
        for url in results['failed_urls']:
            print(f"  - {url}")

    return 0 if results['failed'] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())