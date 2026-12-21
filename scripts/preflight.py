#!/usr/bin/env python3
"""실습 전 환경 점검. 자격증명이 없어도 스택트레이스 없이 힌트와 함께 종료한다.

점검 항목:
  1. Python 3.10 이상
  2. aws CLI 설치 여부
  3. aws sts get-caller-identity (aws CLI가 있을 때만, 자격증명 누락 시 힌트)

모든 항목이 통과하면 exit 0, 하나라도 실패하면 exit 1.
"""

import shutil
import subprocess
import sys

MIN_PYTHON = (3, 10)


def check_python():
    if sys.version_info[:2] >= MIN_PYTHON:
        return True, f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    return False, f"Python {sys.version_info.major}.{sys.version_info.minor} — 3.10 이상 필요"


def check_aws():
    path = shutil.which("aws")
    if not path:
        return False, "aws CLI 없음 — 인스턴스 실습 전 설치 필요 (CloudShell 사용 시 이 항목은 생략 가능)"
    return True, f"aws CLI: {path}"


def check_identity():
    if not shutil.which("aws"):
        return None, "aws CLI가 없어서 건너뜀"
    result = subprocess.run(
        ["aws", "sts", "get-caller-identity", "--output", "text"],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        first = (result.stderr or result.stdout).strip().splitlines()[:1]
        return False, f"sts get-caller-identity 실패: {' '.join(first) or '자격증명 확인 필요'} — IAM 실습 사용자 자격증명을 설정한 뒤 다시 실행하세요"
    return True, f"sts get-caller-identity OK: {result.stdout.strip()}"


def main():
    checks = [check_python(), check_aws(), check_identity()]
    failed = False
    for ok, message in checks:
        if ok is None:
            print(f"[SKIP] {message}")
        elif ok:
            print(f"[PASS] {message}")
        else:
            failed = True
            print(f"[FAIL] {message}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
