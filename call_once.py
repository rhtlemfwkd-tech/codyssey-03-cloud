"""AI API를 한 번 호출하고 상태 코드와 응답 본문 원문을 그대로 출력한다.

표준 라이브러리만 사용한다. 키는 환경변수 AI_API_KEY에서만 읽으며
절대 출력하지 않는다. 누락된 환경변수가 있으면 힌트와 함께 exit 2.

필요한 환경변수:
  AI_API_URL     OpenAI 호환 chat completions 엔드포인트 (예: https://api.openai.com/v1/chat/completions)
  AI_API_MODEL   사용할 모델 이름
  AI_API_KEY     API 키 (값은 코드/제출물에 넣지 않는다)

사용법:
  AI_API_KEY=... AI_API_URL=... AI_API_MODEL=... python3 call_once.py "한 문장으로 자기소개를 써 주세요"
"""

import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_PROMPT = "한 문장으로 자기소개를 써 주세요"


def missing_env(names):
    return [name for name in names if not os.environ.get(name)]


def call(prompt):
    url = os.environ["AI_API_URL"]
    payload = {
        "model": os.environ["AI_API_MODEL"],
        "messages": [{"role": "user", "content": prompt}],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {os.environ['AI_API_KEY']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        # 오류 응답도 상태 코드와 본문 원문 그대로 기록한다 (401/403/429 등).
        return exc.code, exc.read().decode("utf-8", errors="replace")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    missing = missing_env(["AI_API_URL", "AI_API_MODEL", "AI_API_KEY"])
    if missing:
        print(f"[오류] 환경변수 누락: {', '.join(missing)}")
        print("[힌트] AI_API_URL, AI_API_MODEL, AI_API_KEY를 셸에서 export한 뒤 다시 실행하세요. 키 값은 코드나 문서에 적지 마세요.")
        return 2
    prompt = argv[0] if argv else DEFAULT_PROMPT
    status, body = call(prompt)
    print(f"[요청] {prompt}")
    print(f"[상태 코드] {status}")
    print(f"[응답 본문 원문] {body}")
    return 0 if 200 <= status < 300 else 1


if __name__ == "__main__":
    raise SystemExit(main())
