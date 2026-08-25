import streamlit as st
import json
import os
import base64
import hashlib
from cryptography.fernet import Fernet


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Password Manager",
    page_icon="🔐",
    layout="centered"
)


# --------------------------------------------------
# FILE SETTINGS
# --------------------------------------------------

DATA_FILE = "passwords.dat"
SALT_FILE = "salt.dat"


# --------------------------------------------------
# CREATE ENCRYPTION KEY
# --------------------------------------------------

def create_key(master_password):

    if os.path.exists(SALT_FILE):

        with open(SALT_FILE, "rb") as file:
            salt = file.read()

    else:

        salt = os.urandom(16)

        with open(SALT_FILE, "wb") as file:
            file.write(salt)

    key = hashlib.pbkdf2_hmac(
        "sha256",
        master_password.encode(),
        salt,
        100000
    )

    return base64.urlsafe_b64encode(key)


# --------------------------------------------------
# LOAD PASSWORDS
# --------------------------------------------------

def load_passwords(fernet):

    if not os.path.exists(DATA_FILE):
        return {}

    try:

        with open(DATA_FILE, "rb") as file:
            encrypted_data = file.read()

        decrypted_data = fernet.decrypt(encrypted_data)

        return json.loads(decrypted_data.decode())

    except Exception:

        return {}


# --------------------------------------------------
# SAVE PASSWORDS
# --------------------------------------------------

def save_passwords(passwords, fernet):

    data = json.dumps(passwords, indent=4).encode()

    encrypted_data = fernet.encrypt(data)

    with open(DATA_FILE, "wb") as file:
        file.write(encrypted_data)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🔐 Password Manager")

st.write(
    "A simple and secure password management application "
    "built using Python and Streamlit."
)

st.divider()


# --------------------------------------------------
# MASTER PASSWORD
# --------------------------------------------------

st.subheader("🔑 Master Password")

master_password = st.text_input(
    "Enter your master password",
    type="password"
)


if master_password:

    key = create_key(master_password)

    fernet = Fernet(key)

    passwords = load_passwords(fernet)


    # --------------------------------------------------
    # ADD PASSWORD
    # --------------------------------------------------

    st.subheader("➕ Add New Password")

    website = st.text_input(
        "Website / Application",
        placeholder="Example: Google"
    )

    username = st.text_input(
        "Username / Email",
        placeholder="Example: user@gmail.com"
    )

    password = st.text_input(
        "Password",
        type="password",
        placeholder="Enter password"
    )


    if st.button("🔒 Save Password", use_container_width=True):

        if website and username and password:

            passwords[website] = {
                "username": username,
                "password": password
            }

            save_passwords(passwords, fernet)

            st.success(
                f"Password for {website} saved successfully!"
            )

        else:

            st.warning(
                "Please fill in all fields."
            )


    st.divider()


    # --------------------------------------------------
    # SEARCH PASSWORD
    # --------------------------------------------------

    st.subheader("🔎 Search Password")

    search = st.text_input(
        "Search website",
        placeholder="Enter website name"
    )


    if search:

        found = False

        for website_name, details in passwords.items():

            if search.lower() in website_name.lower():

                found = True

                st.info(
                    f"🌐 Website: {website_name}"
                )

                st.write(
                    f"👤 Username: {details['username']}"
                )

                st.code(
                    details["password"]
                )


        if not found:

            st.warning("No password found.")


    st.divider()


    # --------------------------------------------------
    # SAVED PASSWORDS
    # --------------------------------------------------

    st.subheader("📋 Saved Passwords")

    if passwords:

        for website_name, details in passwords.items():

            with st.expander(
                f"🌐 {website_name}"
            ):

                st.write(
                    f"**Username:** {details['username']}"
                )

                st.write(
                    f"**Password:** `{details['password']}`"
                )


                if st.button(
                    f"🗑️ Delete {website_name}",
                    key=f"delete_{website_name}"
                ):

                    del passwords[website_name]

                    save_passwords(
                        passwords,
                        fernet
                    )

                    st.success(
                        "Password deleted successfully."
                    )

                    st.rerun()

    else:

        st.info(
            "No passwords saved yet."
        )


else:

    st.info(
        "🔑 Enter your master password to access the Password Manager."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "🔐 Password Manager | Built with Python & Streamlit"
)
