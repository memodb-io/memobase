import json
from unittest.mock import MagicMock
from urllib.parse import parse_qsl, urlparse

from memobase.core.entry import User


def _mock_user():
    class MockResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"errno": 0, "errmsg": "", "data": {"context": "ok", "events": []}}

    class MockClient:
        def __init__(self):
            self.last_url = None

        def get(self, url):
            self.last_url = url
            return MockResp()

    mock = MockClient()
    return User(project_client=MagicMock(client=mock), user_id="testuser"), mock


def test_context_encodes_chats_with_special_chars():
    user, mock = _mock_user()
    question = "Do I prefer C++ or C#? Tom & Jerry, 100% sure"
    user.context(chats=[{"role": "user", "content": question}])

    parsed = dict(parse_qsl(urlparse(mock.last_url).query))
    decoded = json.loads(parsed["chats_str"])
    assert decoded[0]["content"] == question


def test_search_event_encodes_query():
    user, mock = _mock_user()
    query = "C++ & C# comparison?"
    user.search_event(query=query)

    parsed = dict(parse_qsl(urlparse(mock.last_url).query))
    assert parsed["query"] == query
