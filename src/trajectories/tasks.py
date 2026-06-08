"""Task bank for the trajectory generator.

A Task is one research challenge we ask the agent to solve. This module says what
a task is and holds the hand-picked seed set we start from -- the raw input that
generation later turns into trajectories.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from trajectories.schema import Difficulty, NonEmptyText, Slug


class Task(BaseModel):
    """One research challenge for the agent to attempt.

    `prompt` is the instruction the agent sees. `difficulty` is our own label, used
    to keep the bank balanced and to let dataset users filter by it.
    """

    id: Slug = Field(description="Unique identifier for the task, e.g. 'wr-001'.")
    prompt: NonEmptyText = Field(description="The research task as given to the agent.")
    difficulty: Difficulty = Field(description="Our estimate of how hard the task is.")


# Hand-picked starter set: solvable with free, no-login web tools, with checkable
# answers, and weighted toward multi-step tasks -- the scarce, valuable case.
SEED_TASKS: list[Task] = [
    Task(
        id="wr-001",
        difficulty=Difficulty.EASY,
        prompt=(
            "What is the latest stable version of Python, and on what date was it "
            "released? Cite the official source."
        ),
    ),
    Task(
        id="wr-002",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "Find the official documentation for the Pydantic library, state which "
            "major version is current, and name two features it lists for that "
            "version. Cite your sources."
        ),
    ),
    Task(
        id="wr-003",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "Find three surveys or review papers from 2023 or later on evaluating "
            "LLM-based agents, and summarize one evaluation challenge they all "
            "mention. Cite each paper."
        ),
    ),
    Task(
        id="wr-004",
        difficulty=Difficulty.HARD,
        prompt=(
            "Find two reputable sources that define the term 'AI agent' differently. "
            "Quote each definition and explain one substantive way they diverge. "
            "Cite both sources."
        ),
    ),
    Task(
        id="wr-005",
        difficulty=Difficulty.HARD,
        prompt=(
            "Using the official Model Context Protocol (MCP) specification and one "
            "independent explainer article, identify one detail the explainer "
            "describes that the spec does not explicitly state. Cite both."
        ),
    ),
    Task(
        id="wr-006",
        difficulty=Difficulty.HARD,
        prompt=(
            "Compare how two different cloud providers describe the pricing model of "
            "their managed Kubernetes service, identify one meaningful difference, "
            "and cite the official pricing page for each."
        ),
    ),
    Task(
        id="wr-007",
        difficulty=Difficulty.EASY,
        prompt=(
            "What is the current Active LTS version of Node.js, and until when is it "
            "supported (its End-of-Life date)? Cite the official source."
        ),
    ),
    Task(
        id="wr-008",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "Since which version of PostgreSQL has the SQL MERGE statement been "
            "available? Cite the official documentation."
        ),
    ),
    Task(
        id="wr-009",
        difficulty=Difficulty.HARD,
        prompt=(
            "Compare the default job timeout in GitHub Actions versus GitLab CI/CD, "
            "identify one meaningful difference, and cite the official documentation "
            "for each."
        ),
    ),
    Task(
        id="wr-010",
        difficulty=Difficulty.HARD,
        prompt=(
            "Using the official HTTP/3 specification (RFC 9114) and one popular "
            "explainer, identify one detail the specification states that the "
            "explainer omits or simplifies. Cite both."
        ),
    ),
    Task(
        id="wr-011",
        difficulty=Difficulty.EASY,
        prompt=(
            "What is the default TCP port that a Redis server listens on? Cite the "
            "official documentation."
        ),
    ),
    Task(
        id="wr-012",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "Which web server software has the largest market share today, and what "
            "share does it hold? Cite your source(s)."
        ),
    ),
    Task(
        id="wr-013",
        difficulty=Difficulty.HARD,
        prompt=(
            "What Monthly Uptime Percentage does Amazon's official Service Level "
            "Agreement commit to for Amazon EC2 at the Region level, and what service "
            "credit applies when it is missed? Cite the official SLA."
        ),
    ),
    Task(
        id="wr-014",
        difficulty=Difficulty.HARD,
        prompt=(
            "Identify one substantive difference between the TLS 1.2 (RFC 5246) and "
            "TLS 1.3 (RFC 8446) handshakes, and cite both specifications."
        ),
    ),
    Task(
        id="wr-015",
        difficulty=Difficulty.EASY,
        prompt=(
            "What is the latest Long Term Support (LTS) release of Ubuntu, and what "
            "is its codename? Cite the official source."
        ),
    ),
    Task(
        id="wr-016",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "According to the official Docker documentation, what can the ADD "
            "instruction in a Dockerfile do that COPY cannot, and which of the two "
            "does Docker recommend by default? Cite the documentation."
        ),
    ),
    Task(
        id="wr-017",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "In which RFC was HTTP/2 originally standardized, and has that RFC since "
            "been obsoleted by a newer one? Cite the official source(s)."
        ),
    ),
    Task(
        id="wr-018",
        difficulty=Difficulty.HARD,
        prompt=(
            "Find two reputable sources comparing the performance of gRPC and REST, "
            "summarize one finding they consistently support, and cite both."
        ),
    ),
    Task(
        id="wr-019",
        difficulty=Difficulty.EASY,
        prompt=(
            "According to the official Semantic Versioning 2.0.0 specification, what "
            "do the three numbers in a MAJOR.MINOR.PATCH version mean -- specifically, "
            "when must each be incremented? Cite the specification."
        ),
    ),
    Task(
        id="wr-020",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "Which password hashing algorithm does OWASP currently recommend as the "
            "first choice for storing passwords, and what configuration parameters "
            "does it recommend for it? Cite the official OWASP guidance."
        ),
    ),
    Task(
        id="wr-021",
        difficulty=Difficulty.HARD,
        prompt=(
            "Compare the default transaction isolation level of PostgreSQL versus "
            "MySQL's InnoDB engine, identify the difference, and cite the official "
            "documentation for each."
        ),
    ),
    Task(
        id="wr-022",
        difficulty=Difficulty.HARD,
        prompt=(
            "Identify one substantive difference between the GNU GPL version 3 and "
            "the MIT license, and cite the official text of each."
        ),
    ),
    Task(
        id="wr-023",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "According to RFC 9110 (HTTP Semantics), what does it mean for an HTTP "
            "request method to be 'idempotent', and which of GET, POST, PUT, and "
            "DELETE are idempotent? Cite the specification."
        ),
    ),
    Task(
        id="wr-024",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "In the OAuth 2.0 framework (RFC 6749), how does the authorization code "
            "grant differ from the client credentials grant in whether a resource "
            "owner (end user) is involved? Cite the specification."
        ),
    ),
    Task(
        id="wr-025",
        difficulty=Difficulty.HARD,
        prompt=(
            "Identify one substantive difference between TCP and UDP, and cite the "
            "official specification for each (RFC 9293 for TCP, RFC 768 for UDP)."
        ),
    ),
    Task(
        id="wr-026",
        difficulty=Difficulty.HARD,
        prompt=(
            "Compare the default maximum allowed size of a client request body in "
            "nginx versus Apache HTTP Server, identify the difference, and cite the "
            "official documentation for each."
        ),
    ),
    Task(
        id="wr-027",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "According to RFC 8259, what character encoding must JSON text use when "
            "exchanged between systems, and may a JSON text's top-level value be any "
            "value or must it be an object or array? Cite the specification."
        ),
    ),
    Task(
        id="wr-028",
        difficulty=Difficulty.MEDIUM,
        prompt=(
            "According to the official Git documentation, what is the difference "
            "between `git fetch` and `git pull`? Cite the documentation."
        ),
    ),
    Task(
        id="wr-029",
        difficulty=Difficulty.HARD,
        prompt=(
            "According to RFC 9562, what is the key difference between a version 4 and "
            "a version 7 UUID, and why does it matter for database keys? Cite the "
            "specification."
        ),
    ),
    Task(
        id="wr-030",
        difficulty=Difficulty.HARD,
        prompt=(
            "Do Python and JavaScript provide arbitrary-precision integers by default? "
            "Identify the difference and cite the official documentation or "
            "specification for each."
        ),
    ),
]
