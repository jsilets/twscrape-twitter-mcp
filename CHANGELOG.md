# Changelog

All notable changes to this project are documented here. The format is loosely
based on [Keep a Changelog](https://keepachangelog.com/), and the project follows
semantic-ish versioning while in `0.x`.

## [Unreleased]

## [0.1.9]

### Changed
- Bumped twscrape from 0.21.1 to 0.22.0. It fixes requests that failed with an
  empty 404 in about 1 X session in 10. It also fixes signing when X links a
  script bundle with a tilde in its URL. It stops using accounts that X restricts
  to read-only mode for search and list timelines.
- twscrape 0.22.0 migrates the accounts database to schema v5. twscrape 0.21.1
  cannot read a v5 database, so upgrade every server that shares the database.

## [0.1.8]

### Fixed
- Tools no longer report every `XClIdParseError` as a Cloudflare challenge page.
  twscrape raises this error in 8 places, and only 1 of them is a Cloudflare
  challenge. The others mean that X changed its web build. The error message now
  includes the twscrape text. It suggests a new network only for a Cloudflare
  challenge, and a newer twscrape release for the other causes (#57).

## [0.1.7]

### Changed
- Bumped pinned `twscrape` to `0.21.1`. This release fixes
  `XClIdParseError: Signing script not found`, which occurs when X serves an
  account its new x-web build. It marks an account inactive when X no longer
  accepts its session, until `twscrape reactivate`. Before this, twscrape
  retried the account every 15 minutes. It also releases an account lock at the
  correct time. Before this, a lock could stay until midnight UTC. Verified
  with unit tests and a live `smoke` read.
- Dependabot now opens the `twscrape` bump PR and checks daily. The
  `twscrape-watch` workflow opens an issue only when a release has no open
  Dependabot PR.

## [0.1.6]

### Added
- `read_tweet` and `read_thread` now return the body of an X Article: the
  title, cover image, text with bold and links, lists, and inline media. Before
  this, an Article post returned only its t.co link. twscrape 0.21.0 sends the
  TweetDetail field toggles that make X return the body, and parses it into
  `tweet.article` (vladkens/twscrape#323). The formatter renders that object.
- Images, videos, and GIFs now show their alt text when the post has it.
- A post that quotes an unavailable post now links the quoted post id. Before
  this, the quote disappeared from the output.
- Tools now return a specific error when X sends data that twscrape cannot
  parse, and when X serves a Cloudflare challenge page. twscrape 0.21.0 raises
  `ParseError` and `XClIdParseError` for these cases, where 0.20.1 returned
  `None`.

### Dependencies
- Bumped `twscrape` 0.20.1 to 0.21.0. It adds Article parsing and makes
  curl-cffi the default HTTP backend. It also moves to the next account on a
  rate limit or a suspended account, and fixes dropped tweets from authors
  without a full profile. `twscrape-twitter-mcp` no longer needs its own
  TweetDetail request, so `articles.py` is removed.
- Widened the `fastmcp` bound to `>=3.4.2,<5` and made the server import
  `ToolResult` from `fastmcp.tools` instead of `fastmcp.tools.tool`. fastmcp 4
  renamed that module to `fastmcp.tools.base`, so the old path stopped
  resolving and the server failed to import. The package-level path works on
  both 3.x and 4.x.

### Fixed
- `server.json` and `__version__` now match the package version. They still
  said 0.1.4 and 0.1.3.
- The tests that import the server now import it directly instead of using
  `pytest.importorskip`. The skip turned an import failure into four silently
  skipped modules, so a broken server still produced a green test run.

## [0.1.5]

### Dependencies
- Bumped `twscrape` 0.20.0 to 0.20.1. X changed its web build to 16-character
  chunk hashes, which broke client-transaction-id generation and made every
  read fail with `XClIdParseError`. The bump also restores user lookup by
  numeric ID and refreshes GraphQL operation IDs.

## [0.1.4]

### Dependencies
- Bumped `twscrape` 0.19.2 to 0.20.0. This brings current X GraphQL operation
  IDs plus parser, pagination, cookie-session status, retry, and
  client-transaction-id fixes.

## [0.1.3]

### Security
- CDP session capture now persists only X/Twitter cookies and restricts local
  session-file permissions where supported.
- HTTP refuses non-localhost binding without `TWSCRAPE_TWITTER_MCP_AUTH_TOKEN`.
- Bearer-token comparison is timing-safe, and 401 responses include
  `WWW-Authenticate: Bearer`.

### Changed
- The package now starts the stdio MCP server when invoked without a subcommand,
  so MCP registry launches (`uvx twscrape-twitter-mcp`) work.
- Tool failures never raise: they return readable markdown with the MCP
  `isError` flag set. Tools publish read-only annotations, and tool inputs have
  bounded schemas.
- `auth_status` replaces the stateful MCP `login` tool. Browser login remains a
  local CLI command.
- Server metadata reports the package version instead of FastMCP's version.

### Added
- Tweet output now renders attached media (image, video, and GIF URLs, with the
  highest-quality video variant and humanized duration) and external links.
  Agents previously lost these entirely.
- `user_profile(username)` tool: reads a user's profile by handle and returns it
  as markdown (bio, location, follower/following/tweet counts, join date, url).
- `user_timeline(username, limit=40, include_replies=False)` tool: a user's
  recent posts as markdown, newest first, with an option to include replies.

### Fixed
- `auth_status` no longer reports a live BYO-cookie session as "No active X
  session." It now counts `active` accounts (what the pool dispatches reads on),
  instead of also requiring twscrape's `logged_in` flag, which cookie sessions
  leave False.

### Dependencies
- Bumped `twscrape` 0.19.1 to 0.19.2. X now serves anonymous web clients a build
  that omits the client-transaction-id signing assets, so 0.19.1 could no longer
  generate transaction ids and every read failed. 0.19.2 fetches those assets
  with account cookies, which still return the assets the parser needs.

## [0.1.2]

### Changed
- Bumped pinned `twscrape` to `0.19.1` (updated GraphQL operation IDs for current
  X API compatibility). Verified with unit tests + a live `smoke` read.

### Added
- `CONTRIBUTING.md` with scope/non-goals and the twscrape bump ritual.
- Dependabot config to auto-open `twscrape` and GitHub Actions bump PRs.
- `SECURITY.md`, pull-request template, and this changelog.

## [0.1.1]
- Release via PyPI Trusted Publishing (OIDC).

## [0.1.0]
- Initial public release: read-only MCP server over twscrape (read_tweet,
  read_thread, read_replies, read_quotes, search) with stdio + Streamable HTTP
  transports.
