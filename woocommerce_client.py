import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

STORE_URL = os.getenv("WOOCOMMERCE_STORE_URL", "").strip().rstrip("/")

CONSUMER_KEY = os.getenv("WOOCOMMERCE_CONSUMER_KEY", "").strip()

CONSUMER_SECRET = os.getenv("WOOCOMMERCE_CONSUMER_SECRET", "").strip()


# ==========================================
# CONFIGURATION
# ==========================================

API_VERSION = "wc/v3"

CONNECT_TIMEOUT = 15
READ_TIMEOUT = 90

MAX_ATTEMPTS = 4

RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504,
}


# ==========================================
# VALIDATE CONFIGURATION
# ==========================================


def validate_configuration():

    if not STORE_URL:
        raise ValueError("WooCommerce store URL is missing.")

    if not CONSUMER_KEY:
        raise ValueError("WooCommerce Consumer Key is missing.")

    if not CONSUMER_SECRET:
        raise ValueError("WooCommerce Consumer Secret is missing.")

    if not STORE_URL.startswith("https://"):
        raise ValueError("The WooCommerce store must use HTTPS.")


# ==========================================
# API REQUEST FUNCTION WITH RETRIES
# ==========================================


def get_resource(resource, params=None):

    validate_configuration()

    url = f"{STORE_URL}/wp-json/" f"{API_VERSION}/{resource}"

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:

            response = requests.get(
                url,
                params=params or {},
                auth=(
                    CONSUMER_KEY,
                    CONSUMER_SECRET,
                ),
                timeout=(
                    CONNECT_TIMEOUT,
                    READ_TIMEOUT,
                ),
            )

            if response.status_code == 401:
                raise RuntimeError(
                    "Authentication failed. " "Check WooCommerce API credentials."
                )

            if response.status_code == 403:
                raise RuntimeError(
                    "Access forbidden. " "Check WooCommerce API permissions."
                )

            if (
                response.status_code in RETRYABLE_STATUS_CODES
                and attempt < MAX_ATTEMPTS
            ):

                retry_after = response.headers.get("Retry-After")

                try:
                    wait_time = min(
                        max(float(retry_after), 1),
                        30,
                    )
                except (ValueError, TypeError):
                    wait_time = min(
                        2 ** (attempt - 1),
                        8,
                    )

                response.close()

                print(
                    f"Server returned "
                    f"{response.status_code}. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)
                continue

            response.raise_for_status()

            return response

        except requests.exceptions.Timeout as error:

            if attempt == MAX_ATTEMPTS:
                raise TimeoutError(
                    f"WooCommerce {resource} request "
                    f"timed out after {MAX_ATTEMPTS} attempts."
                ) from error

            wait_time = min(
                2 ** (attempt - 1),
                8,
            )

            print(
                f"Request timed out. "
                f"Attempt {attempt}/{MAX_ATTEMPTS}. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

        except requests.exceptions.ConnectionError as error:

            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    f"Could not connect to WooCommerce "
                    f"after {MAX_ATTEMPTS} attempts."
                ) from error

            wait_time = min(
                2 ** (attempt - 1),
                8,
            )

            print(f"Connection error. " f"Retrying in {wait_time} seconds...")

            time.sleep(wait_time)

        except requests.exceptions.RequestException as error:

            raise RuntimeError(f"WooCommerce API request failed: {error}") from error


# ==========================================
# FETCH CUSTOMERS
# ==========================================


def get_customers(page=1, per_page=100):

    response = get_resource(
        "customers",
        {
            "page": page,
            "per_page": per_page,
        },
    )

    return response.json()


# ==========================================
# FETCH ORDERS
# ==========================================


def get_orders(page=1, per_page=100):

    response = get_resource(
        "orders",
        {
            "page": page,
            "per_page": per_page,
        },
    )

    return response.json()


# ==========================================
# FETCH PRODUCTS
# ==========================================


def get_products(page=1, per_page=100):

    response = get_resource(
        "products",
        {
            "page": page,
            "per_page": per_page,
        },
    )

    return response.json()


# ==========================================
# TEST CONNECTION
# ==========================================


def test_connection():

    validate_configuration()

    resources = [
        "customers",
        "orders",
        "products",
    ]

    results = {}

    for resource in resources:

        response = get_resource(
            resource,
            {
                "per_page": 1,
            },
        )

        data = response.json()

        results[resource] = {
            "status": response.status_code,
            "sample_records": len(data),
            "total_records": response.headers.get(
                "X-WP-Total",
                "Unknown",
            ),
            "total_pages": response.headers.get(
                "X-WP-TotalPages",
                "Unknown",
            ),
        }

    return results


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("WOOCOMMERCE CONNECTION TEST")
    print("=" * 50)

    try:

        results = test_connection()

        for resource, details in results.items():

            print(f"\nResource: {resource}")
            print(f"HTTP Status: {details['status']}")
            print(f"Sample Records: " f"{details['sample_records']}")
            print(f"Total Records: " f"{details['total_records']}")

        print("\nALL API TESTS COMPLETED SUCCESSFULLY!")

    except Exception as error:

        print("\nCONNECTION FAILED!")
        print("Error:", error)
