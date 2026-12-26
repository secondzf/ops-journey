import argparse
import logging
import os
import sys
import time
from logging.handlers import RotatingFileHandler

import requests
from dotenv import load_dotenv


def setup_logger(log_file: str) -> logging.Logger:
    logger = logging.getLogger("http_probe")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)

    fh = RotatingFileHandler(
        log_file, maxBytes=1024 * 1024, backupCount=3, encoding="utf-8"
    )
    fh.setFormatter(fmt)

    if not logger.handlers:
        logger.addHandler(sh)
        logger.addHandler(fh)
    return logger


def probe_once(url: str, timeout: float) -> tuple[bool, str]:
    try:
        resp = requests.get(url, timeout=timeout)
        latency_ms = resp.elapsed.total_seconds() * 1000
        status = resp.status_code
        if 200 <= status < 400:
            return True, f"OK! time cost:{latency_ms:.1f}ms"
        return False, f"Status Code Error:{status}"
    except requests.RequestException as e:
        return False, str(e)

def send_alert(webhook_url:str,message:str,timeout:float=5.0) ->bool:
    try:
        resp=requests.post(webhook_url,json={"text":message},timeout=timeout)
        return 200<=resp.status_code<400
    except requests.RequestException:
        return False

def main() -> None:
    parser = argparse.ArgumentParser(description="Network Probe")
    parser.add_argument("url", help="Necessary URL to Probe")
    parser.add_argument("-n", "--attempts", type=int, default=5)
    parser.add_argument("-t", "--timeout", type=float, default=5.0)
    parser.add_argument("--log_file", default="/tmp/http_probe.log", help="Path of Logs")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    fail_times = 0
    for i in range(1, args.attempts + 1):
        res, message = probe_once(args.url, args.timeout)
        if res:
            fail_times = 0
            logger.info(f"round:{i};result:{res};detail:{message}")
        else:
            fail_times += 1
            logger.warning(f"round:{i};result:{res};detail:{message}")

        if fail_times >= 3 or fail_times == args.attempts:
            load_dotenv()
            webhook_url=os.getenv("WEBHOOK_URL")
            alert_msg=f"[ALERT] Fail times achieve:{fail_times}"
            if webhook_url:
                flag=send_alert(webhook_url,alert_msg)
                if flag:
                    logger.info("post success")
                else:
                    logger.warning("post failed")
            logger.error(alert_msg)
            sys.exit(1)

        if i < args.attempts:
            time.sleep(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
