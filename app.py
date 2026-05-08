
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import sqlite3

# ---------------------------------
# DATABASE CONFIG
# ---------------------------------

DB_NAME = "icore.db"

# ---------------------------------
# DATABASE FUNCTIONS
# ---------------------------------

def create_tables():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS core_submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT,
        product_name TEXT,
        brand TEXT,
        year_manufacture INTEGER,
        working_condition TEXT,
        visible_damage TEXT,
        damage_type TEXT,
        quantity INTEGER,
        latitude REAL,
        longitude REAL,
        image_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def insert_core(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    INSERT INTO core_submissions (
        user_name,
        product_name,
        brand,
        year_manufacture,
        working_condition,
        visible_damage,
        damage_type,
        quantity,
        latitude,
        longitude,
        image_path
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


def get_all_cores():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM core_submissions", conn)
    conn.close()
    return df


# ---------------------------------
# PAGE CONFIG
# ---------------------------------

st.set_page_config(
    page_title="iCore - ElementFlow",
    layout="wide"
)

create_tables()

# ---------------------------------
# DARK THEME
# ---------------------------------

dark_css = """
<style>
.stApp {
    background-color: #0e1117;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #161b22;
}

.stButton>button {
    background-color: orange;
    color: black;
    border-radius: 10px;
}
</style>
"""

st.markdown(dark_css, unsafe_allow_html=True)

# ---------------------------------
# SIDEBAR
# ---------------------------------

st.sidebar.title("iCore - ElementFlow")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Login",
        "Register",
        "Submit Single Core",
        "Bulk Upload",
        "Dashboard"
    ]
)

# ---------------------------------
# LOGIN
# ---------------------------------

if menu == "Login":

    st.title("Login")

    mobile = st.text_input("Mobile Number")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        st.success("Demo Login Successful")

# ---------------------------------
# REGISTER
# ---------------------------------

elif menu == "Register":

    st.title("Register")

    name = st.text_input("Full Name")
    mobile = st.text_input("Mobile")
    email = st.text_input("Email (Optional)")
    address = st.text_area("Address")

    latitude = st.number_input("Latitude")
    longitude = st.number_input("Longitude")

    password = st.text_input("Password", type="password")

    if st.button("Register"):
        st.success("Registration Successful")

# ---------------------------------
# SINGLE CORE SUBMISSION
# ---------------------------------

elif menu == "Submit Single Core":

    st.title("Submit Core")

    user_name = st.text_input("Your Name")

    product_name = st.text_input("Product Name")

    brand = st.selectbox(
        "Brand",
        [
            "Bosch",
            "Valeo",
            "Denso",
            "Delphi",
            "Other"
        ]
    )

    year = st.number_input(
        "Year of Manufacture",
        min_value=1980,
        max_value=2035,
        step=1
    )

    working = st.radio(
        "Working Condition",
        [
            "Working",
            "Non Working"
        ]
    )

    visible_damage = st.radio(
        "Visible Damage",
        [
            "Yes",
            "No"
        ]
    )

    damage_type = st.multiselect(
        "Type of Damage",
        [
            "Broken Housing",
            "Burnt",
            "Corrosion",
            "Leakage",
            "Cracked",
            "Rust"
        ]
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        value=1
    )

    latitude = st.number_input("Latitude")
    longitude = st.number_input("Longitude")

    uploaded_image = st.file_uploader(
        "Upload Image",
        type=["jpg", "png", "jpeg"]
    )

    image_path = ""

    if uploaded_image:

        os.makedirs("uploads", exist_ok=True)

        image_path = f"uploads/{uploaded_image.name}"

        with open(image_path, "wb") as f:
            f.write(uploaded_image.getbuffer())

    if st.button("Submit Core"):

        insert_core((
            user_name,
            product_name,
            brand,
            year,
            working,
            visible_damage,
            ",".join(damage_type),
            quantity,
            latitude,
            longitude,
            image_path
        ))

        st.success("Core Submitted Successfully")

# ---------------------------------
# BULK UPLOAD
# ---------------------------------

elif menu == "Bulk Upload":

    st.title("Bulk Upload")

    st.download_button(
        "Download CSV Template",
        data="""product_name,brand,year,working,damage_type,quantity""",
        file_name="core_template.csv"
    )

    uploaded_csv = st.file_uploader(
        "Upload CSV",
        type=["csv"]
    )

    if uploaded_csv:

        df = pd.read_csv(uploaded_csv)

        st.dataframe(df)

        st.success("CSV Uploaded")

# ---------------------------------
# DASHBOARD
# ---------------------------------

elif menu == "Dashboard":

    st.title("Core Collection Dashboard")

    df = get_all_cores()

    if df.empty:

        st.warning("No data available")

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Cores",
            len(df)
        )

        c2.metric(
            "Working",
            len(df[df["working_condition"] == "Working"])
        )

        c3.metric(
            "Damaged",
            len(df[df["visible_damage"] == "Yes"])
        )

        st.markdown("---")

        st.subheader("Brand Distribution")

        brand_counts = df["brand"].value_counts()

        fig, ax = plt.subplots()

        ax.pie(
            brand_counts.values,
            labels=brand_counts.index,
            autopct="%1.1f%%"
        )

        st.pyplot(fig)

        st.subheader("Recent Submissions")

        st.dataframe(df)

        csv = df.to_csv(index=False)

        st.download_button(
            "Download Database CSV",
            csv,
            file_name="icore_database.csv"
        )
