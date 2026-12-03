"""Property tests for the hash-chained ledger (hypothesis).

Regression source: analysis 2026-12-03 found that editing every entry's `bits` field to 0.0
together with `bits_in` passed `verify()`. The chained hash binds only the entry body, so any
tamper class must be checked against the hashed record, not the adjacent tuple fields.
"""

from __future__ import annotations

import copy

from hypothesis import given, settings
from hypothesis import strategies as st

from hl.ledger import Ledger

entry_st = st.tuples(
    st.floats(min_value=0.0, max_value=64.0, allow_nan=False, allow_infinity=False),
    st.one_of(st.integers(), st.lists(st.integers(), max_size=4), st.text(max_size=8)),
)
# Tamper tests need at least one non-zero billed bit, otherwise zeroing the bits is a no-op.
nz_entry_st = st.tuples(
    st.floats(min_value=1e-6, max_value=64.0, allow_nan=False, allow_infinity=False),
    st.one_of(st.integers(), st.lists(st.integers(), max_size=4), st.text(max_size=8)),
)


@settings(max_examples=100)
@given(entries=st.lists(entry_st, max_size=32))
def test_untampered_ledger_always_verifies(entries):
    led = Ledger(n=1000, delta=0.05)
    for bits, verdict in entries:
        led.append(bits, verdict)
    assert led.verify()
    assert abs(led.bits_in - sum(b for b, _ in entries)) < 1e-6


@settings(max_examples=100)
@given(entries=st.lists(nz_entry_st, min_size=1, max_size=32))
def test_any_single_entry_tamper_breaks_verify(entries):
    led = Ledger(n=1000, delta=0.05)
    for bits, verdict in entries:
        led.append(bits, verdict)
    assert led.verify()
    orig = copy.deepcopy(led.entries)
    for i in range(len(entries)):
        for tampered in (
            orig[:i] + [(orig[i][0] + 0.5, orig[i][1], orig[i][2])] + orig[i + 1 :],  # bits field
            orig[:i] + [(orig[i][0], orig[i][1] + " ", orig[i][2])] + orig[i + 1 :],  # body
            orig[:i] + [(orig[i][0], orig[i][1], b"\x00" * 32)] + orig[i + 1 :],  # head
            orig[:i] + orig[i + 1 :],  # dropped entry
        ):
            led.entries = copy.deepcopy(tampered)
            assert not led.verify(), f"tamper at entry {i} not detected"
        led.entries = copy.deepcopy(orig)


@settings(max_examples=50)
@given(entries=st.lists(nz_entry_st, min_size=1, max_size=16))
def test_bit_fields_cannot_be_zeroed_with_compensated_total(entries):
    """The exact counterexample from 2026-12-03: zero every billed bits field and bits_in."""
    led = Ledger(n=1000, delta=0.05)
    for bits, verdict in entries:
        led.append(bits, verdict)
    led.entries = [(0.0, body, head) for _, body, head in led.entries]
    led.bits_in = 0.0
    assert not led.verify()


@settings(max_examples=50)
@given(entries=st.lists(nz_entry_st, min_size=1, max_size=16))
def test_bits_in_edit_breaks_verify(entries):
    led = Ledger(n=1000, delta=0.05)
    for bits, verdict in entries:
        led.append(bits, verdict)
    led.bits_in *= 0.5
    assert not led.verify()
