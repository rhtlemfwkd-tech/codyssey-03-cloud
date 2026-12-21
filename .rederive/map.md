# Decision map
repo: codyssey-03-cloud | built from: LMS 3단계 미션 스펙 (클라우드 실습, greenfield) | date: 2026-12-21
참고: 실행 결과·오류 메시지는 자기 환경에서 직접 실행해 얻은 것만 채운다. AI가 제안한 코드/설정은 직접 실행해 확인한 것만 제출물에 넣는다.

root problem: 클라우드 계정을 맡은 담당자가 되어 IAM 실습 사용자로 EC2 1대를 띄우고, 웹 서버와 AI API 응답을 직접 확인한 뒤, 자원을 정리하고 정리 여부를 검증해야 한다. 루트 계정 사용·비밀 노출·미정리 자원은 비용과 보안 사고가 된다. 표준 라이브러리만 사용 가능(Python 3.10+).

## D1. 루트 계정 대신 IAM 실습 사용자가 콘솔에 접속한다
- Problem: 루트 계정으로 실습하면 권한 경계와 인증 절차를 배우지 못한다
- Constraints, in order:
  1. 루트 계정 대신 별도 IAM 사용자로 실습 (스펙 §7)
  2. 권한은 EC2·CloudShell·CloudTrail 조회에 필요한 관리형 정책으로 제한 (AmazonEC2FullAccess, AWSCloudShellFullAccess, AWSCloudTrail_ReadOnlyAccess)
  3. 접속 확인은 `aws sts get-caller-identity` 출력(계정 번호·사용자 ARN)으로 기록
- Decision: run-log에 IAM 사용자 접속 확인 섹션을 고정하고, preflight가 자격증명 없이 실행될 때 힌트와 함께 비0 종료
- Where: docs/run-log.md §1, scripts/preflight.py

## D2. 인스턴스는 t3.micro 1대, 서울(ap-northeast-2), 키페어 1개
- Problem: 자원 수와 리전이 늘면 정리 대상과 과금 추적이 흐려진다
- Constraints, in order:
  1. 인스턴스 1개, t3.micro, Ubuntu LTS 또는 Amazon Linux 2023, EBS 8~10GiB (§4·§6)
  2. 리전은 ap-northeast-2 고정 (§4 준비 단락)
  3. 키페어 1개만, 프라이빗 키는 다시 다운로드 불가 → 안전 보관, 제출물 제외 (§7)
  4. SSH 22/tcp는 자신의 IP에서만 허용 (§4)
- Decision: 키 파일 권한 `chmod 400` 확인 출력을 run-log에 고정, 보안 그룹 출처를 코드 블록으로 기록
- Where: docs/run-log.md §2

## D3. 웹 서버 응답은 인스턴스 내부 HTTP 200 상태줄로 확인한다
- Problem: 웹 서버 설치만으로 동작을 단정하면 안 된다. 페이지 두기 전에는 200이 아닐 수 있다 (§4)
- Constraints, in order:
  1. Nginx 또는 Apache 설치·실행 후 응답 페이지 구성
  2. 인스턴스 내부 `curl -I http://localhost` 상태줄 + Server 줄 기록
- Decision: scripts/setup-nginx.sh가 설치·페이지 작성·`curl -I` 확인까지 한 번에 수행, 출력 원문을 그대로 옮긴다
- Where: scripts/setup-nginx.sh, docs/run-log.md §3

## D4. AI API 키는 환경변수만, 코드는 표준 라이브러리 urllib
- Problem: 키가 코드·실행 기록·GitHub에 노출되면 폐기·재발급이 필요하다 (§7)
- Constraints, in order:
  1. AI_API_KEY는 환경변수로만 설정, 값은 어느 제출물에도 적지 않는다
  2. Python 3.10+ 표준 라이브러리만 (§6)
  3. 응답 상태 코드와 본문 원문 그대로 기록 (§4)
- Decision: call_once.py는 AI_API_URL·AI_API_MODEL·AI_API_KEY를 환경변수에서 읽고, 누락 시 힌트와 함께 exit 2. 키 값은 출력하지 않는다
- Where: call_once.py, tests/test_call_once.py

## D5. 정리 여부는 다시 조회한 목록으로 검증한다 (종료 상태 포함)
- Problem: 인스턴스 종료 후 목록에서 사라지지 않아 '남았다'로 오해할 수 있다 (§8)
- Constraints, in order:
  1. 종료 후 인스턴스·키페어·EBS·보안 그룹·공인 IPv4 조회를 다시 기록
  2. 종료된 인스턴스는 '종료됨' 상태로 기록, 볼륨은 개수 표시로 확인 (§8)
  3. 보안 그룹은 기본 `default`가 남아 있으므로 지운 그룹 이름의 부재를 기록 (§8)
  4. 공인 IPv4는 조회 목록이 없으므로 인스턴스 종료 상태로 대신 기록 (§8)
- Decision: cleanup-checklist.md 표에 '정리 후 조회 결과' 열 고정, 식별자는 run-log와 동일하게 작성
- Where: docs/cleanup-checklist.md

## D6. CloudTrail 이벤트는 RunInstances·TerminateInstances 2건
- Problem: 이벤트 기록이 뜨기까지 몇 분 걸릴 수 있다 (§4)
- Constraints, in order:
  1. 리소스 이름(인스턴스 ID)으로 이벤트 기록 조회
  2. 시각·사용자·인스턴스 ID 기록, 보이지 않으면 잠시 뒤 재조회
- Decision: cleanup-checklist.md에 CloudTrail 섹션 고정, 재조회 시도를 troubleshooting에 남김
- Where: docs/cleanup-checklist.md

## D7. 오류 기록은 원문+조치 쌍으로만, 발생 없으면 '없음'
- Problem: 오류를 꾸며내면 검증이 무너진다. 스펙은 '실습 중 발생한 오류'만 기록한다
- Decision: troubleshooting.md는 빈 표에서 시작하고, 발생한 오류의 원문과 조치를 짝으로 추가한다. 추측으로 행을 채우지 않는다
- Where: docs/troubleshooting.md
