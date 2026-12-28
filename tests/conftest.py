import os
import platform as pl
import shutil
import struct
from typing import Generator, Any, Callable

import pytest
import requests
from dotenv import load_dotenv

from get_chrome_driver.enums import Platform

load_dotenv()


@pytest.fixture(scope="session")
def is_version_in_new_api() -> Generator[Callable[[str], bool], Any, None]:
    def _is_version_in_new_api(version: str) -> bool:
        if (
            int(version.split(".")[0]) < 113
            or version == "113.0.5672.24"
            or version == "113.0.5672.63"
            or version == "114.0.5735.16"
            or version == "114.0.5735.90"
        ):
            return False
        else:
            return True

    yield _is_version_in_new_api


@pytest.fixture(scope="session")
def get_filenames_zip(is_version_in_new_api) -> Generator[
    Callable[[str], tuple[str, str]],
    Any,
    None,
]:
    def _get_filenames_zip(version: str) -> tuple:
        if is_version_in_new_api(version):
            if pl.system() == "Windows":
                filename_zipped_32 = "chromedriver-win32.zip"
                filename_zipped_64 = "chromedriver-win64.zip"
            elif pl.system() == "Linux":
                filename_zipped_32 = "chromedriver-linux32.zip"
                filename_zipped_64 = "chromedriver-linux64.zip"
            elif pl.system() == "Darwin":
                filename_zipped_32 = "chromedriver-mac32.zip"
                filename_zipped_64 = "chromedriver-mac64.zip"
            else:
                raise Exception("Could not identify platform.")
        else:
            if pl.system() == "Windows":
                filename_zipped_32 = "chromedriver_win32.zip"
                filename_zipped_64 = "chromedriver_win64.zip"
            elif pl.system() == "Linux":
                filename_zipped_32 = "chromedriver_linux32.zip"
                filename_zipped_64 = "chromedriver_linux64.zip"
            elif pl.system() == "Darwin":
                filename_zipped_32 = "chromedriver_mac32.zip"
                filename_zipped_64 = "chromedriver_mac64.zip"
            else:
                raise Exception("Could not identify platform.")

        return filename_zipped_32, filename_zipped_64

    yield _get_filenames_zip


@pytest.fixture(scope="session")
def resources(
    get_filenames_zip,
    is_version_in_new_api,
) -> Generator[dict[str, Any], Any, None]:
    if env_stable_version := os.getenv("STABLE_VERSION"):
        stable_version = env_stable_version
    else:
        res_last_known_good_versions = requests.get(
            "https://googlechromelabs.github.io/chrome-for-testing/last-known-good"
            "-versions.json",
        )
        stable_version: str = res_last_known_good_versions.json()["channels"]["Stable"][
            "version"
        ]

    if env_random_version := os.getenv("RANDOM_VERSION"):
        random_version = env_random_version
    else:
        random_version = "116.0.5797.0"

    platform_system = pl.system()

    # Filename
    if platform_system == "Windows":
        filename = "chromedriver.exe"
    else:
        filename = "chromedriver"

    # Platform name
    if platform_system == "Windows":
        platform_name_32 = Platform.win32.value
        platform_name_64 = Platform.win64.value
    elif platform_system == "Linux":
        platform_name_32 = Platform.linux32.value
        platform_name_64 = Platform.linux64.value
    elif platform_system == "Darwin":
        platform_name_32 = Platform.mac32.value
        platform_name_64 = Platform.mac_x64.value
    else:
        raise Exception("Could not identify platform.")

    # Filenames zipped
    stable_filename_zipped_32, stable_filename_zipped_64 = get_filenames_zip(
        stable_version
    )
    random_filename_zipped_32, random_filename_zipped_64 = get_filenames_zip(
        random_version
    )

    # Generate stable version url
    if is_version_in_new_api(stable_version):
        # New storage
        stable_version_url_32 = (
            f"https://storage.googleapis.com/chrome-for-testing"
            f"-public/{stable_version}/{platform_name_32}/{stable_filename_zipped_32}"
        )
        stable_version_url_64 = (
            f"https://storage.googleapis.com/chrome-for-testing"
            f"-public/{stable_version}/{platform_name_64}/{stable_filename_zipped_64}"
        )
    else:
        # Old storage
        stable_version_url_32 = (
            f"https://chromedriver.storage.googleapis.com/"
            f"{stable_version}/{stable_filename_zipped_32}"
        )
        stable_version_url_64 = (
            f"https://chromedriver.storage.googlea"
            f"pis.com/{stable_version}/{stable_filename_zipped_64}"
        )

    # Generate random version url
    if is_version_in_new_api(random_version):
        # New storage
        random_version_url_32 = (
            f"https://storage.googleapis.com/chrome-for-testing"
            f"-public/{random_version}/{platform_name_32}/{random_filename_zipped_32}"
        )
        random_version_url_64 = (
            f"https://storage.googleapis.com/chrome-for-testing"
            f"-public/{random_version}/{platform_name_64}/{random_filename_zipped_64}"
        )
    else:
        # Old storage
        random_version_url_32 = (
            f"https://chromedriver.storage.googleapis.com/"
            f"{random_version}/{random_filename_zipped_32}"
        )
        random_version_url_64 = (
            f"https://chromedriver.storage.googlea"
            f"pis.com/{random_version}/{random_filename_zipped_64}"
        )

    yield {
        "arch": struct.calcsize("P") * 8,
        "filename": filename,
        "stable_version": stable_version,
        "stable_version_url_32": stable_version_url_32,
        "stable_version_url_64": stable_version_url_64,
        "stable_filename_zipped_32": stable_filename_zipped_32,
        "stable_filename_zipped_64": stable_filename_zipped_64,
        "random_filename_zipped_32": random_filename_zipped_32,
        "random_filename_zipped_64": random_filename_zipped_64,
        "random_version": random_version,
        "random_version_url_32": random_version_url_32,
        "random_version_url_64": random_version_url_64,
    }


@pytest.fixture(scope="function", autouse=True)
def cleanup():

    yield

    try:
        shutil.rmtree("webdriver")
    except (FileNotFoundError, PermissionError):
        pass
    try:
        shutil.rmtree("chromedriver")
    except (FileNotFoundError, PermissionError):
        pass
    try:
        shutil.rmtree("mydir1")
    except (FileNotFoundError, PermissionError):
        pass
