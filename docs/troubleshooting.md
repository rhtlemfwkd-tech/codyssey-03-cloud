# 오류 및 조치 기록

실습 중 실제로 발생한 오류만 오류 메시지 원문, 원인, 조치 내용과 함께 기록했습니다.

(참고: HTTP/API 오류 코드는 보통 `401`은 키 인증 문제, `403`은 권한이나 크레딧 부족, `429`는 호출 한도 초과, 응답 없음은 타임아웃을 뜻합니다. 서비스마다 세부 의미가 다르므로 상태 코드와 오류 메시지를 함께 읽어야 합니다.)

| # | 발생한 오류 메시지 (원문) | 원인으로 좁힌 지점 | 수행한 조치 |
| --- | --- | --- | --- |
| 1 | `An error occurred (UnauthorizedOperation) ... ec2:DescribeInstances with an explicit deny in a service control policy: arn:aws:organizations::610811817686:policy/o-gymnq1kt3i/service_control_policy/p-6b78qfe7` (`ap-northeast-2`에서 읽기·쓰기 전부 동일) | AWS 조직의 상위 제한 정책(SCP)이 배정된 리전 밖의 EC2 동작을 차단했습니다. 콘솔에서도 `Region Asia Pacific (Seoul) unavailable — Your project is assigned to Asia Pacific (Sydney) ap-southeast-2. To access other commercial AWS Regions, upgrade your plan` 안내가 표시됐습니다. | `ap-southeast-2`에서 다시 확인해 `describe-instances` → `[]`, Ubuntu 22.04 AMI(`ami-03edc27ca9ef3dc2c`) 조회에 성공했습니다. 실습 리전을 `ap-southeast-2`로 변경해 진행하고, 서울(`ap-northeast-2`) 스펙과의 차이를 이 문서에 남겼습니다. |
| 2 | CloudShell 환경 생성 시 `cloudshell:CreateEnvironment ... explicit deny in a service control policy` | 같은 조직 SCP가 CloudShell 환경 생성을 차단했습니다. | CloudShell 대신 로컬 AWS CLI 프로필(`practice-user`)로 `aws sts get-caller-identity` 신분 검증을 수행했습니다. |
| 3 | 새 콘솔 IAM 사용자 생성·상세 화면에 콘솔 비밀번호 설정 UI가 없음 (검토 화면 `콘솔 암호 유형: None`, 보안 자격 증명 탭에 `Console sign-in` 섹션 부재) | 새 콘솔 빌드에서 IAM 사용자 콘솔 액세스 관리 UI가 제거돼 있었습니다. | 액세스 키를 발급받아 로컬 AWS CLI로 전환했습니다. |

시점·조치 결과·수정 반영 위치 (시점은 오류 발생 시각이 별도로 기록되지 않은 항목이 있어, 타임라인의 앞뒤 사건으로만 한정해 적었습니다):

| # | 시점 | 조치 결과 | 수정 반영 위치 |
| --- | --- | --- | --- |
| 1 | 인스턴스 생성(16:47 KST) 전 — 서울에서 조회가 실패한 뒤 시드니로 전환 | 시드니 `describe-instances` → `[]`와 AMI 조회 성공으로 대체 경로 확인 | `docs/run-log.md` §1 리전·비고, `README.md` 스펙과의 차이·요구사항 매칭, 이 문서 1번 |
| 2 | 신분 확인(16:30 KST) 전 — CloudShell 생성 실패 후 로컬 CLI로 대체 | 로컬 CLI `aws sts get-caller-identity`로 ARN 확인 성공 | `docs/run-log.md` §1 비고, `README.md` 1단계 설명, 이 문서 2번 |
| 3 | `practice-user` 생성(16:26 KST) 시 — 콘솔 비밀번호 UI 부재 확인 | 액세스 키 발급과 로컬 CLI 프로필 등록으로 16:30 신분 확인까지 진행 | `docs/run-log.md` §1 비고, `README.md` 1단계 설명, 이 문서 3번 |
