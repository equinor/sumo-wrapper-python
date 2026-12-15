import os
import subprocess
import sys

import msal_extensions


class GPGPersistence:
    def __init__(self, location):
        self.location = location
        self._file_persistence = msal_extensions.FilePersistence(location)

    is_encrypted = True

    def time_last_modified(self):
        return self._file_persistence.time_last_modified()

    def get_location(self):
        return self._file_persistence.get_location()

    def load(self):
        res = subprocess.run(
            ["gpg", "--decrypt", "--output", "-", self.location],
            capture_output=True,
            text=True,
            check=False,
        )
        return res.stdout

    def save(self, content):
        res = subprocess.run(
            [
                "gpg",
                "--armor",
                "--encrypt",
                "--output",
                "-",
                "--recipient",
                os.getlogin(),
            ],
            input=content,
            capture_output=True,
            text=True,
            check=False,
        )
        with open(self.location, "w") as f:
            f.write(res.stdout)
        return res.stdout


def build_encrypted_persistence(location):
    if sys.platform.startswith("linux"):
        if os.path.exists(os.path.expanduser("~/.gnupg")):
            return GPGPersistence(location)
        else:
            return None
    else:
        return msal_extensions.build_encrypted_persistence(location)


if __name__ == "__main__":
    gpg = GPGPersistence("test.gpg")
    content = gpg.load()
    print(type(content))
    print(content)
    if content is None:
        content = "Hello2, World!"
    print(content)
    gpg.save(content)
    print(gpg.load())
