# 스크린샷 증거

실제 브라우저에서 캡처한 콘솔 화면과 실행 출력 설명 캡처를 구분해 보관합니다.
터미널 출력 원문은 `docs/run-log.md`와 `docs/cleanup-checklist.md`가 1차 증거이며, 콘솔 스크린샷은 계정 상태와 오류 화면을 보완합니다.

## AWS 콘솔 화면 원본

| 파일 | 찍은 시각 | 무엇을 보여주는가 | 매칭 요구사항 |
| --- | --- | --- | --- |
| `01-practice-user-created.png` | 2026-12-21 15:42 KST | IAM 사용자 `practice-user` 상세 — ARN `arn:aws:iam::703655428113:user/practice-user`, 생성 시각 2026-12-21 06:26 UTC, 보안 자격 증명 탭 | D1 (IAM 실습 사용자) |
| `02-cloudshell-scp-error.png` | 2026-12-21 15:56 KST | CloudShell 환경 생성 실패 — `cloudshell:CreateEnvironment` explicit deny (조직 SCP) | D1 대체 경로 (`troubleshooting.md` 2번) |
| `03-security-credentials-no-console-signin.png` | 2026-12-21 16:06 KST | 보안 자격 증명 탭 하단 — `Console sign-in` 섹션 부재, CodeCommit·Keyspaces 카드만 표시 | D1 대체 경로 (`troubleshooting.md` 3번) |
| `04-iam-signin-form.png` | 2026-12-21 14:45 KST | IAM 사용자 로그인 폼 (계정 ID·사용자명·비밀번호) | D1 (콘솔 접속 시도) |
| `05-team-page.png` | 2026-12-21 16:04 KST | `settings.aws.com/team` — 사람 사용자는 팀 페이지로 관리한다는 안내 | D1 대체 경로 탐색 |
| `06-billing-credits-after-cleanup.png` | 2026-12-22 14:32 KST | `settings.aws.com/billing/credits` — 실습 후 예상 사용액 `$0.03`, `Explore AWS` 보너스 `$20.00` 포함 예상 잔액 `$119.97` | D6 (정리 후 과금·크레딧 실측 증거) |

터미널에서 확인한 항목(인스턴스 생성·SSH·HTTP 200·AI API 200·정리·CloudTrail)은 스크린샷 대신 `docs/run-log.md`와 `docs/cleanup-checklist.md`의 출력 원문으로 증명합니다.

## 과정 설명 캡처 (`guide-1.png` ~ `guide-6.png`)

`docs/run-log.md`와 `docs/cleanup-checklist.md`의 출력 원문을 단계별 카드로 렌더링해 캡처한 이미지입니다.
README의 `과제 요구사항과 수행과정` 섹션에 삽입돼 있으며, 원본 터미널 출력이 1차 증거이고 이 캡처는 출력 결과를 쉽게 읽을 수 있도록 돕는 설명용입니다.
