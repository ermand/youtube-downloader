# YouTube Video Downloader

A Python script to download YouTube videos using `yt-dlp`. Supports both single video downloads and batch downloads from a file containing multiple URLs.

## Installation

This project uses `uv` for dependency management. Make sure you have `uv` installed, then run:

```bash
uv sync
```

## Usage

### Download from a file containing URLs

1. Edit the `urls.txt` file and add your YouTube URLs (one per line)
2. Run the script:

```bash
uv run download_videos.py -f urls.txt
```

### Download a single video

```bash
uv run download_videos.py -u "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Options

- `-f, --file`: File containing YouTube URLs (one per line)
- `-u, --url`: Single YouTube URL to download
- `-o, --output`: Output directory (default: `downloads`)
- `-q, --quality`: Video quality (default: `best`)

### Examples

```bash
# Download from URLs file to default 'downloads' folder
uv run download_videos.py -f urls.txt

# Download to a custom directory
uv run download_videos.py -f urls.txt -o ./my_videos

# Download with specific quality
uv run download_videos.py -f urls.txt -q "720p"

# Download single video
uv run download_videos.py -u "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Quality Options

- `best` - Best available quality (default)
- `worst` - Worst available quality
- `bestvideo` - Best video quality only
- `best[height<=720]` - Best quality up to 720p
- `best[height<=480]` - Best quality up to 480p
- `best[height<=1080]` - Best quality up to 1080p
- Or any yt-dlp format selector (see [yt-dlp format selection](https://github.com/yt-dlp/yt-dlp#format-selection))

**Note**: Simple format names like "720p" may not work for all videos. Use format selectors like `best[height<=720]` for more reliable results.

## URL File Format

The URLs file should contain one YouTube URL per line:

```
# Lines starting with # are comments
https://www.youtube.com/watch?v=VIDEO_ID1
https://www.youtube.com/watch?v=VIDEO_ID2
https://youtu.be/VIDEO_ID3

# You can add comments anywhere
https://www.youtube.com/watch?v=VIDEO_ID4
```

## Features

- Downloads videos with original titles and uploader names
- Handles special characters in filenames automatically
- Continues downloading even if some videos fail
- Provides detailed progress and error reporting
- Supports comments in URL files
- Customizable output directory and video quality

## Output

Videos are saved in the format: `{Uploader} - {Title}.{ext}`

Example: `Rick Astley - Never Gonna Give You Up.mp4`

## Error Handling

- The script continues downloading even if individual videos fail
- Failed downloads are reported in the summary
- Invalid URLs or network errors are handled gracefully