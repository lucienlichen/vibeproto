"""Validate the server's Compose project. Only --apply builds and starts it."""

import argparse
import ipaddress
import json
import os
from pathlib import Path
import subprocess


BASE = "docker-compose.yml"
OVERRIDE = "docker-compose.override.yml"
COMPOSE = ["docker", "compose", "--env-file", ".env", "-f", BASE, "-f", OVERRIDE]
REQUIRED = {
    "mysql": ("MYSQL_ROOT_PASSWORD",),
    "minio": ("MINIO_ROOT_USER", "MINIO_ROOT_PASSWORD"),
    "backend": ("DB_USER", "DB_PASS", "MINIO_ACCESS_KEY", "MINIO_SECRET_KEY"),
}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def config(*options):
    # Both output streams can contain secrets, including on a parse error.
    return subprocess.run(COMPOSE + ["config", *options], check=True,
                          capture_output=True, text=True).stdout


def validate():
    for name in (".env", OVERRIDE):
        require(Path(name).is_file() and Path(name).stat().st_size,
                f"Missing or empty server file: {name}")

    # Let Compose interpret quoting and interpolation. Never source the dotenv file.
    env = dict(line.split("=", 1) for line in config("--environment").splitlines()
               if "=" in line)
    require(env.get("COMPOSE_FILE") == f"{BASE}:{OVERRIDE}", "Invalid COMPOSE_FILE")
    services = json.loads(config("--format", "json"))["services"]
    for service, keys in REQUIRED.items():
        actual = services[service]["environment"]
        for key in keys:
            value = env.get(key, "")
            require(value.strip() and not value.startswith("change_me") and actual.get(key) == value,
                    f"Missing, placeholder or mismatched variable: {key}")

    require(env["DB_USER"].strip().lower() != "root" and
            env["MINIO_ACCESS_KEY"] != env["MINIO_ROOT_USER"] and
            {env["DB_PASS"], env["MINIO_SECRET_KEY"]}.isdisjoint(
                {env["MYSQL_ROOT_PASSWORD"], env["MINIO_ROOT_PASSWORD"]}),
            "Separate application and administrator credentials")
    mysql = services["mysql"]["environment"]
    for key, app_key in (("MYSQL_USER", "DB_USER"), ("MYSQL_PASSWORD", "DB_PASS")):
        require(key not in mysql or mysql[key] == env[app_key],
                f"Mismatched database initialization variable: {key}")
    backend = services["backend"]["environment"]
    for service in ("mysql", "minio"):
        require(not set(REQUIRED[service]).intersection(backend),
                "Remove administrator variables from backend")
        item = services[service]
        require(item.get("network_mode") != "host" and
                all(port.get("host_ip") and ipaddress.ip_address(port["host_ip"]).is_loopback
                    for port in item.get("ports", [])),
                f"Public or host networking prohibited for {service}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    # Login-shell values must not replace server settings.
    for key in list(os.environ):
        if key.startswith(("COMPOSE_", "MYSQL_", "MINIO_", "DB_")):
            del os.environ[key]
    validate()
    if args.apply:
        subprocess.run(COMPOSE + ["build", "--no-cache", "backend", "frontend"], check=True)
        validate()
        subprocess.run(COMPOSE + ["up", "-d", "--remove-orphans"], check=True)
        subprocess.run(COMPOSE + ["ps"], check=True)
    else:
        print("Production Compose checks passed")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError):
        raise SystemExit("Release stopped. Check local files and Compose support.") from None
