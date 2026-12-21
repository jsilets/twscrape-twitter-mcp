"""The _guard decorator: tools return readable MCP errors, never raise."""

import asyncio
import inspect


from twscrape_twitter_mcp import server


def test_guard_passes_through_return_value():
    @server._guard
    async def ok(x):
        return f"got {x}"

    assert asyncio.run(ok("hi")) == "got hi"


def test_guard_turns_value_error_into_mcp_error():
    @server._guard
    async def boom():
        raise ValueError("bad id")

    out = asyncio.run(boom())
    assert out.is_error is True
    assert out.content[0].text == "Invalid input: bad id"


def test_guard_turns_any_exception_into_masked_mcp_error():
    @server._guard
    async def boom():
        raise RuntimeError("no account available")

    out = asyncio.run(boom())
    assert out.is_error is True
    assert "could not be completed" in out.content[0].text
    # The raw exception text must not leak to the agent.
    assert "no account available" not in out.content[0].text


def test_guard_preserves_name_and_signature():
    # FastMCP builds the tool schema from the wrapped function's signature, so
    # functools.wraps must keep name and parameters intact through the decorator.
    @server._guard
    async def sample(url_or_id: str, limit: int = 50) -> str:
        return url_or_id

    assert sample.__name__ == "sample"
    params = list(inspect.signature(sample).parameters)
    assert params == ["url_or_id", "limit"]


def test_guard_reports_twscrape_parse_error():
    from twscrape import ParseError

    @server._guard
    async def boom():
        raise ParseError("Failed to parse tweet 1")

    out = asyncio.run(boom())
    assert out.is_error is True
    assert "could not parse" in out.content[0].text


def test_guard_reports_cloudflare_challenge():
    from twscrape import XClIdParseError

    @server._guard
    async def boom():
        raise XClIdParseError("Cloudflare challenge page served instead of X web app")

    out = asyncio.run(boom())
    assert out.is_error is True
    text = out.content[0].text
    assert "Cloudflare challenge page served instead of X web app" in text
    assert "different network or proxy" in text
    assert "newer twscrape" not in text


def test_guard_reports_x_web_build_change():
    from twscrape import XClIdParseError

    @server._guard
    async def boom():
        raise XClIdParseError("Signing script not found (assets: 1 loaded, 1 failed)")

    out = asyncio.run(boom())
    assert out.is_error is True
    text = out.content[0].text
    assert "Signing script not found (assets: 1 loaded, 1 failed)" in text
    assert "newer twscrape" in text
    assert "Cloudflare" not in text
    assert "proxy" not in text
