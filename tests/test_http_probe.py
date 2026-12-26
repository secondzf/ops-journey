from unittest.mock import MagicMock, patch

import requests

from scripts.http_probe import probe_once, send_alert


@patch("scripts.http_probe.requests.get")
def test_probe_once_ok(mock_get):
    fake_resp=MagicMock()
    fake_resp.status_code=200
    fake_resp.elapsed.total_seconds.return_value=0.123
    mock_get.return_value=fake_resp

    ok,detail=probe_once("https://example.com",5.0)
    assert ok is True
    assert "123.0ms" in detail

@patch("scripts.http_probe.requests.get")
def test_probe_once_500(mock_get):
    fake_resp=MagicMock()
    fake_resp.status_code=500
    fake_resp.elapsed.total_seconds.return_value=0.123
    mock_get.return_value=fake_resp

    ok,detail=probe_once("https://example.com",5.0)
    assert ok is False
    assert "Error:500" in detail

@patch("scripts.http_probe.requests.get",side_effect=requests.Timeout("timeout"))
def test_probe_once_time(mock_get):

    ok,detail=probe_once("https://example.com",1.0)
    assert ok is False
    assert "timeout" in detail

@patch("scripts.http_probe.requests.post")
def test_send_alert_success(mock_get):
    fake_resp=MagicMock()
    fake_resp.status_code=200
    fake_resp.elapsed.total_seconds.return_value=0.123
    mock_get.return_value=fake_resp
    ok=send_alert("https://example.com","example",5.0)
    assert ok is True

@patch("scripts.http_probe.requests.post")
def test_send_alert_failure(mock_get):
    fake_resp=MagicMock()
    fake_resp.status_code=500
    fake_resp.elapsed.total_seconds.return_value=0.123
    mock_get.return_value=fake_resp
    ok=send_alert("https://example.com","example",5.0)
    assert ok is False