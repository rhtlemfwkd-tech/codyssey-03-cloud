# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

delegated: 정적 HTML/CSS/JavaScript 단일 파일 (2차 교육 페이지와 같은 배포·구조 계승, 사용자 승인)

## Users

코디세이 수강생과 과제 평가자. 클라우드 실습에서 어떤 판단을 했고, 그 판단의 근거·한계·정리 책임이 무엇인지 이해하는 것이 목적이다. (교육 페이지 한정이며, 본체는 AWS 실습 기록이다.)

## Product Purpose

IAM 실습 사용자 전환, EC2·키페어·보안 그룹 구성, nginx 내부 응답 확인, 환경변수 AI API 호출, 정지와 재시작, 자원 정리와 과금 확인이라는 실습 판단을 인터랙티브 결정 지도와 퀴즈로 설명하는 단일 HTML 페이지이다. 완료 여부를 나열하는 요약이 아니라, 각 판단의 문제·제약·결정·한계를 확인하게 한다.

## Operating Context

- 소스: docs/education/index.html
- 배포: Pages 활성화는 사용자가 GitHub 설정에서 수행한다. 배포 구조는 2차와 같게 메인 브랜치의 /docs 폴더이며, 예정 URL은 https://rhtlemfwkd-tech.github.io/codyssey-03-cloud/education/ 이다.
- 근거 문서: README.md, docs/run-log.md, docs/cleanup-checklist.md, docs/troubleshooting.md
- 실습 사실: 리전은 서울 ap-northeast-2에서 시드니 ap-southeast-2로 변경, 인스턴스는 t3.micro Ubuntu 22.04, 키 파일은 로컬 홈 권한 400, SSH는 내 공인 IP /32만 허용, 웹 서버는 인스턴스 내부 localhost에서만 200 확인, AI API 키는 환경변수에만 설정하고 기록에는 가림 표기, 정리 후 describe-* 재조회로 잔존 없음 확인.

## Capabilities and Constraints

- 구성: 실습 판단 결정 지도(탭), 자원 흐름·생성 방식 설명, 웹 서버 응답의 보장 범위, 비밀 마스킹 규칙, 정리 전후 비교, 자원별 과금 기준, 이해도 퀴즈, 제출 전 체크리스트
- 제약: 실제 비밀 값·키 파일 내용을 포함하지 않는다. 외부 접속을 확인하지 않은 것을 확인했다고 쓰지 않는다. 기록되지 않은 시각이나 재현 조건을 지어내지 않는다. 2차의 파랑 톤과 카드 레이아웃을 그대로 베끼지 않고, 클라우드 주제에 맞는 새 시각 세계를 만든다.
- 미확정: Pages 활성화 상태와 접근성 대비 기준 수치는 이 작업에서 정하지 않는다.

## Brand Commitments

- 시리즈 이름은 코디세이 3차 교육 사이트로 한다.
- 문장은 평가 지적사항에서 드러난 기준에 맞춘다: 증거 연결, 한계 명시, 마스킹 일관성, 정리 전후 비교.

## Evidence on Hand

- README.md의 수행 과정과 요구사항 매칭
- docs/run-log.md의 실행 출력 원문
- docs/cleanup-checklist.md의 자원 식별자·정리 후 재조회·과금 기록
- docs/troubleshooting.md의 오류 원문과 조치
- docs/media/cloud-edu.mp4와 docs/screenshots/의 실습 화면
