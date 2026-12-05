"""Clearly labelled sample data used ONLY for frontend UI preview.

No production or live GitHub data is hardcoded here. When a FastAPI backend
is connected in Settings, live API responses replace this preview dataset.
"""

from __future__ import annotations

from datetime import datetime, timezone

from services.schemas import PullRequestReview, ReviewIssue


def get_sample_preview_reviews() -> list[PullRequestReview]:
    """Return clearly labelled sample Python & C++ PR reviews for UI preview."""
    return [
        PullRequestReview(
            id="sample-pr-101",
            repository="acme-org/vision-inference-cpp",
            pr_number=214,
            title="Optimize tensor batch allocator with arena pool",
            author="arjun-dev",
            language="C++",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 29, 14, 20, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/vision-inference-cpp/pull/214",
            branch="perf/arena-tensor-pool",
            files_changed=6,
            summary=(
                "[Sample UI Preview] Automated review of C++20 arena allocator changes. "
                "Overall throughput improvement is sound, but two memory-lifetime risks "
                "and one unchecked alignment edge case require fixes before merge."
            ),
            issues=[
                ReviewIssue(
                    id="iss-101-1",
                    file_name="src/memory/arena_pool.cpp",
                    line_number=84,
                    severity="High",
                    category="Memory Safety",
                    title="Potential use-after-free when pool resets with active tensor views",
                    description=(
                        "`ArenaPool::reset()` reclaims slab memory without verifying that "
                        "outstanding `TensorView` handles have released references."
                    ),
                    recommendation=(
                        "Track active allocations with a debug reference counter or switch "
                        "owning handles to `std::shared_ptr<Slab>` before resetting slabs."
                    ),
                ),
                ReviewIssue(
                    id="iss-101-2",
                    file_name="include/memory/arena_pool.hpp",
                    line_number=47,
                    severity="Medium",
                    category="Alignment & UB",
                    title="Missing power-of-two check for custom byte alignment parameter",
                    description=(
                        "`allocate_aligned(size, alignment)` uses bitmasking `(ptr + alignment - 1) "
                        "& ~(alignment - 1)`, which produces undefined offsets if `alignment` is not a power of two."
                    ),
                    recommendation=(
                        "Add `assert(std::has_single_bit(alignment))` (C++20 `<bit>`) and "
                        "validate non-zero alignment at the public API boundary."
                    ),
                ),
                ReviewIssue(
                    id="iss-101-3",
                    file_name="tests/test_arena_pool.cpp",
                    line_number=119,
                    severity="Low",
                    category="Test Coverage",
                    title="Zero-byte allocation edge case is not covered in unit suite",
                    description=(
                        "Current tests exercise 64B-4KB blocks but skip `allocate_aligned(0, 16)`."
                    ),
                    recommendation=(
                        "Add a unit test confirming whether zero-byte requests return `nullptr` "
                        "or a minimum aligned sentinel pointer."
                    ),
                ),
            ],
        ),
        PullRequestReview(
            id="sample-pr-102",
            repository="acme-org/billing-webhook-service",
            pr_number=148,
            title="Add idempotent Stripe webhook retry queue handler",
            author="priya-sharma",
            language="Python",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 28, 17, 45, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/billing-webhook-service/pull/148",
            branch="feat/webhook-idempotency",
            files_changed=5,
            summary=(
                "[Sample UI Preview] Automated review of Python webhook verification and "
                "retry handling. Signature check ordering and exception handling need "
                "hardening to prevent spoofed payload acceptance."
            ),
            issues=[
                ReviewIssue(
                    id="iss-102-1",
                    file_name="app/webhooks/handler.py",
                    line_number=42,
                    severity="High",
                    category="Security",
                    title="JSON payload parsed and logged prior to HMAC signature verification",
                    description=(
                        "`request.json()` is decoded and written to structured logs before "
                        "`verify_signature()` validates the webhook secret header."
                    ),
                    recommendation=(
                        "Verify the raw request body HMAC signature first using constant-time "
                        "`hmac.compare_digest` before deserializing or logging any payload fields."
                    ),
                ),
                ReviewIssue(
                    id="iss-102-2",
                    file_name="app/webhooks/retry_worker.py",
                    line_number=91,
                    severity="Medium",
                    category="Reliability",
                    title="Bare except clause swallows transient database lock errors",
                    description=(
                        "`except Exception:` logs a warning and returns `True`, causing the "
                        "queue to acknowledge failed events instead of scheduling backoff retries."
                    ),
                    recommendation=(
                        "Catch specific transient exceptions (`TimeoutError`, `OperationalError`) "
                        "and re-raise or return a retryable failure status."
                    ),
                ),
            ],
        ),
        PullRequestReview(
            id="sample-pr-103",
            repository="acme-org/telemetry-ingest-py",
            pr_number=89,
            title="Stream parquet batches directly to object storage",
            author="rohan-k",
            language="Python",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 27, 10, 15, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/telemetry-ingest-py/pull/89",
            branch="perf/parquet-streaming",
            files_changed=4,
            summary=(
                "[Sample UI Preview] Clean streaming refactor. One medium resource-cleanup "
                "issue on multipart abort and one low typing refinement identified."
            ),
            issues=[
                ReviewIssue(
                    id="iss-103-1",
                    file_name="ingest/storage/parquet_writer.py",
                    line_number=67,
                    severity="Medium",
                    category="Resource Management",
                    title="Temporary buffer file not cleaned up when upload raises mid-stream",
                    description=(
                        "`NamedTemporaryFile(delete=False)` remains on ephemeral disk if "
                        "`upload_part` raises an exception prior to the final `os.unlink`."
                    ),
                    recommendation=(
                        "Wrap the temp path in a `try ... finally` block or use `tempfile.TemporaryDirectory()` "
                        "context manager so ephemeral storage does not leak."
                    ),
                ),
                ReviewIssue(
                    id="iss-103-2",
                    file_name="ingest/storage/parquet_writer.py",
                    line_number=23,
                    severity="Low",
                    category="Maintainability",
                    title="Mutable default argument in batch options helper",
                    description=(
                        "`def build_writer(tags: list[str] = [])` shares the default list across calls."
                    ),
                    recommendation=(
                        "Replace the default with `tags: list[str] | None = None` and initialize inside the function."
                    ),
                ),
            ],
        ),
        PullRequestReview(
            id="sample-pr-104",
            repository="acme-org/embedded-can-gateway",
            pr_number=63,
            title="Add zero-copy CAN frame ring buffer parser",
            author="neha-cpp",
            language="C++",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 25, 16, 5, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/embedded-can-gateway/pull/63",
            branch="feat/can-ring-buffer",
            files_changed=7,
            summary=(
                "[Sample UI Preview] Reviewed lock-free single-producer/single-consumer "
                "CAN frame parser. Found one critical bounds check gap and one concurrency ordering issue."
            ),
            issues=[
                ReviewIssue(
                    id="iss-104-1",
                    file_name="src/can/frame_parser.cpp",
                    line_number=112,
                    severity="High",
                    category="Buffer Overflow",
                    title="DLC length field not clamped to maximum CAN payload size (8 bytes)",
                    description=(
                        "`std::memcpy(out.data, raw + 4, frame_dlc)` trusts the wire DLC byte "
                        "without checking `frame_dlc <= 8`, risking stack buffer overflow on malformed frames."
                    ),
                    recommendation=(
                        "Validate `if (frame_dlc > out.data.size()) return ParseError::InvalidDlc;` "
                        "before copying payload bytes."
                    ),
                ),
                ReviewIssue(
                    id="iss-104-2",
                    file_name="include/can/ring_buffer.hpp",
                    line_number=58,
                    severity="High",
                    category="Concurrency",
                    title="Producer tail index published with memory_order_relaxed",
                    description=(
                        "`tail_.store(next, std::memory_order_relaxed)` allows the consumer thread "
                        "to observe the updated index before the written frame bytes are visible."
                    ),
                    recommendation=(
                        "Use `std::memory_order_release` on producer store and `std::memory_order_acquire` "
                        "on consumer load."
                    ),
                ),
                ReviewIssue(
                    id="iss-104-3",
                    file_name="src/can/frame_parser.cpp",
                    line_number=34,
                    severity="Low",
                    category="Code Quality",
                    title="C-style cast used for raw byte pointer conversion",
                    description=(
                        "`(const uint8_t*)buffer` bypasses C++ type-safety checks."
                    ),
                    recommendation=(
                        "Replace with `reinterpret_cast<const std::uint8_t*>(buffer)` or accept `std::span<const std::byte>`."
                    ),
                ),
            ],
        ),
        PullRequestReview(
            id="sample-pr-105",
            repository="acme-org/telemetry-ingest-py",
            pr_number=92,
            title="Add schema evolution validator for incoming JSON events",
            author="vikram-m",
            language="Python",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 24, 9, 30, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/telemetry-ingest-py/pull/92",
            branch="feat/schema-validator",
            files_changed=3,
            summary=(
                "[Sample UI Preview] Well-structured Pydantic v2 schema validator. "
                "No high-severity blockers detected; one low-severity regex compilation optimization suggested."
            ),
            issues=[
                ReviewIssue(
                    id="iss-105-1",
                    file_name="ingest/validators/event_schema.py",
                    line_number=51,
                    severity="Low",
                    category="Performance",
                    title="Regex compiled on every event validation call",
                    description=(
                        "`re.match(r'^[a-z0-9_.-]+$', source)` recompiles the pattern inside the hot loop."
                    ),
                    recommendation=(
                        "Pre-compile `SOURCE_PATTERN = re.compile(r'^[a-z0-9_.-]+$')` at module scope."
                    ),
                ),
            ],
        ),
        PullRequestReview(
            id="sample-pr-106",
            repository="acme-org/vision-inference-cpp",
            pr_number=219,
            title="Expose async inference cancellation token to worker queue",
            author="arjun-dev",
            language="C++",
            status="In Progress",
            reviewed_at=datetime(2026, 11, 30, 8, 10, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/vision-inference-cpp/pull/219",
            branch="feat/stop-token-queue",
            files_changed=4,
            summary=(
                "[Sample UI Preview] Review is currently in progress via webhook trigger. "
                "Preliminary scan completed; awaiting final diff chunk analysis."
            ),
            issues=[],
        ),
        PullRequestReview(
            id="sample-pr-107",
            repository="acme-org/billing-webhook-service",
            pr_number=151,
            title="Refactor invoice PDF metadata serializer",
            author="ananya-py",
            language="Python",
            status="Pending",
            reviewed_at=datetime(2026, 11, 30, 9, 0, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/billing-webhook-service/pull/151",
            branch="refactor/invoice-meta",
            files_changed=2,
            summary=(
                "[Sample UI Preview] Pull request queued for automated GenAI review."
            ),
            issues=[],
        ),
        PullRequestReview(
            id="sample-pr-108",
            repository="acme-org/embedded-can-gateway",
            pr_number=66,
            title="Add CRC-16 checksum verification for diagnostic frames",
            author="neha-cpp",
            language="C++",
            status="Reviewed",
            reviewed_at=datetime(2026, 11, 22, 13, 50, tzinfo=timezone.utc),
            github_url="https://github.com/example-org/embedded-can-gateway/pull/66",
            branch="feat/diag-crc16",
            files_changed=3,
            summary=(
                "[Sample UI Preview] Clean constexpr CRC-16 lookup table implementation. "
                "One medium signed/unsigned comparison warning found."
            ),
            issues=[
                ReviewIssue(
                    id="iss-108-1",
                    file_name="src/diag/crc16.cpp",
                    line_number=29,
                    severity="Medium",
                    category="Type Safety",
                    title="Signed loop counter compared against unsigned payload length",
                    description=(
                        "`for (int i = 0; i < payload.size(); ++i)` triggers `-Wsign-compare` "
                        "and overflows if length exceeds `INT_MAX`."
                    ),
                    recommendation=(
                        "Use `std::size_t` for the loop index or iterate directly with a range-based `for (uint8_t byte : payload)`."
                    ),
                ),
            ],
        ),
    ]
