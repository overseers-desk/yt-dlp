from .common import InfoExtractor
from ..utils import (
    ExtractorError,
    decode_packed_codes,
    float_or_none,
    url_or_none,
)
from ..utils.traversal import traverse_obj


class StreamHGIE(InfoExtractor):
    IE_NAME = 'streamhg'
    _VALID_URL = r'https?://recordplay\.biz/e/(?P<id>[\da-z]+)'
    _EMBED_REGEX = [r'(?i)<iframe[^>]+\bsrc=["\'](?P<url>https?://recordplay\.biz/e/[\da-z]+)']
    _TESTS = [{
        'url': 'https://recordplay.biz/e/qubn7lqchtvv',
        'info_dict': {
            'id': 'qubn7lqchtvv',
            'ext': 'mp4',
            'title': 'po251221133 @raikun325 10',
            'duration': 644.77,
            'thumbnail': r're:https?://.+\.jpg',
        },
        'params': {'skip_download': 'm3u8'},
    }]

    def _real_extract(self, url):
        video_id = self._match_id(url)
        webpage = self._download_webpage(url, video_id)
        if 'File is no longer available' in webpage:
            raise ExtractorError('This video has expired or been deleted', expected=True)

        player_js = decode_packed_codes(webpage)
        links = self._search_json(r'\blinks\s*=', player_js, 'stream links', video_id)
        headers = {'Referer': url}
        # hls4 is not used: its segments are images on a third-party CDN, with the video
        # behind a fake PNG header, and many of them are missing or empty
        for m3u8_url in traverse_obj(links, (('hls3', 'hls2'), {url_or_none})):
            formats = self._extract_m3u8_formats(
                m3u8_url, video_id, 'mp4', m3u8_id='hls', headers=headers, fatal=False)
            if formats:
                break
        else:
            raise ExtractorError(
                'The host no longer has this video\'s full streams; the copy a browser plays from '
                'is incomplete and is not supported', expected=True)

        return {
            'id': video_id,
            'title': self._html_extract_title(webpage),
            'duration': float_or_none(self._search_regex(
                r'\bduration\s*:\s*"([\d.]+)"', player_js, 'duration', fatal=False)),
            'thumbnail': self._search_regex(
                r'\bimage\s*:\s*"(https?://[^"]+)"', player_js, 'thumbnail', fatal=False),
            'formats': formats,
            'http_headers': headers,
        }
