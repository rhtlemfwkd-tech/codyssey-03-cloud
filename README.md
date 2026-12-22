# codyssey-03-cloud

3단계 미션: 클라우드 계정을 맡은 담당자가 되어 IAM 실습 사용자로 EC2 인스턴스 1대를 실행하고,
웹 서버 응답과 AI API 호출을 확인한 뒤, 자원을 정리하고 정리 여부를 검증합니다.

## 미션 체크리스트

- [x] 루트 계정이 아닌 IAM 실습 사용자(`practice-user`) 생성 + 정책 3개 부여 — [과정 설명](#1-내-신분을-확인합니다) · [증거 문서](docs/run-log.md)
- [x] `aws sts get-caller-identity`로 신분 확인 (계정 번호·사용자 ARN) — [과정 설명](#1-내-신분을-확인합니다) · [증거 문서](docs/run-log.md)
- [x] `t3.micro` 1대 생성 (Ubuntu 22.04 LTS) — [과정 설명](#2-가상-서버를-만들고-접속합니다) · [증거 문서](docs/run-log.md)
- [x] 키페어 1개 생성, 로컬 보관, 권한 `400` — [과정 설명](#2-가상-서버를-만들고-접속합니다) · [증거 문서](docs/run-log.md)
- [x] 보안 그룹 SSH 22/tcp는 내 IP(`182.214.95.99/32`)에서만 허용 — [과정 설명](#2-가상-서버를-만들고-접속합니다) · [증거 문서](docs/run-log.md)
- [x] SSH 접속 확인 (`hostname`, `whoami`) — [과정 설명](#2-가상-서버를-만들고-접속합니다) · [증거 문서](docs/run-log.md)
- [x] 웹 서버 설치 후 인스턴스 내부 `curl -I http://localhost` → `HTTP/1.1 200 OK` — [과정 설명](#3-웹-서버를-켜고-응답을-확인합니다) · [증거 문서](docs/run-log.md)
- [x] AI API 1회 호출 (환경변수만, 표준 라이브러리) → 상태 코드 200 — [과정 설명](#4-ai에게-한-번-물어봅니다) · [증거 문서](docs/run-log.md)
- [x] 인스턴스 종료, 키페어·보안 그룹 삭제, 재조회로 잔존 없음 확인 — [과정 설명](#6-정리하고-cloudtrail로-확인합니다) · [체크리스트](docs/cleanup-checklist.md)
- [x] CloudTrail `RunInstances` / `TerminateInstances` 확인 — [과정 설명](#6-정리하고-cloudtrail로-확인합니다) · [체크리스트](docs/cleanup-checklist.md)
- [x] 오류 기록 (원문 + 조치) — [오류 문서](docs/troubleshooting.md)

> 리전은 스펙의 서울(`ap-northeast-2`) 대신 무료 플랜 리전 잠금으로 시드니(`ap-southeast-2`)를
> 사용했습니다. 근거는 [오류 문서 1번](docs/troubleshooting.md)입니다.

## 보너스 미션 체크리스트

- [x] 인스턴스 정지 (`stop-instances` → `wait instance-stopped`) — [과정 설명](#5-껐다-켜도-살아-있는지-확인합니다) · [증거 문서](docs/run-log.md)
- [x] 인스턴스 재시작 후 새 공인 IP 확인 (`3.25.122.22`) — [과정 설명](#5-껐다-켜도-살아-있는지-확인합니다) · [증거 문서](docs/run-log.md)
- [x] 재시작 후 SSH 접속 + 웹 서버 `HTTP/1.1 200 OK` 재확인 — [과정 설명](#5-껐다-켜도-살아-있는지-확인합니다) · [증거 문서](docs/run-log.md)

## 실제로 한 일 (2026-12-21 완료)

| 단계 | 결과 |
| --- | --- |
| IAM 실습 사용자 | `practice-user` 생성, 정책 3개(`AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`) 부여 |
| 신분 확인 | `aws sts get-caller-identity` → `arn:aws:iam::703655428113:user/practice-user` |
| 인스턴스 | `t3.micro` 1대, Ubuntu 22.04 LTS, 식별자 `i-0931756b91486eaf4` |
| 키페어·보안 그룹 | 키페어 `codyssey-03`, 보안 그룹 `sg-07ec9a521da1626a7`, SSH 22/tcp는 `182.214.95.99/32`에서만 허용 |
| 웹 서버 | nginx 설치 후 `curl -I http://localhost` → `HTTP/1.1 200 OK` |
| 보너스 (꺼졌다 켜기) | 정지 후 재시작 → 새 공인 IP `3.25.122.22`로 SSH 접속, 다시 `HTTP/1.1 200 OK` |
| AI API 호출 | 로컬 모델 서버(`127.0.0.1:8087`, `muse-glimmer-1.5`)에 환경변수만으로 1회 호출 → 상태 코드 200 |
| 정리 | 인스턴스 종료, 키페어·보안 그룹 삭제, `describe-*`로 잔존 자원 없음 확인 |
| CloudTrail | `RunInstances` 16:47:13 KST, `TerminateInstances` 18:13:33 KST 확인 |

## 과제 요구사항과 수행과정

이 섹션은 각 과제 요구사항을 **왜 이런 방식으로 수행했는지** 단계별로 풀어 쓴 기록입니다.
단순히 명령만 나열하지 않고, 보안·비용·실습 환경 제약을 고려해 내린 판단과 실제 확인 결과를 순서대로 정리했습니다.
아래 캡처는 실제 실행한 명령의 출력 원문을 설명 페이지로 렌더링한 것이며, 원문은 `docs/run-log.md`에,
콘솔 화면 원본은 `docs/screenshots/`에 있습니다.

### 1. 내 신분을 확인합니다

- **과제 요구사항**: 루트 계정 대신 최소 권한을 가진 IAM 실습 사용자를 만들고, `aws sts get-caller-identity`로 신분을 확인합니다.
- **왜 이렇게 수행했는가**: 루트 계정은 계정의 모든 권한을 쥐고 있어 실수나 유출 시 피해가 큽니다. 그래서 실습에 필요한 정책 3개(`AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`)만 부여한 `practice-user`를 만들었습니다. 새 콘솔에는 콘솔 비밀번호 설정 화면이 없고 CloudShell도 조직 SCP(`cloudshell:CreateEnvironment` explicit deny)로 차단되어 있어, 액세스 키와 로컬 AWS CLI 프로필로 전환해 `user/practice-user` 신분을 확인했습니다.

![신분 확인](docs/screenshots/guide-1.png)

### 2. 가상 서버를 만들고 접속합니다

- **과제 요구사항**: `t3.micro` 인스턴스 1대, 키페어 1개(권한 `400`, 저장소 제외), SSH 22/tcp는 내 IP에서만 허용한 보안 그룹을 만들고 SSH로 접속합니다.
- **왜 이렇게 수행했는가**: 인스턴스와 키페어를 각각 1개로 제한해야 정리 대상과 과금 추적이 명확해집니다. SSH 22번 포트를 전체에 열면 무작위 접속 시도에 노출되므로 내 공인 IP(`182.214.95.99/32`)에만 허용했고, 키 파일(`~/codyssey-03.pem`)은 `chmod 400`으로 본인만 읽을 수 있게 제한했습니다. 원래 스펙은 서울(`ap-northeast-2`)이었지만 무료 플랜 리전 잠금(조직 SCP)으로 서울 EC2 작업이 전부 차단되어, 허용된 시드니(`ap-southeast-2`)에서 인스턴스(`i-0931756b91486eaf4`)를 만들고 SSH로 접속해 `hostname`과 `whoami`를 확인했습니다.

![가상 서버 생성과 SSH 접속](docs/screenshots/guide-2.png)

### 3. 웹 서버를 켜고 응답을 확인합니다

- **과제 요구사항**: 인스턴스 안에 웹 서버를 설치하고 내부에서 `HTTP/1.1 200 OK` 응답을 확인합니다.
- **왜 이렇게 수행했는가**: 외부로 80번 포트를 굳이 열지 않고도 인스턴스 내부에서 `curl -I http://localhost`로 확인하면 보안 그룹 노출을 최소화하면서 웹 서버 동작을 검증할 수 있습니다. `nginx`를 설치하고 실습 페이지(`/var/www/html/index.html`)를 올린 뒤 첫 줄에 `HTTP/1.1 200 OK`가 돌아오는지 확인했습니다.

![웹 서버 HTTP 200](docs/screenshots/guide-3.png)

### 4. AI에게 한 번 물어봅니다

- **과제 요구사항**: 외부 라이브러리 없이 표준 라이브러리만 사용해 API 키를 환경변수로 넘겨 AI API를 1회 호출합니다.
- **왜 이렇게 수행했는가**: API 키를 코드나 저장소에 직접 적으면 공개 저장소 푸시 시 그대로 유출됩니다. 그래서 `export`로 현재 셸 세션의 환경변수(`AI_API_URL`, `AI_API_MODEL`, `AI_API_KEY`)만 넘기고, 표준 라이브러리(`urllib`)로 작성한 `call_once.py`로 호출했습니다. AWS 인스턴스에서는 호스트의 로컬 모델 서버(`127.0.0.1:8087`)에 닿지 않아 호스트 터미널에서 실행해 상태 코드 `200`과 응답 원문을 확인했습니다.

![AI API 호출](docs/screenshots/guide-4.png)

### 5. 껐다 켜도 살아 있는지 확인합니다

- **과제 요구사항 (보너스)**: 인스턴스를 정지했다가 다시 시작한 뒤, 바뀐 공인 IP로 재접속해 웹 서버가 살아 있는지 확인합니다.
- **왜 이렇게 수행했는가**: 클라우드 인스턴스는 정지 후 재시작하면 고정 IP를 붙이지 않는 한 공인 IP가 바뀌지만, EBS 디스크에 설치한 웹 서버와 파일은 유지됩니다. 이를 직접 확인하기 위해 `stop-instances` 후 다시 시작해 공인 IP가 `13.211.111.172`에서 `3.25.122.22`로 바뀐 것을 확인했고, 새 IP로 SSH 접속해 `curl -I http://localhost`가 다시 `HTTP/1.1 200 OK`를 반환하는지 검증했습니다.

![정지·재시작 후 재확인](docs/screenshots/guide-5.png)

### 6. 정리하고 CloudTrail로 확인합니다

- **과제 요구사항**: 만든 자원을 모두 정리하고 재조회로 잔존 자원이 없음을 확인한 뒤, CloudTrail에서 생성·종료 이력을 확인합니다.
- **왜 이렇게 수행했는가**: 클라우드 자원은 "지웠을 것"이라는 추측이 아니라 재조회 결과로 확인해야 예상치 못한 과금을 막을 수 있습니다. 인스턴스 종료(`terminated`) 후 키페어와 보안 그룹을 삭제하고 `describe-*` 명령으로 잔존 자원이 없음을 확인했으며, AWS 출입 기록인 CloudTrail에서 `RunInstances`(16:47:13 KST)와 `TerminateInstances`(18:13:33 KST)가 모두 남아 있음을 검증했습니다.

![정리와 CloudTrail](docs/screenshots/guide-6.png)

## 요구사항 매칭

| 스펙 요구사항 | 수행 내용 | 증거 |
| --- | --- | --- |
| §7 루트 대신 IAM 실습 사용자 + 정책 3개 | `practice-user` 생성, `AmazonEC2FullAccess`·`AWSCloudShellFullAccess`·`AWSCloudTrail_ReadOnlyAccess` 부여 | `docs/screenshots/01-practice-user-created.png`, `docs/run-log.md` §1 |
| §4·§6 인스턴스 1대, `t3.micro`, Ubuntu LTS, EBS 8~10GiB | `i-0931756b91486eaf4`, Ubuntu 22.04 LTS, `t3.micro` | `docs/run-log.md` §2 |
| §4 리전 `ap-northeast-2` | **변경**: 무료 플랜 리전 잠금(SCP)으로 `ap-southeast-2` 사용 | `docs/troubleshooting.md` 1번 |
| §7 키페어 1개, 제출물 제외, 권한 400 | `codyssey-03`, 로컬 `~/codyssey-03.pem` (`-r--------`) | `docs/run-log.md` §2 |
| §4 SSH 22/tcp 내 IP에서만 | `sg-07ec9a521da1626a7`, 규칙 `182.214.95.99/32` | `docs/run-log.md` §2 |
| §4 웹 서버 HTTP 200 (인스턴스 내부) | nginx, `curl -I http://localhost` → `HTTP/1.1 200 OK` | `docs/run-log.md` §3 |
| §4·§6 AI API 1회 호출, 환경변수만, 표준 라이브러리 | `call_once.py`, 로컬 모델 서버 8087 → 상태 코드 200 | `docs/run-log.md` §4 |
| §4·§8 정리 후 재조회 (종료 상태·개수·default 부재) | 인스턴스 `terminated`, 키페어·볼륨 `[]`, 보안 그룹은 `default`만 | `docs/cleanup-checklist.md` |
| §4 CloudTrail `RunInstances`/`TerminateInstances` | 16:47:13 / 18:13:33 KST 확인 | `docs/cleanup-checklist.md` |
| 보너스: 껐다 켜기 | 정지·재시작 후 새 IP로 SSH·HTTP 200 재확인 | `docs/run-log.md` §5 |

## 타임라인 (2026-12-21, KST)

| 시각 | 한 일 | 확인 |
| --- | --- | --- |
| 16:26 | `practice-user` 생성, 정책 3개 부여 | 콘솔 `User created successfully`, ARN 확인 |
| 16:30 | 신분 확인 | `aws sts get-caller-identity` → `user/practice-user` |
| 16:40 | 키페어 `codyssey-03` 생성 | 로컬 파일 1679바이트, 권한 `-r--------` |
| 16:47 | 인스턴스 `i-0931756b91486eaf4` 생성 (`t3.micro`, Ubuntu 22.04) | `running`, 공인 IP `13.211.111.172` |
| 17:46 | nginx 설치, 웹 서버 확인 | `curl -I http://localhost` → `HTTP/1.1 200 OK` |
| 17:46 | AI API 1회 호출 (로컬 모델 서버 8087) | 상태 코드 200, 응답 본문 기록 |
| 18:02 | 보너스: 인스턴스 정지 | `wait instance-stopped` 통과 |
| 18:08 | 보너스: 인스턴스 재시작 | 새 공인 IP `3.25.122.22`, SSH 접속, 다시 `HTTP/1.1 200 OK` |
| 18:13 | 정리: 인스턴스 종료, 키페어·보안 그룹 삭제 | `terminated`, `describe-*` 잔존 없음 |
| 18:13 | CloudTrail 확인 | `RunInstances` 16:47:13, `TerminateInstances` 18:13:33 |

실행 출력 원문은 `docs/run-log.md`, 정리 검증은 `docs/cleanup-checklist.md`, 발생한 오류와 조치는
`docs/troubleshooting.md`에 있다.

## 스펙과의 차이 (근거 포함)

- **리전**: 스펙은 서울 `ap-northeast-2`였으나, 이 계정은 Free Plan이라 조직 SCP가 리전 밖 EC2
  동작을 전부 차단하고 콘솔도 "Region Asia Pacific (Seoul) unavailable — Your project is assigned to
  Asia Pacific (Sydney) ap-southeast-2"를 표시했다. 그래서 `ap-southeast-2`로 진행했고, 차이는
  `docs/troubleshooting.md` 1번에 기록했다.
- **콘솔 로그인·CloudShell**: 새 콘솔 빌드에는 IAM 사용자 콘솔 비밀번호 설정 화면이 없고,
  CloudShell 환경 생성은 같은 SCP(`cloudshell:CreateEnvironment` explicit deny)로 막혀 있다.
  액세스 키 + 로컬 AWS CLI 프로필로 대체했다.
- **AI API 호출 위치**: 인스턴스는 호스트의 로컬 모델 서버에 닿지 못하므로 호출은 호스트 터미널에서
  실행했다. 키는 `export`로 셸 세션에만 설정했고, 파일·문서에 남기지 않았다.

## 산출물

```text
.
|-- docs/
|   |-- cleanup-checklist.md   자원 식별자·생성 시각·과금 시작 시점 표 + 정리 후 조회 + CloudTrail 2건
|   |-- run-log.md             IAM 접속·인스턴스·웹 서버·AI API 실행 기록
|   `-- troubleshooting.md     발생한 오류 원문과 조치
|-- call_once.py               AI API 1회 호출 (표준 라이브러리, 키는 환경변수만)
|-- scripts/
|   |-- preflight.py           Python·aws CLI·sts get-caller-identity 점검
|   `-- setup-nginx.sh         인스턴스 내부에서 실행: Nginx 설치·페이지·HTTP 200 확인
|-- tests/test_call_once.py
`-- README.md
```

## 비밀 관리

- API 키·비밀번호·키 파일(`*.pem`)은 저장소에 포함하지 않는다 (`.gitignore`에 등록됨).
- 키가 노출되면 발급 화면에서 폐기하고 새로 발급한다.
- 실습 후 셸 기록·파일에 남은 키 값을 확인하고 제거한다.

## 검증

```bash
python3 -m unittest discover -s tests -v
python3 call_once.py   # 키 미설정 시 힌트와 함께 exit 2 (예상 동작)
```
