from common import send_signed_request, logger

def main():
    try:
        resp = send_signed_request("GET", "/fapi/v1/account", {})
        print("✅ Connection successful. Account info received:")
        print(resp)
    except Exception as e:
        logger.exception("❌ Connection failed.")
        print("Error:", e)

if __name__ == "__main__":
    main()
