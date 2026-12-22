# 오류 및 조치 기록

실습 중 실제로 발생한 오류만 오류 메시지 원문, 원인, 조치 내용과 함께 기록했습니다.

(참고: HTTP/API 오류 코드는 보통 `401`은 키 인증 문제, `403`은 권한이나 크레딧 부족, `429`는 호출 한도 초과, 응답 없음은 타임아웃을 뜻합니다. 서비스마다 세부 의미가 다르므로 상태 코드와 오류 메시지를 함께 읽어야 합니다.)

| # | 발생한 오류 메시지 (원문) | 원인으로 좁힌 지점 | 수행한 조치 |
| --- | --- | --- | --- |
| 1 | `An error occurred (UnauthorizedOperation) ... ec2:DescribeInstances with an explicit deny in a service control policy: arn:aws:organizations::610811817686:policy/o-gymnq1kt3i/service_control_policy/p-6b78qfe7` (`ap-northeast-2`에서 읽기·쓰기 전부 동일) | AWS 조직의 상위 제한 정책(SCP)이 배정된 리전 밖의 EC2 동작을 차단했습니다. 콘솔에서도 `Region Asia Pacific (Seoul) unavailable — Your project is assigned to Asia Pacific (Sydney) ap-southeast-2. To access other commercial AWS Regions, upgrade your plan` 안내가 표시됐습니다. | `ap-southeast-2`에서 다시 확인해 `describe-instances` → `[]`, Ubuntu 22.04 AMI(`ami-03edc27ca9ef3dc2c`) 조회에 성공했습니다. 실습 리전을 `ap-southeast-2`로 변경해 진행하고, 서울(`ap-northeast-2`) 스펙과의 차이를 이 문서에 남겼습니다. |
| 2 | CloudShell 환경 생성 시 `cloudshell:CreateEnvironment ... explicit deny in a service control policy` | 같은 조직 SCP가 CloudShell 환경 생성을 차단했습니다. | CloudShell 대신 로컬 AWS CLI 프로필(`practice-user`)로 `aws sts get-caller-identity` 신분 검증을 수행했습니다. |
| 3 | 새 콘솔 IAM 사용자 생성·상세 화면에 콘솔 비밀번호 설정 UI가 없음 (검토 화면 `콘솔 암호 유형: None`, 보안 자격 증명 탭에 `Console sign-in` 섹션 부재) | 새 콘솔 빌드에서 IAM 사용자 콘솔 액세스 관리 UI가 제거돼 있었습니다. | 액세스 키를 발급받아 로컬 AWS CLI로 전환했습니다. |
