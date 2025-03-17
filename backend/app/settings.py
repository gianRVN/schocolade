from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

project_folder = Path(__file__).parent.parent


class TestDetailsSettings(BaseModel):
    extra_paths: list[Path] = Field(
        [], description="Extra root folders to load test details from."
    )
    ignored_files: list[str] = Field(
        [],
        description="List of test detail files to hide/ignore "
        "relative to the root folders.",
        examples=["eudr/1.04/def05.json"],
    )


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
        env_file_encoding="utf-8",
        env_file=str(project_folder / ".env"),
        extra="ignore",
    )

    logging_level: str = (
        "INFO"  # "NOTSET"  # "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
    )
    logging_root: Path = Path("logs")
    logging_filename: Path = Path(".logs")
    logging_max_filesize: int = 10 * 1024 * 1024  # 10 MB before rollover
    logging_backup_count: int = 1
    logging_engine_level: str = "INFO"

    port: int = 9100
    sentry_dsn: str | None = None
    process_pool_size: int = 20

    tracing_id_header: str = "X-Tracing-Id"
    env: Literal["test", "dev", "stage", "local", "prod"] = "local"
    restart_key: str = "qhdz8v0nzXSt8rVWd4zbVTQdFQvX0FekvCLpar8H7H0"
    project_dir_path: str = str(project_folder)
    uploads_dir_path: str = str(project_folder / "uploads")
    uploads_url: str = "/uploads"
    processing_dir_path: str = str(project_folder / "processing")
    private_dir_path: str = str(project_folder / "private")
    vectorized_dir_path: str = str(project_folder / "vectorized")
    cache_dir_path: str = str(project_folder / "cache")
    mvt_cache_dir_path: str = str(project_folder / "mvt_cache")
    mvt_cache_root_path_extension: str = "1.00"
    mvt_cache_file_ttl: int = 60 * 15  # 15 minutes
    max_limit_total: int = 800_000
    max_limit_per_second: int = 50
    max_per_call: int = 100
    api_worker_count: int = 6
    api_worker_pool: int = 4
    worker_count: int = 6
    min_chunk_size: int = 500
    max_chunk_size: int = 5000
    export_db_chunk_size: int = 5000
    valid_geoms_cpu_count: int = 10

    tests_enabled: list[str] = [
        "atc03",
        "atc04",
        "gec01",
        "gec02",
        "gec03",
        "gec04",
        "gec05",
        "gec06",
        "gec07",
        "gec08",
        "gec09",
        "att01",
        "att02",
        "att03",
        "att04",
        "get01",
        "get02",
        "get03",
        "get04",
        "get05",
        "get06",
        "get07",
        "get09",
        "atp01",
        "gep01",
        "gep02",
        "gep03",
        "ger01",
        "ger03",
        "ger05",
        "ger06",
        "ger10",
        "def01",
        "def02",
        "def04",
        # "def05",
        "lgl01",
        "lgl02",
        "lgl03",
    ]


    frontend_url: str = "http://localhost:9000/"
    test_details: TestDetailsSettings = TestDetailsSettings()


settings = AppSettings()


def create_code_index_map(tests_enabled: list[str]):
    return {code: index for index, code in enumerate(tests_enabled)}


code_index_map = create_code_index_map(settings.tests_enabled)
