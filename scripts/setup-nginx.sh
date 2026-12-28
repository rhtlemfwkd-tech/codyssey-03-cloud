#!/bin/sh
# 인스턴스 내부에서 실행: Nginx 설치 -> 응답 페이지 -> HTTP 200 확인.
# OS 근거: Ubuntu 22.04 LTS AMI를 선택했으므로 패키지 관리자로 apt-get을 쓴다.
# 순서: apt-get update -> nginx·curl 설치 -> 응답 페이지 작성 -> nginx 기동 -> localhost 200 확인.
# Amazon Linux 2023이면 apt-get만 dnf로 바꿔 같은 순서로 실행한다.
# 실행 출력은 docs/run-log.md §3에 원문 그대로 옮긴다.
set -eu

sudo apt-get update
sudo apt-get install -y nginx curl

sudo tee /var/www/html/index.html >/dev/null <<'HTML'
<!doctype html>
<html lang="ko">
<head><meta charset="utf-8"><title>codyssey-03-cloud</title></head>
<body><h1>codyssey-03-cloud 실습 페이지</h1></body>
</html>
HTML

sudo systemctl enable --now nginx
curl -I http://localhost
