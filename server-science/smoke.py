import importlib

from server_science_api import SCIENCE_IMPORTS


PACKAGES = [module_name for _, module_name in SCIENCE_IMPORTS] + ["fastapi", "uvicorn"]


def main() -> None:
    missing = []
    for package in PACKAGES:
        try:
            importlib.import_module(package)
        except Exception as exc:
            missing.append(f"{package}: {exc}")
    if missing:
        raise SystemExit("\n".join(missing))
    print(f"server-science smoke ok: {len(PACKAGES)} packages imported")


if __name__ == "__main__":
    main()
