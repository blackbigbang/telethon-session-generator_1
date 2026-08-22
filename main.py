import os
import asyncio

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import (
    PhoneCodeInvalidError,
    PhoneCodeExpiredError,
    SessionPasswordNeededError,
    PhoneNumberInvalidError,
    RPCError,
)
#############################
api_id = 12345678..
api_hash = "your_api_hash"
############################

SESSION_NAME = "session"
STRING_FILE_NAME = "string_session.txt"

DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
DESKTOP_STRING_PATH = os.path.join(DESKTOP_PATH, STRING_FILE_NAME)


def remove_local_sessions():
    for fname in (
        f"{SESSION_NAME}.session",
        STRING_FILE_NAME,
        DESKTOP_STRING_PATH,
    ):
        try:
            if os.path.exists(fname):
                os.remove(fname)
                print(f"Deleted: {fname}")
        except Exception as e:
            print(f"Failed to delete {fname}: {e}")


def make_client():
    return TelegramClient(SESSION_NAME, api_id, api_hash)


async def run_flow():
    print("Telegram StringSession Generator started.\n")

    while True:
        phone = input(
            "Enter your phone number with country code (e.g. +98...): "
        ).strip()

        if not phone:
            print("Phone number cannot be empty.\n")
            continue

        client = make_client()

        try:
            await client.connect()
        except Exception as e:
            print(f"Failed to connect to Telegram: {e}")
            return

        try:
            sent = await client.send_code_request(phone)

        except PhoneNumberInvalidError:
            print("Invalid phone number.\n")
            await client.disconnect()
            continue

        except RPCError as e:
            print(f"Telegram RPC error: {e}\n")
            await client.disconnect()
            continue

        except Exception as e:
            print(f"Failed to send login code: {e}\n")
            await client.disconnect()
            continue

        code = input("Enter the login code: ").strip()

        try:
            await client.sign_in(
                phone=phone,
                code=code,
                phone_code_hash=sent.phone_code_hash,
            )

        except PhoneCodeInvalidError:
            print("\nInvalid code. Previous session will be removed.\n")

            try:
                await client.disconnect()
            except Exception:
                pass

            remove_local_sessions()
            continue

        except PhoneCodeExpiredError:
            print("\nThe code has expired. Please try again.\n")

            try:
                await client.disconnect()
            except Exception:
                pass

            remove_local_sessions()
            continue

        except SessionPasswordNeededError:
            try:
                password = input(
                    "Two-factor authentication is enabled. Enter your password: "
                ).strip()

                await client.sign_in(password=password)

            except Exception as e:
                print(f"2FA login failed: {e}\n")

                try:
                    await client.disconnect()
                except Exception:
                    pass

                remove_local_sessions()
                continue

        except Exception as e:
            print(f"Unknown login error: {e}\n")

            try:
                await client.disconnect()
            except Exception:
                pass

            remove_local_sessions()
            continue

        try:
            me = await client.get_me()
            username = me.username or "no_username"

            print(
                f"\nLogin successful: "
                f"{me.first_name} (@{username})"
            )

            string_session = StringSession.save(client.session)

            try:
                with open(
                    STRING_FILE_NAME,
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(string_session)

                print(
                    f"String session saved to: "
                    f"{STRING_FILE_NAME}"
                )

            except Exception as e:
                print(f"Failed to save local file: {e}")

            try:
                os.makedirs(DESKTOP_PATH, exist_ok=True)

                with open(
                    DESKTOP_STRING_PATH,
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(string_session)

                print(
                    f"String session saved to desktop: "
                    f"{DESKTOP_STRING_PATH}"
                )

            except Exception as e:
                print(f"Failed to save on desktop: {e}")

            print("\n" + "=" * 60)
            print("STRING SESSION")
            print("=" * 60)
            print(string_session)
            print("=" * 60)

            try:
                import pyperclip

                pyperclip.copy(string_session)
                print("String session copied to clipboard.")

            except Exception:
                print(
                    "Clipboard support is unavailable."
                )
                print("Install it with:")
                print("pip install pyperclip")

        except Exception as e:
            print(f"Failed to retrieve account information: {e}")

        finally:
            try:
                await client.disconnect()
            except Exception:
                pass

        break


if __name__ == "__main__":
    try:
        asyncio.run(run_flow())
    except KeyboardInterrupt:
        print("\nExiting...")
