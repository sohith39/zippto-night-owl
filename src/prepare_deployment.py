"""Prepare encrypted reporting datasets for Streamlit deployment."""

from pathlib import Path
import tomllib

from cryptography.fernet import Fernet


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = PROJECT_ROOT / "data" / "processed"

DESTINATION_DIR = PROJECT_ROOT / "dashboard" / "data"

SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"


DATASETS = [
    "dashboard_orders.parquet",
    "store_night_economics.parquet"
]


def load_or_create_key() -> bytes:
    """Reuse the deployment key or generate it on the first run."""

    SECRETS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if SECRETS_PATH.exists():

        with SECRETS_PATH.open("rb") as file:

            secrets = tomllib.load(file)

        if "dashboard_data_key" in secrets:

            return secrets["dashboard_data_key"].encode()

        raise ValueError(
            "An existing secrets.toml was found without "
            "dashboard_data_key. Preserve its contents and "
            "add a deployment key before continuing."
        )

    key = Fernet.generate_key()

    # Store credentials outside the tracked repository contents.
    SECRETS_PATH.write_text(
        f'dashboard_data_key = "{key.decode()}"\n',
        encoding="utf-8"
    )

    print("Local deployment key created.")

    return key


def prepare_datasets():
    """Encrypt reporting datasets and verify round-trip accuracy."""

    DESTINATION_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    for filename in DATASETS:

        source = SOURCE_DIR / filename

        if not source.exists():

            raise FileNotFoundError(
                f"Missing reporting dataset: {filename}"
            )

    cipher = Fernet(load_or_create_key())

    for filename in DATASETS:

        source = SOURCE_DIR / filename

        destination = DESTINATION_DIR / f"{filename}.enc"

        original_data = source.read_bytes()

        encrypted_data = cipher.encrypt(original_data)

        # Verify that encryption preserves the source contents.
        if cipher.decrypt(encrypted_data) != original_data:

            raise ValueError(
                f"Encryption validation failed for {filename}"
            )

        destination.write_bytes(encrypted_data)

        # Confirm the file persisted correctly.
        if cipher.decrypt(
            destination.read_bytes()
        ) != original_data:

            raise ValueError(
                f"Export validation failed for {filename}"
            )

        size_mb = destination.stat().st_size / 1024**2

        print(
            f"Prepared: {destination.name} "
            f"({size_mb:.2f} MB)"
        )

    print("Deployment datasets validated successfully.")


if __name__ == "__main__":

    prepare_datasets()