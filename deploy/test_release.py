"""Offline checks. Only 'compose config' reaches Docker, with an unusable socket."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
DOTENV = """COMPOSE_FILE=docker-compose.yml:docker-compose.override.yml
MYSQL_ROOT_PASSWORD='fixture-admin#mysql'
MINIO_ROOT_USER=fixture-admin
MINIO_ROOT_PASSWORD=fixture-admin-storage
DB_USER=fixture-app
DB_PASS=fixture-app-mysql
MINIO_ACCESS_KEY=fixture-access
MINIO_SECRET_KEY=fixture-secret
"""
OVERRIDE = """services:
  mysql:
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:?required}
  minio:
    ports: !reset []
    environment:
      MINIO_ROOT_USER: ${MINIO_ROOT_USER:?required}
      MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD:?required}
"""


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.deploy = self.root / "deploy"
        self.deploy.mkdir()
        for name in ("release.py", "docker-compose.yml", ".env.example"):
            shutil.copyfile(HERE / name, self.deploy / name)
        self.dotenv = self.deploy / ".env"
        self.override = self.deploy / "docker-compose.override.yml"
        self.dotenv.write_text(DOTENV)
        self.override.write_text(OVERRIDE)
        self.log = self.root / "actions"
        self.env = dict(HOME=str(self.root), PATH=str(self.root) + os.pathsep + os.environ["PATH"],
                        REAL_DOCKER=shutil.which("docker"), DOCKER_HOST="unix://" + str(self.root / "unused"))
        wrapper = self.root / "docker"
        wrapper.write_text("""#!/bin/sh
case "$*" in
  "compose --env-file .env -f docker-compose.yml -f docker-compose.override.yml "*) ;;
  *) exit 95 ;;
esac
if [ "$8" = config ]; then exec "$REAL_DOCKER" "$@"; fi
echo "$8" >> "$HOME/actions"
if [ "$8" = build ] && [ -f "$HOME/interrupt" ]; then : > .env; fi
""")
        wrapper.chmod(0o700)

    def release(self, success=False, apply=True):
        cmd = [sys.executable, "deploy/release.py"]
        result = subprocess.run(cmd + (["--apply"] if apply else []), cwd=self.root,
                                env=self.env, capture_output=True, text=True)
        self.assertNotIn("fixture-", result.stdout + result.stderr)
        self.assertEqual(result.returncode == 0, success)
        if not success and not (self.root / "interrupt").exists():
            self.assertFalse(self.log.exists())

    def test_check_and_apply_preserve_local_files(self):
        self.env.update(DB_PASS="wrong", COMPOSE_FILE="docker-compose.yml")
        self.release(success=True, apply=False)
        self.assertFalse(self.log.exists())
        self.release(success=True)
        self.assertEqual(self.log.read_text().splitlines(), ["build", "up", "ps"])
        self.assertEqual(self.dotenv.read_text(), DOTENV)
        self.assertEqual(self.override.read_text(), OVERRIDE)

    def test_missing_files(self):
        self.override.unlink()
        self.release()
        self.override.write_text(OVERRIDE)
        self.dotenv.unlink()
        self.release()

    def test_missing_or_reused_credentials(self):
        for line in DOTENV.splitlines():
            with self.subTest(key=line.split("=")[0]):
                self.dotenv.write_text(DOTENV.replace(line, ""))
                self.release()
        for old, new in ((":docker-compose.override.yml", ""), ("fixture-app-mysql", "'fixture-admin#mysql'"),
                         ("DB_USER=fixture-app", "DB_USER=root"), ("fixture-access", "fixture-admin"),
                         ("fixture-secret", "fixture-admin-storage"), ("fixture-secret", "")):
            self.dotenv.write_text(DOTENV.replace(old, new))
            self.release()

    def test_unsafe_merged_configuration(self):
        for override in ("fixture-error: [", OVERRIDE.replace("${MYSQL_ROOT_PASSWORD:?required}", "${DB_PASS}"),
                         OVERRIDE.replace("MYSQL_ROOT_PASSWORD:", "MYSQL_PASSWORD:", 1),
                         OVERRIDE.replace("!reset []", '["9001:9001"]'),
                         OVERRIDE.replace("mysql:", 'mysql:\n    ports: ["3306:3306"]'),
                         OVERRIDE.replace("mysql:", "mysql:\n    network_mode: host"),
                         OVERRIDE + "  backend:\n    environment:\n      DB_USER: root\n",
                         OVERRIDE + "  backend:\n    env_file: .env\n"):
            self.override.write_text(override)
            self.release()

    def test_recheck_before_up(self):
        (self.root / "interrupt").touch()
        self.release()
        self.assertEqual(self.log.read_text().splitlines(), ["build"])

    def test_first_local_setup(self):
        self.override.unlink()
        self.dotenv.unlink()
        for example in (False, True):
            if example:
                shutil.copyfile(self.deploy / ".env.example", self.dotenv)
            raw = subprocess.check_output([self.env["REAL_DOCKER"], "compose", "config", "--format", "json"],
                                          cwd=self.deploy, env=self.env, stderr=subprocess.DEVNULL)
            services = json.loads(raw)["services"]
            db = services["mysql"]["environment"]
            app = services["backend"]["environment"]
            self.assertEqual(db["MYSQL_USER"], app["DB_USER"])
            self.assertNotEqual(db["MYSQL_USER"], "root")
            self.assertEqual(db["MYSQL_PASSWORD"], app["DB_PASS"])
            self.assertNotEqual(db["MYSQL_ROOT_PASSWORD"], app["DB_PASS"])


if __name__ == "__main__":
    unittest.main()
