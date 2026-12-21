# codyssey-03-cloud

3단계 미션: 클라우드 계정을 맡은 담당자가 되어 IAM 실습 사용자로 EC2 인스턴스 1대를 실행하고,
웹 서버 응답과 AI API 호출을 확인한 뒤, 자원을 정리하고 정리 여부를 검증한다.
서울 리전(`ap-northeast-2`), `t3.micro` 1대, 표준 라이브러리만 사용한다.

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

## 사용자가 직접 해야 하는 일 (에이전트가 대신할 수 없음)

1. AWS 계정 준비, 루트 계정 MFA 설정, 요금 플랜·예상 비용 확인 (유료면 예산 알림)
2. IAM 실습 사용자 생성 — `AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`
3. 결제 수단 등록 없이 발급 가능한 AI API 키 발급 (발급 화면의 데이터 사용 정책 확인)
4. EC2 인스턴스·키페어·보안 그룹 생성, SSH 접속, 실습 종료 후 자원 삭제

실행 결과와 오류 메시지는 자기 환경에서 직접 얻은 것만 문서에 넣는다. AI가 제안한 코드와 설정은
직접 실행해 확인한 것만 제출물에 넣는다.

## 순서

```bash
# 1. 로컬 점검 (CloudShell 사용 시 aws CLI 항목은 생략 가능)
python3 scripts/preflight.py

# 2. IAM 실습 사용자로 콘솔 접속, CloudShell에서 확인
aws sts get-caller-identity

# 3. 인스턴스 생성 (t3.micro, ap-northeast-2), 키페어 1개, SSH 22/tcp는 내 IP에서만
#    키 파일 권한 확인
chmod 400 <키파일명>.pem
ls -l <키파일명>.pem
ssh -i <키파일명>.pem <접속 계정>@<공인 IPv4 주소>

# 4. 인스턴스 내부에서 웹 서버 확인
sh scripts/setup-nginx.sh   # 출력 원문을 docs/run-log.md §3에 옮긴다

# 5. 인스턴스 내부에서 AI API 1회 호출 (키 값은 셸 export로만, 문서에 적지 않음)
export AI_API_KEY='...' AI_API_URL='...' AI_API_MODEL='...'
python3 call_once.py "한 문장으로 자기소개를 써 주세요"

# 6. 정리 후 다시 조회하고 docs/cleanup-checklist.md와 docs/troubleshooting.md 채우기
#    인스턴스 종료, 키페어·보안 그룹 삭제, CloudTrail RunInstances/TerminateInstances 확인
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
