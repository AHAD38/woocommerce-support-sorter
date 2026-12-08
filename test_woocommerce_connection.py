
from woocommerce_client import test_connection


def main():

    print("=" * 50)
    print("AI HELP DESK")
    print("WOOCOMMERCE CONNECTION TEST")
    print("=" * 50)

    try:

        results = test_connection()

        print("\nCONNECTION SUCCESSFUL!\n")

        for resource, details in results.items():

            print(f"Resource: {resource}")
            print(
                f"HTTP Status: {details['status']}"
            )
            print(
                f"Sample Records: {details['sample_records']}"
            )
            print(
                f"Total Records: {details['total_records']}"
            )
            print(
                f"Total Pages: {details['total_pages']}"
            )
            print("-" * 40)

        print("\nALL API CONNECTION TESTS PASSED!")

    except Exception as error:

        print("\nCONNECTION FAILED!")
        print(str(error))


if __name__ == "__main__":
    main()
