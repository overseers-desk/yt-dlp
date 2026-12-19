import json
import random
import string

from .common import InfoExtractor
from ..utils import (
    ExtractorError,
    int_or_none,
    url_or_none,
)
from ..utils.traversal import traverse_obj


class StreamOriginIE(InfoExtractor):
    IE_NAME = 'streamorigin'
    _VALID_URL = r'https?://video\.playerrecord\.cfd/e/(?P<id>[\da-z]+)'
    _EMBED_REGEX = [r'(?i)<iframe[^>]+\bsrc=["\'](?P<url>https?://video\.playerrecord\.cfd/e/[\da-z]+)']
    _TESTS = [{
        'url': 'https://video.playerrecord.cfd/e/6slcqs1hzj2n',
        'info_dict': {
            'id': '6slcqs1hzj2n',
            'ext': 'mp4',
            'title': 'po261212282_Twitter_kunkunkun181_78',
            'duration': 1809,
            'thumbnail': r're:https?://.+\.jpg',
            'view_count': int,
        },
        'params': {'skip_download': 'm3u8'},
    }]

    def _download_player_data(self, video_id, note, query=None):
        webpage = self._download_webpage(
            f'https://video.playerrecord.cfd/e/{video_id}', video_id, note, query=query)
        response = self._search_json(
            r'<script[^>]+\bid=["\']so-play["\'][^>]*>', webpage, 'player data', video_id)
        if error := response.get('error'):
            raise ExtractorError(f'{self.IE_NAME} said: {error}', expected=True)
        return response['data']

    def _real_extract(self, url):
        video_id = self._match_id(url)
        data = self._download_player_data(video_id, 'Downloading player page')

        if not data.get('hls'):
            # The page's ad token is exchanged for the stream link only once the
            # page's view token has been reported, which the player does on load
            self._request_webpage(
                f'https://embedorigin.cc/app/v1/play/{video_id}/beat', video_id, 'Reporting view',
                headers={'Content-Type': 'application/json'}, data=json.dumps({
                    'session': ''.join(random.choices(string.ascii_lowercase + string.digits, k=16)),
                    'view': data['view'],
                }).encode())
            data = self._download_player_data(
                video_id, 'Downloading stream link', query={'ad': data['ad']})

        formats = self._extract_m3u8_formats(data['hls'], video_id, 'mp4', m3u8_id='hls')
        # The master playlist carries audio as a separate rendition but omits CODECS,
        # so the video variants would otherwise be taken to contain the audio
        if any(f.get('vcodec') == 'none' for f in formats):
            for f in formats:
                if f.get('vcodec') != 'none':
                    f['acodec'] = 'none'

        return {
            'id': video_id,
            'formats': formats,
            **traverse_obj(data, {
                'title': ('title', {str}),
                'duration': ('duration', {int_or_none}),
                'thumbnail': ('poster', {url_or_none}),
                'view_count': ('views', {int_or_none}),
            }),
        }
