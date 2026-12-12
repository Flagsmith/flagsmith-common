from functools import _lru_cache_wrapper, partial
from pathlib import Path
from typing import TYPE_CHECKING, Generator

import pytest

from common.test_tools.types import (
    AssertMetricFixture,
    RunTasksFixture,
    Snapshot,
    SnapshotFixture,
)
from task_processor.task_run_method import TaskRunMethod

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("snapshot")
    group.addoption(
        "--snapshot-update",
        action="store_true",
        help="Update snapshot files instead of testing against them.",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "saas_mode: run the test in SaaS mode (auto-uses the `saas_mode` fixture)",
    )
    config.addinivalue_line(
        "markers",
        "enterprise_mode: run the test in Enterprise mode"
        " (auto-uses the `enterprise_mode` fixture)",
    )
    config.addinivalue_line(
        "markers",
        "task_processor_mode: run the test with TASK_PROCESSOR_MODE enabled"
        " (auto-uses the `task_processor_mode` fixture)",
    )


def assert_metric_impl() -> Generator[AssertMetricFixture, None, None]:
    import prometheus_client

    registry = prometheus_client.REGISTRY
    collectors = [*registry._collector_to_names]

    # Reset registry state. `MetricWrapperBase.clear()` is implemented for
    # parent metrics (those declared with labels) — calling it on an
    # unlabeled metric raises AttributeError because `_lock` is only set on
    # parents. Reset unlabeled metrics' observable state via `_metric_init`.
    for collector in collectors:
        if not isinstance(collector, prometheus_client.metrics.MetricWrapperBase):
            continue
        if collector._is_parent():  # type: ignore[no-untyped-call]
            collector.clear()
        else:
            collector._metric_init()  # type: ignore[no-untyped-call]

    def _assert_metric(
        *,
        name: str,
        labels: dict[str, str],
        value: float | int,
    ) -> None:
        metric_value = registry.get_sample_value(name, labels)
        assert metric_value == value, (
            f"Metric {name} not found in registry:\n"
            f"{prometheus_client.generate_latest(registry).decode()}"
        )

    yield _assert_metric


assert_metric = pytest.fixture(assert_metric_impl)


def _edition_mode_impl(
    edition_check: "_lru_cache_wrapper[bool]",
    marker_file_name: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[None, None, None]:
    # Prime the edition check's cache against a real marker file instead of
    # using pyfakefs: pyfakefs evicts modules (re)loaded under the fake
    # filesystem from `sys.modules` on teardown, which breaks fixtures that
    # reload metrics modules, such as `task_processor_mode`.
    edition_check.cache_clear()
    (tmp_path / marker_file_name).touch()
    with monkeypatch.context() as patch:
        patch.chdir(tmp_path)
        assert edition_check()

    yield

    edition_check.cache_clear()


@pytest.fixture()
def saas_mode(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[None, None, None]:
    from common.core.utils import is_saas

    yield from _edition_mode_impl(is_saas, "SAAS_DEPLOYMENT", tmp_path, monkeypatch)


@pytest.fixture()
def enterprise_mode(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[None, None, None]:
    from common.core.utils import is_enterprise

    yield from _edition_mode_impl(
        is_enterprise, "ENTERPRISE_VERSION", tmp_path, monkeypatch
    )


@pytest.fixture()
def task_processor_mode(settings: "SettingsWrapper") -> None:
    settings.TASK_PROCESSOR_MODE = True
    # The setting is supposed to be set before the metrics module is imported,
    # so reload it
    from common.prometheus.utils import reload_metrics

    reload_metrics("task_processor.metrics")


@pytest.fixture(autouse=True)
def flagsmith_markers_marked(
    request: pytest.FixtureRequest,
) -> None:
    for marker in request.node.iter_markers():
        if marker.name == "saas_mode":
            request.getfixturevalue("saas_mode")
        if marker.name == "enterprise_mode":
            request.getfixturevalue("enterprise_mode")
        if marker.name == "task_processor_mode":
            request.getfixturevalue("task_processor_mode")


@pytest.fixture(name="run_tasks")
def run_tasks_impl(
    settings: "SettingsWrapper",
    transactional_db: None,
    task_processor_mode: None,
) -> RunTasksFixture:
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR

    from task_processor.processor import run_tasks

    return partial(run_tasks, database="default")


@pytest.fixture
def snapshot(request: pytest.FixtureRequest) -> SnapshotFixture:
    """
    Retrieve a `Snapshot` object getter for the current test.
    The snapshot is stored in the `snapshots` directory next to the test file.

    Snapshot files are named after the test function name (+ ".txt") by default.
    If a name is provided to the getter, the snapshot will be stored in a file with that name.
    The name is relative to the `snapshots` directory.

    When `--snapshot-update` is provided to `pytest`:
    - The snapshot will be created if it does not exist.
    - If the comparison is false, the snapshot will be updated with the string it's being compared to in the test,
    and the test will be marked as expected to fail.
    """
    for_update = request.config.getoption("--snapshot-update")
    snapshot_dir = request.path.parent / "snapshots"
    snapshot_dir.mkdir(exist_ok=True)

    def _get_snapshot(name: str = "") -> Snapshot:
        snapshot_name = name or f"{request.node.name}.txt"
        snapshot_path = snapshot_dir / snapshot_name
        return Snapshot(snapshot_path, for_update=for_update)

    return _get_snapshot
