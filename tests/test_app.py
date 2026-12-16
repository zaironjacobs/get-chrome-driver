import os
import platform as pl
import shutil
import struct
import subprocess

import pytest
import requests
from dotenv import load_dotenv

from get_chrome_driver import GetChromeDriver
from get_chrome_driver import __version__
from get_chrome_driver.enums import Platform

load_dotenv()

NAME = "get-chrome-driver"

if env_stable_version := os.getenv("STABLE_VERSION"):
    stable_version = env_stable_version
else:
    res_last_known_good_versions = requests.get(
        "https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions.json"
    )
    stable_version: str = res_last_known_good_versions.json()["channels"]["Stable"]["version"]

if env_random_version := os.getenv("RANDOM_VERSION"):
    random_version = env_random_version
else:
    random_version = "116.0.5797.0"

arch = struct.calcsize("P") * 8


def is_version_in_new_api(version: str) -> bool:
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


def get_filenames_zip(version: str) -> tuple:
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
stable_filename_zipped_32, stable_filename_zipped_64 = get_filenames_zip(stable_version)
random_filename_zipped_32, random_filename_zipped_64 = get_filenames_zip(random_version)

# Generate stable version url
if is_version_in_new_api(stable_version):
    # New storage
    stable_version_url_32 = f"https://storage.googleapis.com/chrome-for-testing-public/{stable_version}/{platform_name_32}/{stable_filename_zipped_32}"
    stable_version_url_64 = f"https://storage.googleapis.com/chrome-for-testing-public/{stable_version}/{platform_name_64}/{stable_filename_zipped_64}"
else:
    # Old storage
    stable_version_url_32 = f"https://chromedriver.storage.googleapis.com/{stable_version}/{stable_filename_zipped_32}"
    stable_version_url_64 = f"https://chromedriver.storage.googleapis.com/{stable_version}/{stable_filename_zipped_64}"

# Generate random version url
if is_version_in_new_api(random_version):
    # New storage
    random_version_url_32 = f"https://storage.googleapis.com/chrome-for-testing-public/{random_version}/{platform_name_32}/{random_filename_zipped_32}"
    random_version_url_64 = f"https://storage.googleapis.com/chrome-for-testing-public/{random_version}/{platform_name_64}/{random_filename_zipped_64}"
else:
    # Old storage
    random_version_url_32 = f"https://chromedriver.storage.googleapis.com/{random_version}/{random_filename_zipped_32}"
    random_version_url_64 = f"https://chromedriver.storage.googleapis.com/{random_version}/{random_filename_zipped_64}"

# Change to the current test directory
os.chdir(os.path.dirname(__file__))


class TestApp:
    def test_stable_version(self):
        completed_process = subprocess.run(
            args=[NAME, "--stable-version"],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = completed_process.stdout.split()[0]
        expected = stable_version

        assert actual == expected

    def test_random_version_url(self):
        completed_process = subprocess.run(
            args=[NAME, "--version-url", random_version],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = completed_process.stdout.split()[0]
        expected = random_version_url_64 if arch == 64 else random_version_url_32

        assert actual == expected

    def test_stable_version_url(self):
        completed_process = subprocess.run(args=[NAME, "--stable-url"], universal_newlines=True, stdout=subprocess.PIPE)

        actual = completed_process.stdout.split()[0]
        expected = stable_version_url_64 if arch == 64 else stable_version_url_32

        assert actual == expected

    def test_auto_download_no_extract(self):
        get_driver = GetChromeDriver()
        version = get_driver.matching_version()

        subprocess.run(args=[NAME, "--auto-download"], stdout=subprocess.PIPE)

        filename_zipped_32, filename_zipped_64 = get_filenames_zip(version)
        filepath_32 = f"{get_driver._output_path(version)}/{filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{filename_zipped_64}"

        actual = os.path.exists(filepath_64) if arch == 64 else os.path.exists(filepath_32)
        expected = True

        assert actual == expected

    def test_auto_download_extract(self):
        get_driver = GetChromeDriver()
        version = get_driver.matching_version()

        subprocess.run(args=[NAME, "--auto-download", "--extract"], stdout=subprocess.PIPE)

        filepath_extracted = f"{get_driver._output_path(version)}/{filename}"

        actual = os.path.exists(filepath_extracted)
        expected = True

        assert actual == expected

    def test_auto_download_extract_custom_path(self):
        get_driver = GetChromeDriver()
        get_driver.auto_download(output_path="webdriver/bin/chromedriver", extract=True)

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_download_stable_version_no_extract(self):
        get_driver = GetChromeDriver()
        version = stable_version

        subprocess.run(args=[NAME, "--download-stable"], stdout=subprocess.PIPE)

        filepath_32 = f"{get_driver._output_path(version)}/{stable_filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{stable_filename_zipped_64}"

        actual = os.path.exists(filepath_64) if arch == 64 else os.path.exists(filepath_32)
        expected = True

        assert actual == expected

    def test_download_stable_version_extract(self):
        get_driver = GetChromeDriver()
        version = stable_version

        subprocess.run(args=[NAME, "--download-stable", "--extract"], stdout=subprocess.PIPE)

        filepath_extracted = f"{get_driver._output_path(version)}/{filename}"

        actual = os.path.exists(filepath_extracted)
        expected = True

        assert actual == expected

    def test_download_stable_version_extract_custom_path(self):
        get_driver = GetChromeDriver()
        get_driver.download_stable_version(output_path="webdriver/bin/chromedriver", extract=True)

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_download_random_version_no_extract(self):
        get_driver = GetChromeDriver()
        version = random_version

        subprocess.run(args=[NAME, "--download-version", version], stdout=subprocess.PIPE)

        filepath_32 = f"{get_driver._output_path(version)}/{random_filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{random_filename_zipped_64}"

        actual = os.path.exists(filepath_64) if arch == 64 else os.path.exists(filepath_32)
        expected = True

        assert actual == expected

    def test_download_random_version_extract(self):
        get_driver = GetChromeDriver()
        version = random_version

        subprocess.run(
            args=[NAME, "--download-version", version, "--extract"],
            stdout=subprocess.PIPE,
        )

        filepath_extracted = f"{get_driver._output_path(version)}/{filename}"

        actual = os.path.exists(filepath_extracted)
        expected = True

        assert actual == expected

    def test_download_random_version_extract_custom_path(self):
        get_driver = GetChromeDriver()
        version = random_version
        get_driver.download_version(version, output_path="webdriver/bin/chromedriver", extract=True)

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_install(self):
        get_driver = GetChromeDriver()
        output_path = get_driver.install()

        actual = os.path.isfile(f"{output_path}/{filename}")
        expected = True

        assert actual == expected

    def test_install_custom_path(self):
        get_driver = GetChromeDriver()
        output_path = get_driver.install("mydir1/mydir2")

        actual = os.path.isfile(f"{output_path}/{filename}")
        expected = True

        assert actual == expected

    def test_version(self):
        completed_process = subprocess.run(args=[NAME, "--version"], universal_newlines=True, stdout=subprocess.PIPE)

        actual = str(completed_process.stdout.split()[0])
        expected = f"v{__version__}"

        assert actual == expected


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
