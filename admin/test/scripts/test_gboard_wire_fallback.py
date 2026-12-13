"""The text of a Gboard training cache payload is read by walking its fields.

The decoder in scripts/blackboxprotobuf guesses what a field it has no type for holds. On
Magnet 2022 CTF Android-001 a failed guess made it raise DecodeError("Invalid Message Length")
on a well-formed payload. On others it filed part of the repeated field 2 under a second key,
'2-1', because their unnamed fields did not fit the types it had guessed, so reading '2' returned
fewer items than the payload holds. The walk reads field 7 > 2 > 1 by wire type and skips the rest.

These tests use built payloads, none of them taken from an image.
"""
import pathlib
import random
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import blackboxprotobuf  # pylint: disable=wrong-import-position
from scripts.artifacts.gboard import (  # pylint: disable=wrong-import-position
    _events_trainingcache2, _recover_trainingcache2, _wire_fields, _DECODE_ERRORS)

TYPEDEF = {'7': {'type': 'message', 'name': '', 'message_typedef': {
    '2': {'type': 'message', 'name': '', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}}}}}


def _varint(number):
    out = b''
    while True:
        low = number & 0x7f
        number >>= 7
        out += bytes([low | (0x80 if number else 0)])
        if not number:
            return out


def _field(number, wire, payload):
    key = _varint((number << 3) | wire)
    if wire == 2:
        return key + _varint(len(payload)) + payload
    return key + payload


def _text_payload(*texts):
    '''Field 7 holding one field-2 item per text, each with the text in field 1.'''
    items = b''.join(_field(2, 2, _field(1, 2, text)) for text in texts)
    return _field(7, 2, items)


# Word items carry extra fields (3, 3, 3, 4) that the space items between them do not. The decoder
# returns some of the word items under the key '2-1' instead of '2'. The words are made up. The
# payload holds ten items: "paper", "window", "sky", "sky", "paper", each followed by a space.
DROPPED_WORDS = bytes.fromhex(
    '3ae80112260a05706170657210011a036161611a0262621a0463636363220c6dce2e55b2ddff3f12a504f812050a01'
    '20100112270a0677696e646f7710011a036161611a0262621a0463636363220c134ce0cee08d4b00d097016012050a'
    '0120100112240a03736b7910011a036161611a0262621a0463636363220c2a111acd5db206efa1215d5c12050a0120'
    '100112240a03736b7910011a036161611a0262621a0463636363220c56939658f720f35e176e3e7e12050a01201001'
    '12260a05706170657210011a036161611a0262621a0463636363220ccf71566b6480b9aff03f6b7b12050a01201001')

# Well-formed protobuf: unrelated fields (one an empty field 10, one a field 10 of random bytes)
# before a text payload for "hello". On the vendored decoder this raises
# DecodeError("Invalid Message Length"), the error the ALEAPP log shows for Android-001.
REJECTED = bytes.fromhex('52005209b022a5c2cffde436504a041a0220e31a0416a289d43a0912070a0568656c6c6f')


class TestWireFields(unittest.TestCase):

    def test_reads_every_wire_type_it_can_skip(self):
        buf = (_field(1, 0, _varint(300)) + _field(2, 1, b'12345678') + _field(3, 2, b'abc')
               + _field(4, 5, b'1234'))
        self.assertEqual(list(_wire_fields(buf)),
                         [(1, 0, None), (2, 1, None), (3, 2, b'abc'), (4, 5, None)])

    def test_a_malformed_field_raises_after_the_fields_before_it(self):
        seen = []
        with self.assertRaises(ValueError):
            for number, _, _ in _wire_fields(_field(1, 0, _varint(1)) + b'\x12\x10ab'):
                seen.append(number)
        self.assertEqual(seen, [1])

    def test_cut_off_varint_group_and_field_zero_raise(self):
        for bad in (b'\x08\x80', _field(1, 3, b''), b'\x00\x01', _field(1, 5, b'123')):
            with self.assertRaises(ValueError, msg=bad.hex()):
                list(_wire_fields(bad))


class TestRecover(unittest.TestCase):

    def test_recovers_the_text_of_a_payload_the_decoder_rejects(self):
        self.assertEqual(_recover_trainingcache2(REJECTED), {'7': {'2': [{'1': b'hello'}]}})

    def test_recovers_every_item_of_a_payload_the_decoder_under_reads(self):
        data = _recover_trainingcache2(DROPPED_WORDS)
        self.assertEqual(len(data['7']['2']), 10)
        self.assertEqual(b''.join(item['1'] for item in data['7']['2']), b'paper window sky sky paper ')

    def test_items_keep_their_order(self):
        data = _recover_trainingcache2(_text_payload(b'one', b'two', b'three'))
        self.assertEqual([item['1'] for item in data['7']['2']], [b'one', b'two', b'three'])

    def test_text_before_a_malformed_field_is_kept(self):
        data = _recover_trainingcache2(_text_payload(b'kept') + b'\x12\x40short')
        self.assertEqual(data, {'7': {'2': [{'1': b'kept'}]}})

    def test_nothing_recovered_from_a_cut_off_field_7(self):
        self.assertEqual(_recover_trainingcache2(b'\x3a\x10\x12\x02\x0a'), {})

    def test_nothing_recovered_from_non_protobuf_or_non_bytes(self):
        self.assertEqual(_recover_trainingcache2(b'\xff\xff\xff'), {})
        self.assertEqual(_recover_trainingcache2(None), {})
        self.assertEqual(_recover_trainingcache2('text'), {})

    def test_agrees_with_the_decoder_on_payloads_it_decodes(self):
        rng = random.Random(7)
        compared = 0
        for _ in range(3000):
            noise = b''
            for _ in range(rng.randint(0, 3)):
                number = rng.choice([1, 3, 4, 5, 6, 8])
                if rng.random() < 0.5:
                    noise += _field(number, 0, _varint(rng.getrandbits(32)))
                else:
                    noise += _field(number, 2, bytes(rng.choice(b'abc xyz') for _ in range(rng.randint(0, 6))))
            texts = [bytes(rng.choice(b'hello wrd') for _ in range(rng.randint(0, 8)))
                     for _ in range(rng.randint(1, 3))]
            blob = noise + _text_payload(*texts)
            try:
                decoded, _ = blackboxprotobuf.decode_message(blob, TYPEDEF)
            except _DECODE_ERRORS:
                continue
            items = decoded['7']['2']
            items = items if isinstance(items, list) else [items]
            expected = [item['1'] for item in items]
            recovered = _recover_trainingcache2(blob)
            self.assertEqual([item['1'] for item in recovered['7']['2']], expected, blob.hex())
            compared += 1
        self.assertGreater(compared, 1000)


class TestEventsTrainingcache2(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _cache2(self, payloads):
        path = pathlib.Path(self.tmpdir) / 'trainingcache2.db'
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE training_input_events_table (_id INTEGER, _payload BLOB, f2 TEXT, f4 TEXT, '
                   'f5 TEXT, f9 INTEGER)')
        for number, payload in enumerate(payloads, 1):
            db.execute('INSERT INTO training_input_events_table VALUES (?, ?, "app", "box", "id", 1700000000000)',
                       (number, payload))
        db.commit()
        db.close()
        return str(path)

    def test_a_rejected_payload_reports_its_text_and_keeps_its_other_columns(self):
        events = _events_trainingcache2(self._cache2([_text_payload(b'first'), REJECTED, _text_payload(b'third')]))
        self.assertEqual([(event.id, event.text) for event in events],
                         [(1, 'first'), (2, 'hello'), (3, 'third')])
        self.assertEqual((events[1].app, events[1].textbox_name, events[1].textbox_id), ('app', 'box', 'id'))

    def test_a_payload_the_decoder_under_reads_is_reported_in_full(self):
        events = _events_trainingcache2(self._cache2([DROPPED_WORDS]))
        self.assertEqual(events[0].text, 'paper window sky sky paper ')

    def test_a_payload_with_no_recoverable_text_is_still_reported_blank(self):
        events = _events_trainingcache2(self._cache2([b'\x3a\x10\x12\x02\x0a', _text_payload(b'after')]))
        self.assertEqual([(event.id, event.text) for event in events], [(1, ''), (2, 'after')])

    def test_text_read_before_damage_is_kept_and_logged(self):
        with mock.patch('scripts.artifacts.gboard.logfunc') as log:
            events = _events_trainingcache2(self._cache2([_text_payload(b'kept') + b'\x12\x40short',
                                                          _text_payload(b'whole')]))
        self.assertEqual([event.text for event in events], ['kept', 'whole'])
        self.assertEqual(log.call_count, 1)
        self.assertIn('row 1 ', log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
