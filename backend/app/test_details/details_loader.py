import asyncio
import itertools
import json
import logging
import os
from collections.abc import AsyncGenerator, Generator, Iterable, Sequence
from pathlib import Path
from typing import Any

import aiofiles

from app.settings import code_index_map, settings

from .models import TestDetail, TestProfileAvailableVersions
from .test_groups import AnyTestGroup
from .types import TestCode, TestProfile, TestProfileVersion

logger = logging.getLogger(__name__)


_IgnoredFilename = str
"""Ignored test detail file, full filename relative to the root.
This is case insensitive.
e.g.: `EUDR/1.04/DEF05.json`."""
ACCEPTED_FILE_FORMAT = ".json"


def _walk_details_fs(
    root: Path, ignored_files: set[_IgnoredFilename]
) -> Generator[tuple[tuple[TestProfile, TestProfileVersion], Sequence[Path]]]:
    for dirpath, _, filenames in os.walk(root):
        dirpath = Path(dirpath)
        rel = dirpath.relative_to(root)
        if len(rel.parts) == 2:
            yield (
                (rel.parts[0].upper(), rel.parts[1]),
                list(
                    dirpath / filename
                    for filename in filenames
                    if str(rel / filename).lower() not in ignored_files
                    and filename.endswith(ACCEPTED_FILE_FORMAT)
                ),
            )


async def _load_test_detail_json_file(filename: Path) -> TestDetail:
    async with aiofiles.open(filename, "r") as f:
        return TestDetail.model_validate_json(await f.read())


_ENABLED_TESTS = set(settings.tests_enabled)


def _filter_enabled_tests(
    test_details: Sequence[TestDetail],
) -> Iterable[TestDetail]:
    return (
        test_detail
        for test_detail in test_details
        if test_detail.test_code.lower() in _ENABLED_TESTS
    )


_MAX_ORDERING_VALUE = float("inf")


def _order_test_details(
    test_details: Sequence[TestDetail],
) -> Sequence[TestDetail]:
    return sorted(
        test_details,
        key=lambda x: code_index_map.get(
            x.test_code.lower(), _MAX_ORDERING_VALUE
        ),
    )


async def _load_all_test_details(
    root: Path, ignored_files: set[_IgnoredFilename]
) -> AsyncGenerator[
    tuple[tuple[TestProfile, TestProfileVersion], Sequence[TestDetail]], None
]:
    test_profile_and_filenames = tuple(
        await asyncio.to_thread(_walk_details_fs, root, ignored_files)
    )
    test_details_groups = await asyncio.gather(
        *(
            asyncio.gather(
                *(
                    _load_test_detail_json_file(filename)
                    for filename in test_code_json_filenames
                )
            )
            for _, test_code_json_filenames in test_profile_and_filenames
        )
    )

    for ((test_profile, test_profile_version), _), test_details in zip(
        test_profile_and_filenames, test_details_groups
    ):
        if test_details:
            yield (
                (test_profile, test_profile_version),
                _order_test_details(_filter_enabled_tests(test_details)),
            )


def _collect_available_test_profile_and_versions(
    test_profile_detail_groups: Sequence[
        tuple[TestProfile, TestProfileVersion]
    ],
) -> Sequence[TestProfileAvailableVersions]:
    return sorted(
        TestProfileAvailableVersions(
            test_profile=key,
            versions=sorted((e[1] for e in elements), reverse=True),
        )
        for key, elements in itertools.groupby(
            test_profile_detail_groups, key=lambda x: x[0]
        )
    )


def _collect_unique_available_test_groups(
    details: Sequence[TestDetail],
) -> Sequence[AnyTestGroup]:
    return sorted(set(detail.test_group for detail in details))


class DetailsLoader:
    def __init__(
        self, roots: list[Path], ignored_files: Sequence[_IgnoredFilename]
    ):
        self._roots = roots
        self._ignored_files = set(
            ignored_file.lower() for ignored_file in ignored_files
        )
        self._details: dict[
            tuple[TestProfile, TestProfileVersion, TestCode], TestDetail
        ] = {}
        self._test_profile_detail_groups: dict[
            tuple[TestProfile, TestProfileVersion], Sequence[TestDetail]
        ] = {}
        self._available_test_profiles = []
        self._available_test_groups = []

    def ignore_files(self, ignored_files: Sequence[_IgnoredFilename]) -> None:
        self._ignored_files.update(
            ignored_file.lower() for ignored_file in ignored_files
        )

    def _collect_available_options(self) -> None:
        self._available_test_profiles = (
            _collect_available_test_profile_and_versions(
                self._test_profile_detail_groups.keys()
            )
        )
        self._available_test_groups = _collect_unique_available_test_groups(
            self._details.values()
        )

    async def _load_details_from_folder(self, root: Path) -> None:
        """This appends to our existing dictionary. We can call this
        method multiple times to load from different sources."""
        async for (
            test_profile,
            test_profile_version,
        ), test_code_details in _load_all_test_details(
            root, self._ignored_files
        ):
            for test_detail in test_code_details:
                self._details[
                    (
                        test_profile,
                        test_profile_version,
                        test_detail.test_code,
                    )
                ] = test_detail
            self._test_profile_detail_groups[
                (test_profile, test_profile_version)
            ] = test_code_details

    async def load_details(self) -> None:
        logger.info(
            "Loading test details from files at %s",
            ", ".join(str(root) for root in self._roots),
        )

        self._details.clear()
        self._test_profile_detail_groups.clear()

        for root in self._roots:
            await self._load_details_from_folder(root)

        self._collect_available_options()

    def list_details(
        self,
        test_profile: TestProfile,
        test_profile_version: TestProfileVersion,
    ) -> Sequence[TestDetail]:
        return self._test_profile_detail_groups.get(
            (test_profile.upper(), test_profile_version), ()
        )

    def get_detail(
        self,
        test_profile: TestProfile,
        test_profile_version: TestProfileVersion,
        test_code: TestCode,
    ) -> TestDetail | None:
        return self._details.get(
            (test_profile.upper(), test_profile_version, test_code.upper()),
            None,
        )

    @property
    def available_test_profiles(self) -> Sequence[TestProfileAvailableVersions]:
        return self._available_test_profiles

    @property
    def available_test_groups(self) -> Sequence[AnyTestGroup]:
        return self._available_test_groups


_default_root = Path(__file__).parent / "details"
default_loader = DetailsLoader(
    [_default_root, *settings.test_details.extra_paths],
    ignored_files=settings.test_details.ignored_files,
)


_DEFAULT_INDENTATION = 2


def _write_json_file(data: Any, filename: Path) -> None:
    with open(filename, "w") as f:
        json.dump(data, f, indent=_DEFAULT_INDENTATION, ensure_ascii=False)


def _format_json_file(filename: Path) -> None:
    with open(filename, "r") as f:
        data = json.load(f)

    _write_json_file(data, filename)


def format_test_details_json(root: Path = _default_root):
    """Use this to re-format the test file jsons."""
    logger.info("Ensuring test detail formats at %s", str(root))

    test_profile_and_filenames = tuple(_walk_details_fs(root, set()))
    for _, test_code_json_filenames in test_profile_and_filenames:
        for filename in test_code_json_filenames:
            _format_json_file(filename)


def _write_test_detail(final_dir: Path, test_detail: TestDetail):
    _write_json_file(
        test_detail.model_dump(mode="json", exclude_unset=True),
        final_dir / f"{test_detail.test_code.upper()}{ACCEPTED_FILE_FORMAT}",
    )


def _write_test_details(
    root: Path,
    test_profile: TestProfile,
    version: TestProfileVersion,
    test_details: Iterable[TestDetail],
):
    final_dir = root / test_profile.upper() / version
    final_dir.mkdir(exist_ok=True)

    for test_detail in test_details:
        _write_test_detail(final_dir, test_detail)


async def populate_resolution_reuse(
    test_profile: TestProfile,
    version: TestProfileVersion,
    source_version: TestProfileVersion,
    root: Path = _default_root,
):
    loader = DetailsLoader([root], ())
    await loader.load_details()
    source_test_details = {
        test_detail.test_code: test_detail
        for test_detail in loader.list_details(test_profile, source_version)
    }
    test_details = loader.list_details(test_profile, version)
    updated: list[TestDetail] = []
    for test_detail in test_details:
        if test_detail.resolution is None and (
            (
                source_test_detail := source_test_details.get(
                    test_detail.test_code, None
                )
            )
            is not None
            and source_test_detail.resolution is not None
        ):
            test_detail.resolution = source_test_detail.resolution
            updated.append(test_detail)

    await asyncio.to_thread(
        _write_test_details, root, test_profile, version, updated
    )
