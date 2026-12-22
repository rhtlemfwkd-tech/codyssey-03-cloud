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

## 입문자를 위한 과정 설명

이 섹션은 클라우드를 처음 접하는 사람을 위해, 실제로 어떤 일을 어떤 순서로 했는지 캡처와 함께 풀어 쓴 것입니다.
처음에는 "루트 계정으로 하면 안 되는 이유"부터, 가상 서버를 만들고 웹 서버를 켜고 AI에게 한 번 물어보는 것까지,
마지막으로 자원을 정리하는 순서로 이어집니다. 각 단계에서 무엇을 확인했는지 보면서 같은 순서로 따라 해 보세요.
아래 캡처는 실제 실행한 명령의 출력 원문을 설명 페이지로 렌더링한 것이며, 원문은 `docs/run-log.md`에,
콘솔 화면 원본은 `docs/screenshots/`에 있습니다.

### 1. 내 신분을 확인합니다

루트 계정이 아니라 실습용 사용자라는 것을 AWS에 물어봅니다.
`Arn`에 `user/practice-user`가 나오면 성공입니다.

![신분 확인](docs/screenshots/guide-1.png)

### 2. 가상 서버를 만들고 접속합니다

서울 리전은 무료 플랜에서 잠겨 있어서 시드니(`ap-southeast-2`)로 만들었습니다.
서버가 켜지면 키 파일(`.pem`)로 비밀번호 없이 접속합니다.

![가상 서버 생성과 SSH 접속](docs/screenshots/guide-2.png)

### 3. 웹 서버를 켜고 응답을 확인합니다

nginx를 설치하고 페이지를 올린 뒤, 서버 안에서 직접 접속해봅니다.
`HTTP/1.1 200 OK`가 첫 줄이면 "정상 응답"입니다.

![웹 서버 HTTP 200](docs/screenshots/guide-3.png)

### 4. AI에게 한 번 물어봅니다

API 키는 코드에 적지 않고 환경변수(`export`)로만 넘깁니다.
로컬 모델 서버가 인증을 안 물어봐서 키 값은 형식만 채웠습니다.

![AI API 호출](docs/screenshots/guide-4.png)

### 5. 껐다 켜도 살아 있는지 확인합니다

다시 켜면 공인 IP가 바뀝니다. 파일이 디스크에 남아 있어서 웹 서버는 그대로 살아남습니다.

![정지·재시작 후 재확인](docs/screenshots/guide-5.png)

### 6. 정리하고 CloudTrail로 확인합니다

CloudTrail은 AWS의 출입 기록입니다. 만들고 지운 기록이 남으면 정리가 제대로 됐음을 증명합니다.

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
