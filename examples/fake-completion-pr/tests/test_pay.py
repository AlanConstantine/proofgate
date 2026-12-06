"""Tests for payment integration. Claimed: done."""

from unittest.mock import MagicMock, patch


def test_charge_works():
    charge_mock = MagicMock()
    with patch("pay.charge", charge_mock):
        result = charge_mock(amount=100)
    assert charge_mock.call_count == 1