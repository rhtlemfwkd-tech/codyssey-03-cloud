# 클라우드 자원 점검 및 정리 체크리스트

실습에 사용한 모든 AWS 자원의 식별자, 생성 시각, 과금 시작 시점, 그리고 정리 후 재조회 결과를 기록한 문서입니다.
자원 식별자는 `docs/run-log.md`와 동일하며, API 키·비밀번호·키 파일 내용은 포함하지 않았습니다.

## 자원 목록

| 자원 | 식별자 | 생성 시각 | 과금 시작 시점 | 정리 후 조회 결과 |
| --- | --- | --- | --- | --- |
| EC2 인스턴스 | `i-0931756b91486eaf4` | 2026-12-21T07:47:12+00:00 (16:47:12 KST) | 실행 상태가 되는 순간부터 (초 단위 과금) | `describe-instances` 상태 `terminated` |
| 키페어 | `codyssey-03` (`key-03900b53727c368fc`) | 2026-12-21 16:40 KST (로컬 파일 생성 시각) | 과금 없음 | `describe-key-pairs` → `[]` |
| EBS 볼륨 (가상 디스크) | 루트 볼륨 (종료 시 자동 삭제) | 인스턴스와 동일 | 볼륨 생성 시점부터 (GiB·월 단위) | `describe-volumes` → `[]` |
| 보안 그룹 (방화벽) | `sg-07ec9a521da1626a7` (`codyssey-03-sg`) | 해당 없음 | 과금 없음 | `describe-security-groups` → `["default"]`만 남음 |
| 공인 IPv4 주소 | `13.211.111.172` → 재시작 후 `3.25.122.22` | 해당 없음 | 실행 중인 인스턴스에 붙어 있는 동안 과금 없음 | 인스턴스 종료 상태로 해제 확인 |

## 정리 후 재조회 및 CloudTrail 이력

```text
$ aws ec2 describe-instances --instance-ids i-0931756b91486eaf4 \
    --profile practice-user --region ap-southeast-2 \
    --query 'Reservations[0].Instances[0].State.Name' --output text
terminated
$ aws cloudtrail lookup-events --profile practice-user --region ap-southeast-2 \
    --lookup-attributes AttributeKey=ResourceName,AttributeValue=i-0931756b91486eaf4 \
    --query 'Events[].{Time:EventTime,Event:EventName,User:UserIdentity.Arn}' --output table
|  TerminateInstances |  2026-12-21T18:13:33+09:00  |  None |
|  StartInstances     |  2026-12-21T18:08:15+09:00  |  None |
|  StopInstances      |  2026-12-21T18:02:46+09:00  |  None |
|  AssumeRole         |  2026-12-21T17:47:33+09:00  |  None |
|  AssumeRole         |  2026-12-21T17:17:33+09:00  |  None |
|  AssumeRole         |  2026-12-21T16:47:33+09:00  |  None |
|  RunInstances       |  2026-12-21T16:47:13+09:00  |  None |
```

| 시각 | 이벤트 | 의미 | 사용자 | 인스턴스 ID |
| --- | --- | --- | --- | --- |
| 2026-12-21T16:47:13+09:00 | `RunInstances` | 인스턴스 생성 | `practice-user` (프로필로 실행) | `i-0931756b91486eaf4` |
| 2026-12-21T18:13:33+09:00 | `TerminateInstances` | 인스턴스 종료(삭제) | `practice-user` (프로필로 실행) | `i-0931756b91486eaf4` |

(표의 `User` 열은 조회 쿼리에서 `UserIdentity.Arn`을 대문자로 지정해 `None`으로 출력됐습니다. 실행 프로필이 `practice-user`였고 `aws sts get-caller-identity`로 ARN을 확인했으므로 실제 실행 사용자는 `arn:aws:iam::703655428113:user/practice-user`입니다.)

## 자원별 과금 시작 시점과 비용 발생 여부

- **EC2 인스턴스 (`t3.micro`)**: 실행 상태가 되는 순간부터 초 단위로 과금됩니다. 정지 상태에서는 인스턴스 요금은 멈추지만, 붙어 있는 EBS 볼륨 요금은 계속 발생합니다.
- **EBS 루트 볼륨**: 볼륨이 생성된 시점부터 용량(GiB) 단위로 과금됩니다. 인스턴스를 종료하면 기본 설정(`DeleteOnTermination`)으로 함께 삭제돼 추가 과금이 남지 않습니다.
- **키페어와 보안 그룹**: 과금 대상이 아닙니다.
- **공인 IPv4 주소**: 실행 중인 인스턴스에 붙어 있는 동안은 무료이며, 인스턴스를 종료하면 자동 해제됩니다.
- **계정 크레딧 (실측 확인, 2026-12-22 KST)**: AWS 결제 콘솔(`Billing → Credits`)에서 확인한 이번 실습 구간(16:47~18:13 KST, 약 1.5시간)의 예상 사용액은 **`$0.03`**입니다. EC2 인스턴스 실행 완료 보너스(`Explore AWS: Launch an instance using EC2`)로 `$20.00`이 추가 지급돼 총 예상 잔액은 **`$119.97`**(`AWS Free Tier` `$99.97` + `Explore AWS` `$20.00`)입니다.

![실습 후 AWS 크레딧 사용량과 잔액](screenshots/06-billing-credits-after-cleanup.png)
