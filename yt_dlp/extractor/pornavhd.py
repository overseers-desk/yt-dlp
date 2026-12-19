import itertools

from .common import InfoExtractor
from .streamhg import StreamHGIE
from .streamorigin import StreamOriginIE
from ..utils import ExtractorError


class PornAVHDIE(InfoExtractor):
    IE_NAME = 'pornavhd'
    _VALID_URL = r'https?://(?:www\.)?pornavhd\.com/\d{4}/\d{2}/\d{2}/(?P<id>[^/?#]+)'
    _TESTS = [{
        'url': 'https://pornavhd.com/2025/12/21/raikun325_10/',
        'info_dict': {
            'id': 'qubn7lqchtvv',
            'ext': 'mp4',
            'title': 'raikun325_10',
            'display_id': 'raikun325_10',
            'duration': 644.77,
            'thumbnail': r're:https?://.+\.jpg',
            'age_limit': 18,
        },
        'params': {'skip_download': 'm3u8'},
    }, {
        'url': 'https://pornavhd.com/2026/12/12/kunkunkun181_78/',
        'info_dict': {
            'id': '6slcqs1hzj2n',
            'ext': 'mp4',
            'title': 'kunkunkun181_78',
            'display_id': 'kunkunkun181_78',
            'duration': 1809,
            'thumbnail': r're:https?://.+\.jpg',
            'view_count': int,
            'age_limit': 18,
        },
        'params': {'skip_download': 'm3u8'},
    }, {
        'url': 'https://pornavhd.com/2026/07/25/raikun325_20/',
        'only_matching': True,
    }]

    def _real_extract(self, url):
        display_id = self._match_id(url)
        webpage = self._download_webpage(url, display_id)
        embed_url = next(itertools.chain(
            StreamHGIE._extract_embed_urls(url, webpage),
            StreamOriginIE._extract_embed_urls(url, webpage)), None)
        if not embed_url:
            raise ExtractorError('No supported video player found on this page')

        return self.url_result(
            embed_url, url_transparent=True, display_id=display_id, age_limit=18,
            title=self._og_search_title(webpage, default=None))
