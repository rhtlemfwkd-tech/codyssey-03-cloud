# codyssey-03-cloud

3단계 미션: 클라우드 계정을 맡은 담당자 입장에서 IAM 실습 사용자로 EC2 인스턴스 1대를 만들고,
웹 서버 응답과 AI API 호출을 확인한 뒤, 자원을 정리하고 잔존 자원이 없는지까지 검증한 기록입니다.

> **교육용 사이트**: 실습의 일곱 판단을 근거·한계·정리 책임과 함께 설명하는 단일 HTML 페이지 — [https://rhtlemfwkd-tech.github.io/codyssey-03-cloud/education/](https://rhtlemfwkd-tech.github.io/codyssey-03-cloud/education/) (소스: `docs/education/index.html`, Pages 활성화는 GitHub 설정에서 수행)

## 한눈에 보기 — 이 실습으로 무엇까지 만들 수 있을까요?

![클라우드 실습 및 실전 응용 교육 영상 미리보기](docs/media/cloud-edu-preview.gif)

> **[고화질 MP4 교육 영상 보기 (1280×720, 24초)](docs/media/cloud-edu.mp4)**
>
> 이번 실습에서 검증한 4가지 블록(`IAM 최소 권한`, `EC2 + /32 보안 그룹`, `nginx + EBS`, `환경변수 AI API`)을 조합하면 아래와 같은 실전 서비스로 바로 확장할 수 있습니다.
> - **응용 1 — 나만의 AI 요약·번역 웹 서비스**: `nginx` 웹 화면 뒤에 `call_once.py` 환경변수 호출을 연결
> - **응용 2 — 24시간 AI 알림·모니터링 봇**: 내 PC를 꺼도 유지되는 `EC2 + EBS`에서 매일 자동 요약·상태 점검 발송
> - **응용 3 — 권한과 이력이 남는 팀 전용 서버**: `IAM 최소 권한` + `/32 IP 제한` + `CloudTrail` 감사 로그 적용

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

> 리전은 스펙의 서울(`ap-northeast-2`) 대신 무료 플랜 리전 잠금 때문에 시드니(`ap-southeast-2`)를 사용했습니다. 자세한 근거는 [오류 문서 1번](docs/troubleshooting.md)에 적었습니다.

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
| 보너스 (껐다 켜기) | 정지 후 재시작 → 새 공인 IP `3.25.122.22`로 SSH 접속, 다시 `HTTP/1.1 200 OK` |
| AI API 호출 | 로컬 모델 서버(`127.0.0.1:8087`, `muse-glimmer-1.5`)에 환경변수만으로 1회 호출 → 상태 코드 200 |
| 정리 | 인스턴스 종료, 키페어·보안 그룹 삭제, `describe-*`로 잔존 자원 없음 확인 |
| CloudTrail | `RunInstances` 16:47:13 KST, `TerminateInstances` 18:13:33 KST 확인 |
| 크레딧 실측 | 실습 후 예상 사용액 `$0.03`, EC2 실행 보너스 `$20.00` 포함 예상 잔액 `$119.97` ([증거](docs/screenshots/06-billing-credits-after-cleanup.png)) |

## 처음 보는 분들을 위한 용어 정리

본문에 자주 나오는 클라우드 용어를 먼저 간단히 정리했습니다.

| 용어 | 뜻 |
| --- | --- |
| **루트 계정 / IAM 사용자** | 루트 계정은 AWS 계정의 모든 권한을 가진 최고 관리자입니다. 평소 작업에는 필요한 권한만 골라 준 **IAM 사용자**(`practice-user`)를 따로 만들어 씁니다. |
| **ARN** | *Amazon Resource Name*의 줄임말로, AWS 안의 사용자나 자원을 정확히 가리키는 고유 주소입니다. (예: `arn:aws:iam::703655428113:user/practice-user`) |
| **SCP** | *Service Control Policy*의 줄임말로, AWS 조직 차원에서 특정 리전이나 기능을 강제로 막아 두는 상위 제한 규칙입니다. |
| **EC2 / `t3.micro`** | EC2는 AWS에서 빌려 쓰는 가상 컴퓨터(서버)이고, `t3.micro`는 소규모 실습용 사양 이름입니다. |
| **리전 (Region)** | 서버가 실제로 놓이는 데이터센터 지역입니다. 서울은 `ap-northeast-2`, 시드니는 `ap-southeast-2`입니다. |
| **키페어 (`.pem`) / 권한 `400`** | 비밀번호 대신 원격 서버에 로그인할 때 쓰는 열쇠 파일입니다. 권한 `400`은 내 계정만 읽을 수 있게 잠그는 설정입니다. |
| **보안 그룹 / CIDR (`/32`)** | 보안 그룹은 서버 앞의 방화벽입니다. `182.214.95.99/32`에서 `/32`는 "딱 이 IP 주소 1개만 허용"한다는 뜻입니다. |
| **SSH** | 내 컴퓨터 터미널에서 원격 리눅스 서버로 안전하게 접속해 명령을 내리는 통신 방식(22번 포트)입니다. |
| **EBS** | EC2 인스턴스에 붙어 있는 가상 하드디스크입니다. 인스턴스를 껐다 켜도 여기 저장된 파일은 유지됩니다. |
| **nginx / HTTP 200** | `nginx`는 웹 페이지를 돌려주는 웹 서버 프로그램이고, `HTTP/1.1 200 OK`는 요청이 오류 없이 성공했다는 응답 코드입니다. |
| **환경변수 (`export`)** | API 키처럼 유출되면 안 되는 값을 코드에 적지 않고, 현재 터미널 세션 메모리에만 임시로 담아 두는 방식입니다. |
| **CloudTrail** | AWS 계정에서 누가 언제 어떤 자원을 만들고 지웠는지 기록해 두는 감사 로그입니다. |

## 과제 요구사항과 수행과정

각 단계에서 요구사항을 맞추기 위해 어떤 판단을 했는지 순서대로 정리했습니다.
아래 이미지는 실제 실행한 터미널 출력을 보기 좋게 정리한 것이며, 원문 전체는 [`docs/run-log.md`](docs/run-log.md)에, AWS 콘솔 화면 원본은 [`docs/screenshots/`](docs/screenshots/README.md)에 있습니다.

### 1. 내 신분을 확인합니다

루트 계정은 계정 삭제나 결제 변경까지 모두 가능해서, 실수하거나 키가 유출되면 피해가 큽니다. 그래서 과제에서 요구한 대로 실습에 꼭 필요한 권한 3개(`AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`)만 부여한 `practice-user`를 따로 만들었습니다.

원래는 콘솔 로그인과 CloudShell로 확인할 계획이었지만, 새 AWS 콘솔 화면에는 IAM 비밀번호 설정 메뉴가 없었고 CloudShell도 조직 제한(SCP)에 막혀 있었습니다. 그래서 `practice-user`의 액세스 키를 발급받아 내 컴퓨터의 AWS CLI 프로필로 등록한 뒤, `aws sts get-caller-identity`로 현재 로그인한 신분(ARN)이 `user/practice-user`인지 확인했습니다. 전환 직후 순서는 액세스 키 발급 → 로컬 프로필 등록 → 신분 확인 → 키페어 생성 → 인스턴스 생성 → SSH 접속입니다.

![신분 확인](docs/screenshots/guide-1.png)

### 2. 가상 서버를 만들고 접속합니다

클라우드 자원은 여러 개를 띄워 두면 나중에 정리할 때 빠뜨리기 쉽고 과금 추적도 흐려집니다. 그래서 과제 기준에 맞춰 `t3.micro` 인스턴스 1대와 키페어 1개(`codyssey-03`)만 만들었습니다. 원격 접속(SSH, 22번 포트)을 모든 IP에 열어 두면 외부에서 무작위로 접속을 시도하므로, 보안 그룹에서 내 공인 IP(`182.214.95.99/32`)만 들어오도록 제한했고 키 파일(`~/codyssey-03.pem`)도 `chmod 400`으로 본인만 읽게 잠갔습니다.

스펙은 서울 리전(`ap-northeast-2`)이었지만 무료 플랜의 리전 잠금(SCP) 때문에 서울에서는 EC2 생성과 조회가 모두 거부됐습니다. 계정에 배정된 시드니 리전(`ap-southeast-2`)에서 인스턴스를 만들고 SSH로 접속해 `hostname`과 `whoami`를 확인했습니다.

프라이빗 키(`~/codyssey-03.pem`)는 콘솔에서 한 번만 다운로드할 수 있어 다시 받을 수 없습니다. 그래서 키 파일은 제출물에 넣지 않고 로컬 홈에만 보관한 뒤 권한을 `400`으로 잠갔으며, 분실하면 원본을 복원할 수 없으므로 해당 키페어를 삭제하고 새 키페어를 발급해 접속 수단을 다시 마련해야 합니다.

![가상 서버 생성과 SSH 접속](docs/screenshots/guide-2.png)

### 3. 웹 서버를 켜고 응답을 확인합니다

웹 서버가 잘 뜨는지만 확인하면 되는데 80번 포트를 외부 전체에 열어 둘 필요는 없습니다. 방화벽 노출을 줄이기 위해 보안 그룹에 HTTP 포트를 열지 않고, SSH로 들어간 인스턴스 내부에서 직접 `nginx`를 설치해 실습 페이지를 올린 뒤 `curl -I http://localhost`로 `HTTP/1.1 200 OK` 응답을 확인했습니다.

![웹 서버 HTTP 200](docs/screenshots/guide-3.png)

### 4. AI에게 한 번 물어봅니다

API 키를 파이썬 코드에 그대로 적으면 GitHub 같은 공개 저장소에 올릴 때 키가 그대로 노출됩니다. 이를 막기 위해 키와 주소는 `export` 명령으로 현재 터미널의 환경변수에만 넣고, 외부 패키지를 설치하지 않도록 파이썬 기본 라이브러리(`urllib`)만 쓴 `call_once.py`로 호출했습니다. 기록에는 `AI_API_KEY=****`처럼 가림 표기만 남겼습니다.

호출 대상인 로컬 모델 서버(`127.0.0.1:8087`)는 내 PC 안에서만 떠 있어서 AWS 인스턴스에서는 접근할 수 없었습니다. 그래서 같은 환경변수 방식으로 호스트 터미널에서 실행해 상태 코드 `200`과 답변 원문을 확인했습니다.

![AI API 호출](docs/screenshots/guide-4.png)

### 5. 껐다 켜도 살아 있는지 확인합니다

보너스 과제는 서버를 정지했다가 다시 켰을 때 무엇이 바뀌고 무엇이 남는지 직접 확인하는 단계입니다. EC2는 고정 IP를 따로 붙이지 않으면 다시 켤 때마다 공인 IP가 바뀌지만, EBS 디스크에 설치해 둔 프로그램과 파일은 그대로 남습니다.

실제로 `stop-instances`로 껐다가 `start-instances`로 다시 켜니 공인 IP가 `13.211.111.172`에서 `3.25.122.22`로 바뀌었습니다. 바뀐 IP로 다시 SSH 접속해 `curl -I http://localhost`를 실행했고, `nginx`가 여전히 `HTTP/1.1 200 OK`를 돌려주는 것을 확인했습니다.

![정지·재시작 후 재확인](docs/screenshots/guide-5.png)

### 6. 정리하고 CloudTrail로 확인합니다

클라우드에서는 삭제 명령을 눌렀다고 끝내지 않고, 실제로 남은 자원이 없는지 다시 조회해야 예상치 못한 요금을 막을 수 있습니다. 인스턴스를 종료(`terminated`)한 뒤 키페어와 보안 그룹을 삭제하고, `describe-*` 명령으로 남은 키페어와 EBS 볼륨이 `[]`(0개)인지 확인했습니다. 마지막으로 AWS 감사 로그인 CloudTrail에서 `RunInstances`(생성)와 `TerminateInstances`(종료) 기록이 모두 남아 있음을 확인하고 실습을 마쳤습니다.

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
| §4·§8 정리 후 재조회 (종료 상태·개수·default 외 부재) | 인스턴스 `terminated`, 키페어·볼륨 `[]`, 보안 그룹은 `default`만 | `docs/cleanup-checklist.md` |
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

실행 출력 원문은 [`docs/run-log.md`](docs/run-log.md), 정리 검증은 [`docs/cleanup-checklist.md`](docs/cleanup-checklist.md), 발생한 오류와 조치는 [`docs/troubleshooting.md`](docs/troubleshooting.md)에 있습니다.

## 스펙과의 차이 (근거 포함)

- **리전**: 스펙은 서울(`ap-northeast-2`)이었으나, 이 계정은 Free Plan이라 조직 SCP가 배정된 리전 밖의 EC2 동작을 모두 차단했습니다. 콘솔에서도 `Region Asia Pacific (Seoul) unavailable — Your project is assigned to Asia Pacific (Sydney) ap-southeast-2` 안내가 떠서 시드니(`ap-southeast-2`)로 진행했고, 차이를 `docs/troubleshooting.md` 1번에 기록했습니다.
- **콘솔 로그인·CloudShell**: 새 콘솔 화면에 IAM 사용자 콘솔 비밀번호 설정 메뉴가 없고, CloudShell 환경 생성도 같은 SCP(`cloudshell:CreateEnvironment` explicit deny)로 막혀 있었습니다. 액세스 키와 로컬 AWS CLI 프로필로 대체했습니다.
- **AI API 호출 위치**: AWS 인스턴스는 호스트 PC의 로컬 모델 서버(`127.0.0.1:8087`)에 닿지 못하므로 호스트 터미널에서 호출했습니다. 키는 `export`로 현재 셸 세션에만 설정했고 파일이나 문서에 남기지 않았습니다.

## 산출물

```text
.
|-- docs/
|   |-- cleanup-checklist.md   자원 식별자·생성 시각·과금 시작 시점 표 + 정리 후 조회 + CloudTrail 2건
|   |-- run-log.md             IAM 접속·인스턴스·웹 서버·AI API 실행 기록
|   |-- troubleshooting.md     발생한 오류 원문과 조치
|   |-- media/                 실습·응용 교육 영상 (MP4 원본 + README 자동재생 GIF)
|   `-- screenshots/           콘솔 화면 원본 6장 + 과정 설명 출력 캡처 6장
|-- call_once.py               AI API 1회 호출 (표준 라이브러리, 키는 환경변수만)
|-- scripts/
|   |-- preflight.py           Python·aws CLI·sts get-caller-identity 점검
|   `-- setup-nginx.sh         인스턴스 내부에서 실행: Nginx 설치·페이지·HTTP 200 확인
|-- tests/test_call_once.py
`-- README.md
```

## 비밀 관리

- API 키·비밀번호·키 파일(`*.pem`)은 저장소에 포함하지 않습니다 (`.gitignore`에 등록됨).
- 키가 노출되면 발급 화면에서 즉시 폐기하고 새로 발급합니다.
- 실습 후 셸 기록과 로컬 파일에 남은 키 값을 확인하고 제거합니다.

## 검증

```bash
python3 -m unittest discover -s tests -v
python3 call_once.py   # 키 미설정 시 힌트와 함께 exit 2 (예상 동작)
```
