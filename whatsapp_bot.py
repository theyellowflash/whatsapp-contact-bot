"""Send a personalised WhatsApp message to contacts who agreed to receive it.

Preview (default, sends nothing):
    python whatsapp_bot.py contacts.csv "class starts at 9am tomorrow"
Send:
    python whatsapp_bot.py contacts.csv "class starts at 9am tomorrow" --send
"""
import argparse
import platform
import time

import pandas as pd

# WhatsApp Web's generated class names. They change often: update them here.
SEARCH_BOX = "html-input.xdj266r"
RESULT_ITEM = "x78zum5.x6ikm8r"
MESSAGE_BOX = "copyable-text.x15bjb6t"
# WhatsApp shows this many matching elements even when nothing is found.
EMPTY_RESULT_COUNT = 9

REQUIRED = ["FirstName", "TelHP", "OptIn"]


def load_contacts(path):
    """Read the CSV and keep only contacts marked OptIn = yes."""
    df = pd.read_csv(path, dtype=str).fillna("")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing column(s): {', '.join(missing)}")
    opted_in = df["OptIn"].str.strip().str.lower() == "yes"
    has_phone = df["TelHP"].str.strip() != ""
    return df[opted_in & has_phone].drop_duplicates("TelHP")


def build_message(first_name, message, greeting="Hi"):
    return f"{greeting} {first_name.strip().capitalize()}, {message}"


def send_all(contacts, message):
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait

    select_all = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL
    sent, failed = 0, []
    driver = webdriver.Chrome()
    try:
        driver.get("https://web.whatsapp.com/")
        input("Scan the QR code, wait for your chats to load, then press Enter: ")
        wait = WebDriverWait(driver, 10)

        for person in contacts.itertuples():
            try:
                search = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, SEARCH_BOX)))
                search.send_keys(select_all, "a")
                search.send_keys(Keys.DELETE)
                search.send_keys(person.TelHP, Keys.RETURN)
                time.sleep(1)

                if len(driver.find_elements(By.CLASS_NAME, RESULT_ITEM)) <= EMPTY_RESULT_COUNT:
                    failed.append(person.FirstName)
                    continue

                box = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, MESSAGE_BOX)))
                box.send_keys(build_message(person.FirstName, message), Keys.RETURN)
                sent += 1
                time.sleep(2)
            except WebDriverException as error:
                print(f"Could not message {person.FirstName}: {type(error).__name__}")
                failed.append(person.FirstName)
    finally:
        driver.quit()
    print(f"Sent: {sent}. Not sent: {', '.join(failed) or 'none'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("contacts")
    parser.add_argument("message")
    parser.add_argument("--send", action="store_true", help="actually send the messages")
    args = parser.parse_args()

    contacts = load_contacts(args.contacts)
    if args.send:
        send_all(contacts, args.message)
        return
    for person in contacts.itertuples():
        print(f"{person.TelHP}: {build_message(person.FirstName, args.message)}")
    print(f"Preview only: {len(contacts)} message(s). Add --send to send them.")


if __name__ == "__main__":
    main()
