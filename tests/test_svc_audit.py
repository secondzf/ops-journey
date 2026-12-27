import subprocess
from unittest.mock import MagicMock, patch

from scripts.svc_audit import check_service


@patch("scripts.svc_audit.subprocess.run")
def test_check_service_pass(mock_run):
    fake_resp = MagicMock()
    fake_resp.stdout = "OK: latency=42ms status=200"
    mock_run.return_value = fake_resp

    ok, latency = check_service(["echo", "test"])
    assert ok is True
    assert latency == 42


@patch("scripts.svc_audit.subprocess.run")
def test_check_service_fail_output(mock_run):
    fake_resp = MagicMock()
    fake_resp.stdout = "FAIL: timeout"
    mock_run.return_value = fake_resp

    ok, latency = check_service(["echo", "test"])
    assert ok is False
    assert latency == 0


@patch(
    "scripts.svc_audit.subprocess.run",
    side_effect=subprocess.TimeoutExpired(cmd=["echo"], timeout=5),
)
def test_check_service_timeout(mock_run):
    ok, latency = check_service(["echo", "test"])
    assert ok is False
    assert latency == 0
