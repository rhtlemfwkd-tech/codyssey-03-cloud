"""call_once.py 검증: 키 누출 방지, 누락 시 힌트+비0, 응답 원문 그대로 출력."""

import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import call_once


class FakeResponse:
    def __init__(self, status, body):
        self.status = status
        self._body = body.encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


ENV = {
    "AI_API_URL": "https://example.invalid/v1/chat/completions",
    "AI_API_MODEL": "test-model",
    "AI_API_KEY": "SECRET-VALUE-NEVER-PRINTED",
}


class CallOnceTest(unittest.TestCase):
    def run_main(self, env, urlopen_side_effect):
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(call_once.urllib.request, "urlopen", urlopen_side_effect), \
             redirect_stdout(io.StringIO()) as out:
            code = call_once.main(["한 문장으로 자기소개를 써 주세요"])
        return code, out.getvalue()

    def test_missing_env_exits_2_with_hint_and_no_key(self):
        code, out = self.run_main({}, mock.MagicMock())
        self.assertEqual(code, 2)
        self.assertIn("AI_API_KEY", out)
        self.assertIn("힌트", out)

    def test_success_prints_status_and_raw_body_without_key(self):
        def fake_urlopen(request):
            # 키는 Authorization 헤더로만 가고 출력에는 없어야 한다.
            self.assertTrue(request.get_header("Authorization").startswith("Bearer "))
            return FakeResponse(200, '{"choices":[{"message":{"content":"안녕하세요."}}]}')

        code, out = self.run_main(dict(ENV), fake_urlopen)
        self.assertEqual(code, 0)
        self.assertIn("[상태 코드] 200", out)
        self.assertIn('{"choices":[{"message":{"content":"안녕하세요."}}]}', out)
        self.assertNotIn("SECRET-VALUE-NEVER-PRINTED", out)

    def test_http_error_returns_nonzero_with_raw_body(self):
        import http.client
        import urllib.error

        def fake_urlopen(request):
            raise urllib.error.HTTPError(
                request.full_url, 401, "Unauthorized", http.client.HTTPMessage(), io.BytesIO(b'{"error":"bad key"}')
            )

        code, out = self.run_main(dict(ENV), fake_urlopen)
        self.assertEqual(code, 1)
        self.assertIn("[상태 코드] 401", out)
        self.assertIn('{"error":"bad key"}', out)
        self.assertNotIn("SECRET-VALUE-NEVER-PRINTED", out)


if __name__ == "__main__":
    unittest.main()
