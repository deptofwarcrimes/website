#!/usr/bin/env python3
"""Collect timestamped public social signals for the static social dashboard."""
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'docs' / 'social-pulse.json'
HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; SocialPulse/1.0; +https://deptofwarcrimes.net)'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15) as response:
        return response.read(2_000_000).decode('utf-8')


def get_json(url):
    return json.loads(get(url))


def item(title, url):
    return {'title': str(title).strip()[:170], 'url': url}


class VideoChart(HTMLParser):
    def __init__(self):
        super().__init__(); self.video = None; self.capture = False; self.parts = []; self.items = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'tr' and re.fullmatch(r'video-[\w-]{11}', attrs.get('id', '')):
            self.video = attrs['id'][6:]
        elif self.video and tag == 'span' and 'line-clamp-2' in attrs.get('class', '').split():
            self.capture = True; self.parts = []

    def handle_data(self, data):
        if self.capture: self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'span' and self.capture:
            title = ''.join(self.parts).strip()
            if title: self.items.append(item(title, 'https://www.youtube.com/watch?v=' + self.video))
            self.capture = False
        elif tag == 'tr': self.video = None


def collect():
    now = datetime.now(UTC)
    try: previous = json.loads(OUTPUT.read_text(encoding='utf-8'))
    except (OSError, ValueError): previous = {}
    result = previous if isinstance(previous, dict) else {}

    def save(name, loader):
        try:
            timestamp, entries = loader()
            if not entries or timestamp > now + timedelta(minutes=5) or now - timestamp > timedelta(hours=6):
                raise ValueError('empty or stale feed')
            result[name] = {'updated': timestamp.isoformat(), 'items': entries[:5]}
            print(name, len(entries), timestamp.isoformat())
        except Exception as error:
            print(f'{name}: {error}', file=sys.stderr)

    def x_feed():
        data = get_json('https://x-trends-api.trendingusa.com/trends?date=' + now.date().isoformat())
        batch = max(data['batches'], key=lambda b: b['captured_at'])
        timestamp = datetime.fromtimestamp(batch['captured_at'] / 1000, UTC)
        return timestamp, [item(t['trend_text'], 'https://x.com/search?q=' + urllib.parse.quote(t['trend_text'])) for t in batch['trends'] if t.get('trend_text')]

    def youtube():
        html = get('https://vidiq.com/youtube-trends/')
        match = re.search(r'Updated(?:<!--.*?-->\s*)*\s*<time\s+dateTime="([^"]+)"', html)
        if not match: raise ValueError('chart timestamp not found')
        timestamp = datetime.fromisoformat(match.group(1).replace('Z', '+00:00'))
        parser = VideoChart(); parser.feed(html)
        return timestamp, parser.items

    def bluesky():
        data = get_json('https://api.bsky.app/xrpc/app.bsky.unspecced.getTrendingTopics?limit=8')
        return now, [item(t.get('displayName') or t['topic'], 'https://bsky.app/search?q=' + urllib.parse.quote(t.get('topic') or t['displayName'])) for t in data['topics']]

    def mastodon():
        data = get_json('https://mastodon.social/api/v1/trends/tags?limit=8')
        return now, [item('#' + t['name'].lstrip('#'), 'https://mastodon.social/tags/' + urllib.parse.quote(t['name'].lstrip('#'))) for t in data]

    def reddit():
        data = get_json('https://www.reddit.com/r/popular.json?limit=8&raw_json=1')
        return now, [item(t['data']['title'], 'https://www.reddit.com' + t['data']['permalink']) for t in data['data']['children'] if t['data'].get('title') and str(t['data'].get('permalink', '')).startswith('/r/')]

    for name, loader in [('x', x_feed), ('youtube', youtube), ('bluesky', bluesky), ('mastodon', mastodon), ('reddit', reddit)]: save(name, loader)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


if __name__ == '__main__': collect()
