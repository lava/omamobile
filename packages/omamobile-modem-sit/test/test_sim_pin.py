# SPDX-License-Identifier: MIT
import struct
import unittest

import env  # noqa: F401
import sim_pin
import sit

AID = bytes(range(0x10, 0x20))


class Card:
    """A made-up SIM: PIN 2468, and what each request did."""
    def __init__(self, state=2, tries=3, eid=0, card=1, extension=True, answer=None):
        self.state, self.tries, self.eid, self.card = state, tries, eid, card
        self.extension, self.answer, self.sent = extension, answer, []

    def request(self, ident, payload=b'', timeout=5):
        if ident == 0x0200:
            app = bytearray(63)
            app[0], app[1], app[3], app[59], app[60] = 2, self.state, 16, self.tries, 10
            app[4:20] = AID
            other = bytearray(63)
            other[1] = 2
            ext = bytearray(64)
            ext[47] = self.eid
            return bytes([self.card, 0, 2]) + bytes(other) + bytes(app) + (bytes(ext) if self.extension else b'')
        assert ident == 0x0201
        self.sent.append(payload)
        if self.answer:
            raise self.answer
        if payload[1:1 + payload[0]] == b'2468':
            self.state = 5
            return struct.pack('<I', 3)
        self.tries -= 1
        raise sit.ModemError(3, struct.pack('<I', self.tries))


class SimPin(unittest.TestCase):
    def test_right_pin_is_sent_once_with_stocks_layout(self):
        card = Card()
        self.assertEqual(sim_pin.tries_left(card), 3)
        sim_pin.verify(card, '2468')
        self.assertEqual(card.sent, [b'\x04' + b'2468\0\0\0\0' + b'\x10' + AID])
        self.assertEqual(12 + len(card.sent[0]), 38)

    def test_wrong_pin_is_never_retried_or_shown(self):
        card = Card()
        with self.assertRaisesRegex(RuntimeError, 'Wrong SIM PIN; 2 tries left') as caught:
            sim_pin.verify(card, '1357')
        self.assertEqual(len(card.sent), 1)
        self.assertNotIn('1357', str(caught.exception))

    def test_nothing_is_sent_when_it_must_not_be(self):
        for card, why in ((Card(eid=16), 'built-in eSIM'), (Card(extension=False), 'which slot'),
                          (Card(tries=1), 'One PIN try left'), (Card(state=5), 'it is ready'),
                          (Card(state=3), 'not asking'), (Card(card=0), 'No SIM card')):
            with self.subTest(why), self.assertRaisesRegex(RuntimeError, why):
                sim_pin.verify(card, '2468')
            self.assertEqual(card.sent, [])

    def test_malformed_pins_are_refused_here(self):
        for pin in ('', '123', '123456789', '12a4', '12 4', None, '\u0661\u0662\u0663\u0664'):
            card = Card()
            with self.subTest(pin), self.assertRaises(ValueError):
                sim_pin.verify(card, pin)
            self.assertEqual(card.sent, [])

    def test_other_failures(self):
        for answer, why in ((TimeoutError(), 'unknown'), (sit.ModemError(2, b''), 'error 2')):
            card = Card(answer=answer)
            with self.assertRaisesRegex(RuntimeError, why):
                sim_pin.verify(card, '2468')
            self.assertEqual(len(card.sent), 1)

    def test_the_request_needs_its_own_permission(self):
        with self.assertRaises(ValueError):
            sit.check(0x0201)
        with self.assertRaises(ValueError):
            sit.check(0x0201, sms=True, calls=True)
        sit.check(0x0201, pin=True)
        for ident, name in sit.NAMES.items():
            if name in ('VERIFY_SIM_PUK', 'VERIFY_SIM_PIN2', 'CHG_SIM_PIN', 'SET_FACILITY_LOCK'):
                with self.assertRaises(ValueError):
                    sit.check(ident, pin=True)


class CarrierProfile(unittest.TestCase):
    """After the unlock the modem asks once for a carrier manifest."""
    ID = 'ab' * 20

    def answer(self, *packets, seconds=.05):
        import collections
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        import carrier_manifest
        queue, sent = collections.deque(packets), []

        class Modem:
            def next_indication(self, timeout):
                return queue.popleft() if queue else None

            def request(self, ident, payload, timeout, *, manifest_reply):
                sent.append((ident, payload, manifest_reply))
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'manifests').mkdir()
            (Path(directory) / 'manifests' / self.ID).touch()
            with patch.object(carrier_manifest, 'HOST_DIRECTORY', Path(directory)):
                return carrier_manifest.answer(Modem(), self.ID, seconds), sent, carrier_manifest

    @staticmethod
    def packet(ident, *values):
        return struct.pack('<HHHH', 2, ident, 8 + 4 * len(values), 0) + struct.pack(f'<{len(values)}I', *values)

    def test_one_answer_and_the_status(self):
        ask = self.packet(0x4602)
        result, sent, module = self.answer(ask, ask, self.packet(0x4601, 0, 7))
        self.assertEqual(result, (0, 7))
        self.assertEqual(sent, [(0x4600, module.request_payload(bytes.fromhex(self.ID)), True)])

    def test_nothing_is_sent_unasked(self):
        result, sent, _ = self.answer(self.packet(0x4601, 0, 0))
        self.assertIsNone(result)
        self.assertEqual(sent, [])


if __name__ == '__main__':
    unittest.main()


class LockOff(unittest.TestCase):
    def modem(self, reply):
        from unittest.mock import patch
        import at
        sent = []

        def exchange(fd, command, timeout):
            sent.append(command)
            return command + '\r\r\n' + reply + '\r\n'
        return at, sent, (patch.object(at, 'exchange', exchange), patch.object(at, 'open_channel', lambda _: -1),
                          patch.object(at.os, 'close', lambda _: None))

    def run_with(self, reply, call):
        at, sent, patches = self.modem(reply)
        with patches[0], patches[1], patches[2]:
            return call(at), sent

    def test_state(self):
        for reply, state in (('+CLCK: 1\r\n\r\nOK', True), ('+CLCK: 0\r\n\r\nOK', False), ('ERROR', None)):
            self.assertIs(self.run_with(reply, lambda at: at.sim_lock())[0], state)

    def test_off_is_sent_once(self):
        _, sent = self.run_with('OK', lambda at: at.sim_lock_off('2468'))
        self.assertEqual(sent, ['AT+CLCK="SC",0,"2468"'])

    def test_a_refusal_never_shows_the_pin(self):
        for reply in ('+CME ERROR: 16', 'ERROR', ''):
            with self.assertRaises(RuntimeError) as caught:
                self.run_with(reply, lambda at: at.sim_lock_off('2468'))
            self.assertNotIn('2468', str(caught.exception))
