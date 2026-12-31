# SPDX-License-Identifier: MIT
"""SIM PIN entry: one VERIFY_SIM_PIN, on the user's request only.

It goes only to a card in the tray (an embedded eSIM's profile has its own
PIN: on the Pixel 6 Pro two tries went there, device/raven/MODEM-PLAN.md),
only while that card asks for its PIN, and only with two or more tries left.
Nothing here retries. The PIN and the card's AID are never logged.
"""
import re
import struct
import time

from esim import euicc_status
from sit import ModemError

VERIFY_SIM_PIN = 0x0201
RECORD = 63
USIM, PIN_REQUIRED, READY = 2, 2, 5
WRONG_PIN = 3               # RCM_E_PASSWORD_INCORRECT


def usim(payload):
    """The USIM's application record from GET_SIM_STATUS, or None."""
    if len(payload) < 3 or payload[2] > 8 or len(payload) < 3 + payload[2] * RECORD:
        raise ValueError('Unexpected SIM status layout')
    if payload[0] != 1:
        return None
    apps = [payload[i:i + RECORD] for i in range(3, 3 + payload[2] * RECORD, RECORD)]
    return next((a for a in apps if a[0] == USIM), None)


def tries_left(client):
    """Tries left on the tray's card; raises when a PIN must not be sent."""
    return _locked(client.request(0x0200, timeout=20))[59]


def _locked(payload):
    app = usim(payload)
    if app is None:
        raise RuntimeError('No SIM card with a USIM to unlock')
    extension = euicc_status(payload)
    if extension is None:
        raise RuntimeError("The modem doesn't say which slot this SIM is in: not sending a PIN")
    if extension[0]:
        raise RuntimeError('The modem is using the built-in eSIM, not the card in the tray: not sending a PIN')
    if app[1] != PIN_REQUIRED:
        raise RuntimeError('The SIM is not asking for its PIN' + (' (it is ready)' if app[1] == READY else ''))
    if app[59] < 2:
        raise RuntimeError('One PIN try left or none: enter it in another phone '
                           '(a wrong one locks the SIM to its PUK)')
    return app


def request_body(app, pin):
    """len 38 with the header: PIN length, the PIN's ASCII digits in 8
    bytes, the AID's length and the AID in 16 (stock's BuildSimVerifyPin)."""
    if not isinstance(pin, str) or not re.fullmatch('[0-9]{4,8}', pin):
        raise ValueError('A SIM PIN is 4 to 8 digits')
    if not 1 <= app[3] <= 16:
        raise RuntimeError('Unexpected USIM identifier length')
    return (bytes([len(pin)]) + pin.encode('ascii').ljust(8, b'\0') +
            bytes([app[3]]) + bytes(app[4:4 + app[3]]).ljust(16, b'\0'))


def verify(client, pin, *, settle=10):
    """Send the PIN once. Returns once the USIM is ready; raises otherwise."""
    body = request_body(_locked(client.request(0x0200, timeout=20)), pin)
    try:
        client.request(VERIFY_SIM_PIN, body, timeout=20)
    except ModemError as error:
        if error.error != WRONG_PIN:
            raise RuntimeError(f'The modem refused the request (error {error.error}); check the tries left') from None
        left = struct.unpack_from('<I', error.payload)[0] if len(error.payload) >= 4 else None
        raise RuntimeError('Wrong SIM PIN' + ('' if left is None else f'; {left} tries left')) from None
    except TimeoutError:
        raise RuntimeError('No answer: the result is unknown; check the tries left before trying again') from None
    end = time.monotonic() + settle
    while True:
        app = usim(client.request(0x0200, timeout=20))
        if app is not None and app[1] == READY:
            return
        if time.monotonic() >= end:
            raise RuntimeError('The PIN was accepted, but the SIM is not ready yet')
        time.sleep(.5)
