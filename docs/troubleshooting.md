# 오류 및 조치 기록

> 실습 중 발생한 오류만, 오류 메시지 원문과 수행한 조치를 짝으로 기록한다.
> 발생하지 않은 오류를 미리 채우지 않는다. 발생하지 않았다면 아래에 `발생한 오류 없음`이라고 적는다.
> 참고: 401은 키 문제, 403은 권한이나 크레딧 문제(일부 서비스의 기본 요청 헤더 User-Agent 차단 포함),
> 429는 호출 한도 초과, 응답이 없으면 타임아웃이다. 뜻은 서비스마다 조금 다르므로 상태 코드와 오류 메시지부터 읽는다.

| # | 발생한 오류 메시지 (원문) | 원인으로 좁힌 지점 | 수행한 조치 |
| --- | --- | --- | --- |
| 1 | `An error occurred (UnauthorizedOperation) ... ec2:DescribeInstances with an explicit deny in a service control policy: arn:aws:organizations::610811817686:policy/o-gymnq1kt3i/service_control_policy/p-6b78qfe7` (`ap-northeast-2`에서 읽기·쓰기 전부 동일) | 조직 SCP가 리전 밖 EC2 동작을 차단. 콘솔도 "Region Asia Pacific (Seoul) unavailable — Your project is assigned to Asia Pacific (Sydney) ap-southeast-2. To access other commercial AWS Regions, upgrade your plan" | `ap-southeast-2`에서 재확인: `describe-instances` → `[]`, Ubuntu 22.04 AMI `ami-03edc27ca9ef3dc2c` 조회 성공. 실습 리전을 `ap-southeast-2`로 변경해 진행하고, 서울(`ap-northeast-2`) 요건과의 차이는 이 기록으로 남긴다. |
| 2 | CloudShell 환경 생성 시 `cloudshell:CreateEnvironment ... explicit deny in a service control policy` | 같은 조직 SCP가 CloudShell 환경 생성을 차단 | CloudShell을 버리고 로컬 AWS CLI 프로필(`practice-user`)로 `aws sts get-caller-identity` 신분 검증을 수행했다. |
| 3 | 새 콘솔 IAM 사용자 생성/상세 화면에 콘솔 비밀번호 설정 UI가 없음 (검토 화면 "콘솔 암호 유형: None", 보안 자격 증명 탭에 Console sign-in 섹션 부재) | 새 콘솔 빌드에서 IAM 사용자 콘솔 액세스 관리 UI가 제거됨 | 액세스 키를 발급받아 로컬 CLI로 전환했다. |

발생한 오류 없음
