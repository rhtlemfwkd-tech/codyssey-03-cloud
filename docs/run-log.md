# 클라우드 인스턴스 및 AI API 실행 기록

실습 환경에서 직접 실행해 얻은 표준 출력 원문을 정리한 문서입니다.
API 키 값과 키 파일 내용은 포함하지 않았으며, 자원 식별자는 `docs/cleanup-checklist.md`와 일치합니다.

## 1. 실습용 IAM 사용자 신분 확인

리전: 아시아 태평양(시드니) `ap-southeast-2` (스펙의 서울 `ap-northeast-2`는 무료 플랜 리전 잠금으로 차단됨 — `troubleshooting.md` 1번 참조)

```text
$ aws sts get-caller-identity --profile practice-user --region ap-northeast-2
{
    "UserId": "AIDA2HVJBYAIS2TPND254",
    "Account": "703655428113",
    "Arn": "arn:aws:iam::703655428113:user/practice-user"
}
```

- 계정 번호: `703655428113`
- 사용자 ARN(AWS 안에서 사용자를 구분하는 고유 주소): `arn:aws:iam::703655428113:user/practice-user`
- 비고: 새 콘솔 빌드에는 IAM 사용자 콘솔 비밀번호 설정 화면이 없고 CloudShell 환경 생성은 조직 SCP(상위 제한 정책, `cloudshell:CreateEnvironment` explicit deny)로 막혀 있어, 액세스 키와 로컬 AWS CLI로 신분을 확인했습니다. CloudShell이 아니라 로컬 터미널에서 실행한 출력입니다.

전환 직후 작업 순서 (기록된 순서대로):

1. `practice-user` 액세스 키 발급 후 로컬 AWS CLI 프로필 `practice-user`에 등록
2. `aws sts get-caller-identity`로 ARN이 `user/practice-user`인지 확인
3. 키페어 `codyssey-03` 생성 (2026-12-21 16:40 KST)
4. 인스턴스 생성 (2026-12-21 16:47 KST)
5. 키 파일로 SSH 접속해 `hostname`·`whoami` 확인

## 2. 인스턴스 생성과 키페어 접속

계정·키·SSH 연결 (한 줄 요약): IAM 사용자 `practice-user`(`arn:aws:iam::703655428113:user/practice-user`)의 로컬 프로필로 AWS CLI를 실행하고, 로컬 홈의 키 파일 `~/codyssey-03.pem`(권한 `400`)로 `ubuntu@<공인 IPv4 주소>`에 SSH 접속하는 구조입니다. 아래 항목은 이 연결의 각 부분을 나눠 기록한 것입니다.

- 인스턴스 유형: `t3.micro`
- 운영체제: Ubuntu 22.04 LTS (AMI `ami-04de595c02fbaef23`)
- 인스턴스 식별자: `i-0931756b91486eaf4`
- 인스턴스 생성 시각: `2026-12-21T07:47:12+00:00`
- 공인 IPv4 주소: `13.211.111.172`
- 키페어 이름: `codyssey-03`
- 키 파일 보관 위치: 로컬 홈 `~/codyssey-03.pem` (권한 `-r--------` / `400`, 저장소에 넣지 않음)
- 보안 그룹(방화벽 규칙): `sg-07ec9a521da1626a7` (`codyssey-03-sg`), SSH 규칙 `sgr-0b2b168b9afe06394`

```text
$ aws ec2 describe-instances --instance-ids i-0931756b91486eaf4 \
    --profile practice-user --region ap-southeast-2 \
    --query 'Reservations[0].Instances[0].[InstanceId,PublicIpAddress,State.Name,LaunchTime]' --output text
i-0931756b91486eaf4     13.211.111.172  running 2026-12-21T07:47:12+00:00
```

```text
$ ls -l ~/codyssey-03.pem
-r-------- 1 gonus gonus 1679 Dec 21 16:40 /home/gonus/codyssey-03.pem
$ ssh -i ~/codyssey-03.pem ubuntu@13.211.111.172
Welcome to Ubuntu 22.04.5 LTS (GNU/Linux 6.8.0-1065-aws x86_64)
ubuntu@ip-172-31-44-33:~$
$ hostname
ip-172-31-44-33
$ whoami
ubuntu
```

보안 그룹의 SSH 22/tcp 허용 출처(`/32`는 내 공인 IP 1개만 허용한다는 뜻입니다):

```text
$ aws ec2 authorize-security-group-ingress --group-id sg-07ec9a521da1626a7 \
    --protocol tcp --port 22 --cidr 182.214.95.99/32 \
    --profile practice-user --region ap-southeast-2
{
    "Return": true,
    "SecurityGroupRules": [
        {
            "SecurityGroupRuleId": "sgr-0b2b168b9afe06394",
            "GroupId": "sg-07ec9a521da1626a7",
            "GroupOwnerId": "703655428113",
            "IpProtocol": "tcp",
            "FromPort": 22,
            "ToPort": 22,
            "CidrIpv4": "182.214.95.99/32"
        }
    ]
}
```

## 3. 인스턴스 내부 웹 서버 응답 확인

실행 스크립트: `scripts/setup-nginx.sh` (인스턴스 내부에서 실행)

OS 선택과 설치 순서: §2에서 Ubuntu 22.04 LTS AMI를 골랐으므로 패키지 관리자로 `apt-get`을 썼습니다. 순서는 패키지 목록 갱신 → `nginx`·`curl` 설치 → 응답 페이지 작성 → `nginx` 기동 → `curl -I http://localhost` 확인입니다. Amazon Linux 2023이면 `apt-get`만 `dnf`로 바꿔 같은 순서로 실행합니다.

```text
$ bash scripts/setup-nginx.sh
# 스크립트 내부 순서: apt-get update → apt-get install -y nginx curl
#   → /var/www/html/index.html 작성 → systemctl enable --now nginx
#   → curl -I http://localhost (아래 응답)
HTTP/1.1 200 OK
Server: nginx/1.18.0 (Ubuntu)
Date: Mon, 21 Dec 2026 08:46:44 GMT
Content-Type: text/html
Content-Length: 166
Last-Modified: Mon, 21 Dec 2026 08:46:44 GMT
Connection: keep-alive
ETag: "6b28e774-a6"
Accept-Ranges: bytes
```

인스턴스 내부에서 실행했습니다. 외부 HTTP 80/tcp는 보안 그룹에 열어 두지 않고 `curl -I http://localhost`로만 확인했습니다. 외부 접속 검증은 수행하지 않았습니다. 방화벽 노출을 줄이는 것이 목적이었으므로, 외부에서 접속 가능한지를 확인하는 것이 아니라 인스턴스 안에서 서버가 응답하는지를 확인한 것입니다.

`HTTP/1.1 200 OK`가 보장하는 것과 보장하지 않는 것:

- 보장: 그 순간 인스턴스 내부에서 `nginx`가 `localhost`에 `text/html` 응답(`Content-Length: 166`)을 돌려줬다는 것뿐입니다.
- 보장하지 않음: 외부 인터넷에서 접속 가능함, 페이지 내용의 적합성이나 보안, 다른 포트·프로토콜의 동작, 이후에도 계속 켜져 있음. 따라서 이 응답만으로 "웹 서비스가 공개됐다"고 볼 수 없습니다.

## 4. AI API 호출과 환경변수 키 관리

로컬 모델 서버(`127.0.0.1:8087`)는 인증을 요구하지 않아 `AI_API_KEY`는 형식만 채웠습니다. `export`로 현재 셸 세션의 환경변수에만 설정했고, 파일에는 저장하지 않았습니다. AWS 인스턴스에서는 호스트 PC의 8087 포트에 접근할 수 없어 호출은 호스트 터미널에서 실행했습니다.

기록 규칙: 키 값은 실제 값이든 더미 값이든 문서에 적지 않고 가림 표기(`****`)로만 남깁니다. 예: `export AI_API_KEY=****`. 아래 블록의 키 값 줄도 이 규칙에 따라 가림 처리한 것이며, 나머지 명령·출력은 원문입니다.

```text
$ export AI_API_URL=http://127.0.0.1:8087/v1/chat/completions
$ export AI_API_MODEL=muse-glimmer-1.5
$ export AI_API_KEY=****
$ printenv | grep -c AI_API_KEY
3
$ python3 call_once.py "한 문장으로 자기소개를 써 주세요"
[요청] 한 문장으로 자기소개를 써 주세요
[상태 코드] 200
[응답 본문 원문] {"id": "chatcmpl-351919e6d6c24bf9bf4519ff", "object": "chat.completion", "created": 1797842973, "model": "muse-glimmer-1.5", "choices": [{"index": 0, "message": {"role": "assistant", "content": "안녕하세요, 저는 사용자의 질문에 친절하고 도움이 되게 답변해 드리는 인공지능 어시스턴트, Muse Spark입니다."}, "reasoning_content": "...", "finish_reason": "stop"}], "usage": {"prompt_tokens": 161, "completion_tokens": 641, "total_tokens": 802}}
```

(응답 본문의 `reasoning_content`는 길이가 길어 생략 표시로 줄였으며, 상태 코드와 `content` 원문은 그대로입니다.)

## 5. 보너스: 인스턴스를 껐다가 다시 켰을 때

자원 정리 전에 2단계에서 만든 인스턴스 그대로 정지·재시작을 수행했습니다.

| 항목 | 정지했을 때 | 다시 켰을 때 | 비고 |
| --- | --- | --- | --- |
| 상태 | `stopping` → `stopped` (`wait instance-stopped` 통과) | `running` | `aws ec2 stop-instances` / `start-instances` |
| 공인 IPv4 주소 | 없음 (정지 시 해제) | `3.25.122.22` (이전 `13.211.111.172`에서 변경) | 고정 IP가 없으면 다시 켤 때마다 새 IP가 할당됩니다 |
| SSH 접속 | 불가 | `ssh -i ~/codyssey-03.pem ubuntu@3.25.122.22` 성공 | 호스트 키 지문은 동일(`SHA256:4ApFQlUpvV5sEN8C//tCbtKt5wS+vCbfeQycBFEHKDA`) |
| 웹 서버 응답 | 정지 상태라 확인 불가 | `curl -I http://localhost` → `HTTP/1.1 200 OK`, `Server: nginx/1.18.0 (Ubuntu)` | 설치 파일이 EBS 디스크에 남아 있어 재시작 후에도 유지됩니다 |

**서버를 오래 켜 두게 될 때 먼저 확인할 사항**

공인 IP가 바뀔 수 있으므로 접속 전에 `describe-instances`로 현재 IP를 다시 확인하고, 내 PC의 공인 IP가 바뀌었다면 보안 그룹의 SSH 허용 규칙(`/32`)도 맞춰 갱신해야 합니다. 인스턴스 요금은 실행 시간 기준이므로 쓰지 않을 때는 정지해 둡니다.
