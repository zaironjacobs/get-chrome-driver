import os
import subprocess

from get_chrome_driver import GetChromeDriver
from get_chrome_driver import __version__

NAME = "get-chrome-driver"

# Change to the current test directory
os.chdir(os.path.dirname(__file__))


class TestApp:
    def test_stable_version(self, resources):
        stable_version = str(resources["stable_version"])

        completed_process = subprocess.run(
            args=[NAME, "--stable-version"],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = completed_process.stdout.split()[0]
        expected = stable_version

        assert actual == expected

    def test_random_version_url(self, resources):
        arch = int(resources["arch"])
        random_version = str(resources["random_version"])
        random_version_url_32 = str(resources["random_version_url_32"])
        random_version_url_64 = str(resources["random_version_url_64"])

        completed_process = subprocess.run(
            args=[NAME, "--version-url", random_version],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = completed_process.stdout.split()[0]
        expected = random_version_url_64 if arch == 64 else random_version_url_32

        assert actual == expected

    def test_stable_version_url(self, resources):
        arch = int(resources["arch"])
        stable_version_url_32 = str(resources["stable_version_url_32"])
        stable_version_url_64 = str(resources["stable_version_url_64"])

        completed_process = subprocess.run(
            args=[NAME, "--stable-url"],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = completed_process.stdout.split()[0]
        expected = stable_version_url_64 if arch == 64 else stable_version_url_32

        assert actual == expected

    def test_auto_download_no_extract(self, resources, get_filenames_zip):
        arch = int(resources["arch"])

        get_driver = GetChromeDriver()
        version = get_driver.matching_version()

        subprocess.run(args=[NAME, "--auto-download"], stdout=subprocess.PIPE)

        filename_zipped_32, filename_zipped_64 = get_filenames_zip(version)
        filepath_32 = f"{get_driver._output_path(version)}/{filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{filename_zipped_64}"

        actual = (
            os.path.exists(filepath_64)
            if arch == 64
            else os.path.exists(
                filepath_32,
            )
        )
        expected = True

        assert actual == expected

    def test_auto_download_extract(self, resources):
        filename = str(resources["filename"])

        get_driver = GetChromeDriver()
        version = get_driver.matching_version()

        subprocess.run(
            args=[NAME, "--auto-download", "--extract"],
            stdout=subprocess.PIPE,
        )

        filepath_extracted = f"{get_driver._output_path(version)}/{filename}"

        actual = os.path.exists(filepath_extracted)
        expected = True

        assert actual == expected

    def test_auto_download_extract_custom_path(self, resources):
        filename = str(resources["filename"])

        get_driver = GetChromeDriver()
        get_driver.auto_download(output_path="webdriver/bin/chromedriver", extract=True)

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_download_stable_version_no_extract(self, resources):
        arch = int(resources["arch"])
        stable_version = str(resources["stable_version"])
        stable_filename_zipped_32 = str(resources["stable_filename_zipped_32"])
        stable_filename_zipped_64 = str(resources["stable_filename_zipped_64"])

        get_driver = GetChromeDriver()
        version = stable_version

        subprocess.run(args=[NAME, "--download-stable"], stdout=subprocess.PIPE)

        filepath_32 = f"{get_driver._output_path(version)}/{stable_filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{stable_filename_zipped_64}"

        actual = (
            os.path.exists(filepath_64)
            if arch == 64
            else os.path.exists(
                filepath_32,
            )
        )
        expected = True

        assert actual == expected

    def test_download_stable_version_extract(self, resources):
        filename = str(resources["filename"])
        stable_version = str(resources["stable_version"])

        get_driver = GetChromeDriver()
        version = stable_version

        subprocess.run(
            args=[NAME, "--download-stable", "--extract"],
            stdout=subprocess.PIPE,
        )

        filepath_extracted = f"{get_driver._output_path(version)}/{filename}"

        actual = os.path.exists(filepath_extracted)
        expected = True

        assert actual == expected

    def test_download_stable_version_extract_custom_path(self, resources):
        filename = str(resources["filename"])

        get_driver = GetChromeDriver()
        get_driver.download_stable_version(
            output_path="webdriver/bin/chromedriver",
            extract=True,
        )

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_download_random_version_no_extract(self, resources):
        arch = int(resources["arch"])
        random_version = str(resources["random_version"])
        random_filename_zipped_32 = str(resources["random_filename_zipped_32"])
        random_filename_zipped_64 = str(resources["random_filename_zipped_64"])

        get_driver = GetChromeDriver()
        version = random_version

        subprocess.run(
            args=[NAME, "--download-version", version],
            stdout=subprocess.PIPE,
        )

        filepath_32 = f"{get_driver._output_path(version)}/{random_filename_zipped_32}"
        filepath_64 = f"{get_driver._output_path(version)}/{random_filename_zipped_64}"

        actual = (
            os.path.exists(filepath_64)
            if arch == 64
            else os.path.exists(
                filepath_32,
            )
        )
        expected = True

        assert actual == expected

    def test_download_random_version_extract(self, resources):
        filename = str(resources["filename"])
        random_version = str(resources["random_version"])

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

    def test_download_random_version_extract_custom_path(self, resources):
        filename = str(resources["filename"])
        random_version = str(resources["random_version"])

        get_driver = GetChromeDriver()
        version = random_version
        get_driver.download_version(
            version,
            output_path="webdriver/bin/chromedriver",
            extract=True,
        )

        actual = os.path.exists(f"webdriver/bin/chromedriver/{filename}")
        expected = True

        assert actual == expected

    def test_install(self, resources):
        filename = str(resources["filename"])

        get_driver = GetChromeDriver()
        output_path = get_driver.install()

        actual = os.path.isfile(f"{output_path}/{filename}")
        expected = True

        assert actual == expected

    def test_install_custom_path(self, resources):
        filename = str(resources["filename"])

        get_driver = GetChromeDriver()
        output_path = get_driver.install("mydir1/mydir2")

        actual = os.path.isfile(f"{output_path}/{filename}")
        expected = True

        assert actual == expected

    def test_version(self):
        completed_process = subprocess.run(
            args=[NAME, "--version"],
            universal_newlines=True,
            stdout=subprocess.PIPE,
        )

        actual = str(completed_process.stdout.split()[0])
        expected = f"v{__version__}"

        assert actual == expected
