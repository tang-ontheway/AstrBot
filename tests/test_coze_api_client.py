from unittest.mock import MagicMock

import pytest

from astrbot.core.agent.runners.coze.coze_api_client import CozeAPIClient


@pytest.mark.asyncio
async def test_chat_messages_joins_data_lines_before_decoding_json():
    response = MagicMock(status=200)
    response.content.__aiter__.return_value = [
        b"event: conversation.message.delta\r\n",
        b'data: {"type": "answer",\r\n',
        b'data: "content": "hello"}\r\n',
        b"\r\n",
        b"event: conversation.chat.completed\n",
        b'data: {"id": "second"}\n',
        b"\n",
    ]
    client = CozeAPIClient(api_key="test")
    session = MagicMock()
    session.post.return_value.__aenter__.return_value = response
    client.session = session

    events = [event async for event in client.chat_messages("bot", "user")]
    assert events == [
        {
            "event": "conversation.message.delta",
            "data": {"type": "answer", "content": "hello"},
        },
        {"event": "conversation.chat.completed", "data": {"id": "second"}},
    ]
