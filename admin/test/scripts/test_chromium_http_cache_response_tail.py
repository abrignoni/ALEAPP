"""The HTTP Cache Entries artifact reads the remote address, the leaf certificate hash and the
prefetch and truncated flags out of a pickled HttpResponseInfo, and undoes a body's encoding.

The pickles are built here the way base::Pickle writes them: every field starts on a 4-byte
boundary and a string is an int length followed by its bytes.
"""
# pylint: disable=protected-access
import gzip
import hashlib
import pathlib
import struct
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import chromiumHttpCache as cache  # noqa: E402  pylint: disable=wrong-import-position


def _pad(data):
    return data + b'\x00' * (-len(data) % 4)


def _int(value, fmt='i'):
    return _pad(struct.pack('<' + fmt, value))


def _string(data):
    return _int(len(data)) + _pad(data)


def pickle(flags, *, extra=None, certs=(b'leaf-der', b'intermediate-der'), vary=None, scts=False,
           host=b'192.0.2.10', port=443):
    """A stream 0 payload holding the fields InitFromPickle reads, in its order."""
    if extra is not None:
        flags |= 1 << 31
    body = _int(flags & 0xffffffff, 'I')
    if extra is not None:
        body += _int(extra)
    body += _int(13_000_000_000_000_000, 'q') + _int(13_000_000_001_000_000, 'q')
    body += _string(b'HTTP/1.1 200\x00content-type: image/png\x00\x00')
    if flags & cache._HAS_CERT:
        body += _int(len(certs)) + b''.join(_string(c) for c in certs)
    if flags & cache._HAS_CERT_STATUS:
        body += _int(0, 'I')
    if flags & cache._HAS_SCTS:
        body += _int(1) if scts else b''
    if flags & cache._HAS_VARY_DATA:
        body += vary
    body += _string(host) + _int(port, 'H')
    return _int(len(body), 'I') + body


VERSION = 3


class ResponseTailTest(unittest.TestCase):

    def test_address_and_leaf_hash_without_vary(self):
        info = cache._response_info(pickle(VERSION | cache._HAS_CERT | cache._HAS_CERT_STATUS))
        self.assertEqual((info['ip'], info['port']), ('192.0.2.10', 443))
        self.assertEqual(info['cert_sha256'], hashlib.sha256(b'leaf-der').hexdigest())
        self.assertEqual(info['tail_skip'], '')
        self.assertEqual(info['headers'][0], 'HTTP/1.1 200')

    def test_older_sixteen_byte_vary_digest(self):
        vary = _pad(bytes(range(0x40, 0x50)))  # first int is not a hash type
        info = cache._response_info(pickle(VERSION | cache._HAS_VARY_DATA, vary=vary))
        self.assertEqual((info['ip'], info['port']), ('192.0.2.10', 443))

    def test_typed_vary_digests(self):
        for hash_type, size in ((0, 16), (1, 32)):
            vary = _int(hash_type) + _pad(b'\xaa' * size)
            info = cache._response_info(pickle(VERSION | cache._HAS_VARY_DATA, vary=vary, host=b'2001:db8::1'))
            self.assertEqual((info['ip'], info['port']), ('2001:db8::1', 443), hash_type)

    def test_sixteen_byte_digest_starting_with_a_hash_type_value(self):
        vary = _pad(b'\x00\x00\x00\x00' + b'\xbb' * 12)
        info = cache._response_info(pickle(VERSION | cache._HAS_VARY_DATA, vary=vary))
        self.assertEqual((info['ip'], info['port']), ('192.0.2.10', 443))

    def test_scts_blank_the_address_and_keep_the_times(self):
        info = cache._response_info(pickle(VERSION | cache._HAS_CERT | cache._HAS_SCTS, scts=True))
        self.assertEqual((info['ip'], info['port']), ('', ''))
        self.assertEqual(info['cert_sha256'], hashlib.sha256(b'leaf-der').hexdigest())
        self.assertIn('signed certificate timestamps', info['tail_skip'])
        self.assertNotEqual(info['response_time'], '')

    def test_extra_flags_word_with_original_response_time(self):
        data = pickle(VERSION, extra=cache._ORIGINAL_RESPONSE_TIME)
        # the original response time follows the response time
        data = data[:4 + 4 + 4 + 16] + _int(13_000_000_002_000_000, 'q') + data[4 + 4 + 4 + 16:]
        data = _int(len(data) - 4, 'I') + data[4:]
        info = cache._response_info(data)
        self.assertEqual((info['ip'], info['port']), ('192.0.2.10', 443))
        self.assertEqual(info['extra'], cache._ORIGINAL_RESPONSE_TIME)

    def test_flags_are_kept(self):
        flags = VERSION | cache._UNUSED_SINCE_PREFETCH | cache._TRUNCATED
        info = cache._response_info(pickle(flags))
        self.assertTrue(info['flags'] & cache._UNUSED_SINCE_PREFETCH)
        self.assertTrue(info['flags'] & cache._TRUNCATED)

    def test_short_tail_blanks_only_the_address(self):
        data = pickle(VERSION)[:-6]
        info = cache._response_info(data[:4] + data[4:])
        self.assertEqual(info['ip'], '')
        self.assertTrue(info['tail_skip'])
        self.assertNotEqual(info['request_time'], '')


class BodyTest(unittest.TestCase):
    PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 32

    def test_gzip_body_is_decoded(self):
        body, note = cache._decoded_body(gzip.compress(self.PNG), 0, ['HTTP/1.1 200', 'Content-Encoding: gzip'])
        self.assertEqual((body, note), (self.PNG, ''))

    def test_undecodable_body_is_kept_as_stored(self):
        body, note = cache._decoded_body(b'not gzip', 0, ['HTTP/1.1 200', 'content-encoding: gzip'])
        self.assertEqual(body, b'not gzip')
        self.assertIn('gzip did not decode', note)

    def test_media_type_prefers_the_bytes(self):
        self.assertEqual(cache._media_type('text/html', self.PNG), 'image/png')
        self.assertEqual(cache._media_type('text/html', b'<html>'), '')

    def test_a_content_type_alone_is_not_media(self):
        self.assertEqual(cache._media_type('image/gif', b'{"error": "not found"}'), '')

    def test_html_with_an_inline_svg_is_not_an_svg(self):
        page = b'<!DOCTYPE html><html><body><svg viewBox="0 0 1 1"></svg></body></html>'
        self.assertEqual(cache._media_type('image/svg+xml', page), '')

    def test_svg_after_several_instructions_and_comments(self):
        svg = (b'<?xml version="1.0"?>\n<?xml-stylesheet href="a.css"?>\n<!-- c -->'
               b'<!DOCTYPE svg [<!ENTITY a "b">]>\n<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.assertEqual(cache._media_type('image/svg+xml', svg), 'image/svg+xml')

    def test_a_comment_with_an_apostrophe_inside_the_doctype_subset(self):
        svg = b"<!DOCTYPE svg [<!-- it's a note --><!ENTITY a 'b'>]><svg xmlns='http://www.w3.org/2000/svg'/>"
        self.assertEqual(cache._media_type('image/svg+xml', svg), 'image/svg+xml')

    def test_a_bracket_inside_a_quoted_doctype_id(self):
        svg = b'<!DOCTYPE svg SYSTEM "http://example.test/a[1].dtd"><svg xmlns="http://www.w3.org/2000/svg"/>'
        self.assertEqual(cache._media_type('image/svg+xml', svg), 'image/svg+xml')

    def test_many_empty_gzip_members_are_kept_as_stored(self):
        import time  # pylint: disable=import-outside-toplevel
        body = gzip.compress(b'') * 20000
        start = time.monotonic()
        kept, note = cache._decoded_body(body, 0, ['HTTP/1.1 200', 'content-encoding: gzip'])
        self.assertLess(time.monotonic() - start, 2)
        self.assertIs(kept, body)
        self.assertIn('did not decode', note)

    def test_repeated_comments_do_not_stall_the_svg_check(self):
        import time  # pylint: disable=import-outside-toplevel
        start = time.monotonic()
        self.assertEqual(cache._media_type('image/svg+xml', b'<!---->' * 9000 + b'x'), '')
        self.assertLess(time.monotonic() - start, 2)

    def test_every_gzip_member_is_decoded(self):
        body = gzip.compress(self.PNG[:20]) + gzip.compress(self.PNG[20:])
        self.assertEqual(cache._decoded_body(body, 0, ['HTTP/1.1 200', 'content-encoding: gzip']), (self.PNG, ''))

    def test_an_unfinished_gzip_stream_is_kept_as_stored(self):
        cut = gzip.compress(self.PNG * 50)[:-12]
        body, note = cache._decoded_body(cut, 0, ['HTTP/1.1 200', 'content-encoding: gzip'])
        self.assertIs(body, cut)
        self.assertIn('did not decode', note)

    def test_a_body_that_expands_past_the_limit_is_kept_as_stored(self):
        import zlib  # pylint: disable=import-outside-toplevel
        compressor = zlib.compressobj(9, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
        bomb = compressor.compress(b'\x00' * (cache._MAX_DECODED + 1024)) + compressor.flush()
        body, note = cache._decoded_body(bomb, 0, ['HTTP/1.1 200', 'content-encoding: gzip'])
        self.assertIs(body, bomb)
        self.assertIn('size limit', note)

    def test_svg_and_transport_stream_are_checked_by_their_bytes(self):
        self.assertEqual(cache._media_type('image/svg+xml', b'<?xml version="1.0"?><svg/>'), 'image/svg+xml')
        self.assertEqual(cache._media_type('image/svg+xml', b'<html>'), '')
        stream = (b'\x47' + b'\x00' * 187) * 2
        self.assertEqual(cache._media_type('video/mp2t', stream), 'video/mp2t')
        self.assertEqual(cache._media_type('video/mp2t', b'\x00' * 400), '')


if __name__ == '__main__':
    unittest.main()
