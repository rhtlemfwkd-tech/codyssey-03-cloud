# 클라우드 자원 점검 및 정리 체크리스트

실습에 사용한 모든 AWS 자원의 식별자, 생성 시각, 과금 시작 시점, 그리고 정리 후 재조회 결과를 기록한 문서입니다.
자원 식별자는 `docs/run-log.md`와 동일하며, API 키·비밀번호·키 파일 내용은 포함하지 않았습니다.

## 자원 목록

| 자원 | 식별자 | 생성 시각 | 과금 시작 시점 | 생성 방식 | 정리 전 상태 | 정리 후 조회 결과 |
| --- | --- | --- | --- | --- | --- | --- |
| EC2 인스턴스 | `i-0931756b91486eaf4` | 2026-12-21T07:47:12+00:00 (16:47:12 KST) | 실행 상태가 되는 순간부터 (초 단위 과금) | 직접 생성 | `running` (공인 IPv4 `13.211.111.172` → 재시작 후 `3.25.122.22`) | `describe-instances` 상태 `terminated` |
| 키페어 | `codyssey-03` (`key-03900b53727c368fc`) | 2026-12-21 16:40 KST (로컬 파일 생성 시각) | 과금 없음 | 직접 생성 | 존재 | `describe-key-pairs` → `[]` |
| EBS 볼륨 (가상 디스크) | 루트 볼륨 (종료 시 자동 삭제) | 인스턴스와 동일 | 볼륨 생성 시점부터 (GiB·월 단위) | 동반 생성 | 인스턴스에 부착됨 | `describe-volumes` → `[]` |
| 보안 그룹 (방화벽) | `sg-07ec9a521da1626a7` (`codyssey-03-sg`) | 해당 없음 | 과금 없음 | 직접 생성 | `codyssey-03-sg` + SSH 규칙 `sgr-0b2b168b9afe06394` 존재 | `describe-security-groups` → `["default"]`만 남음 |
| 공인 IPv4 주소 | `13.211.111.172` → 재시작 후 `3.25.122.22` | 해당 없음 | 실행 중인 인스턴스에 붙어 있는 동안 과금 없음 | 동반 할당 | 인스턴스에 부착됨 | 인스턴스 종료 상태로 해제 확인 |

조작별 직접·동반 생성 구분:

| 조작 | 직접 생성 | 동반 생성 (자동으로 함께 생김) |
| --- | --- | --- |
| 인스턴스 실행 (`RunInstances`) | EC2 인스턴스 | 루트 EBS 볼륨 (`DeleteOnTermination`으로 종료 시 함께 삭제), 공인 IPv4 주소 자동 할당 |
| 키페어 생성 | 키페어 `codyssey-03` | 없음 |
| 보안 그룹 생성과 규칙 추가 | 보안 그룹 `codyssey-03-sg`, SSH 규칙 `sgr-0b2b168b9afe06394` | 없음 |

즉 EBS 루트 볼륨과 공인 IPv4 주소는 따로 만들지 않고 인스턴스 실행과 함께 따라온 것이며, 인스턴스를 종료하면 이 둘은 함께 사라집니다. 키페어와 보안 그룹은 별도 조작으로 직접 만들었으므로 종료만으로는 남고, 따로 삭제한 뒤 재조회로 확인했습니다.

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

**재조회 결과 요약 (한 문장):** 정리 후 재조회 결과 인스턴스는 `terminated`, 키페어와 EBS 볼륨은 `[]`(0개), 보안 그룹은 `default`만, 공인 IPv4 주소는 해제되어 실습으로 만든 자원이 추가로 남아 있지 않습니다.

## 자원별 과금 시작 시점과 비용 발생 여부

| 자원 | 과금 시작 | 정지 시 | 종료 시 |
| --- | --- | --- | --- |
| EC2 인스턴스 (`t3.micro`) | 실행 상태가 되는 순간부터 초 단위 | 인스턴스 요금은 멈춤 | 과금 종료 |
| EBS 루트 볼륨 | 볼륨 생성 시점부터 용량(GiB) 단위 | 계속 과금됨 | 기본 설정(`DeleteOnTermination`)으로 함께 삭제되어 추가 과금 없음 |
| 공인 IPv4 주소 | 실행 중인 인스턴스에 붙어 있는 동안 과금 없음 | 인스턴스가 정지되면 해제됨 | 자동 해제됨 |
| 키페어와 보안 그룹 | 과금 대상 아님 | 과금 대상 아님 | 과금 대상 아님 |
- **계정 크레딧 (실측 확인, 2026-12-22 KST)**: AWS 결제 콘솔(`Billing → Credits`)에서 확인한 이번 실습 구간(16:47~18:13 KST, 약 1.5시간)의 예상 사용액은 **`$0.03`**입니다. EC2 인스턴스 실행 완료 보너스(`Explore AWS: Launch an instance using EC2`)로 `$20.00`이 추가 지급돼 총 예상 잔액은 **`$119.97`**(`AWS Free Tier` `$99.97` + `Explore AWS` `$20.00`)입니다.

![실습 후 AWS 크레딧 사용량과 잔액](screenshots/06-billing-credits-after-cleanup.png)
