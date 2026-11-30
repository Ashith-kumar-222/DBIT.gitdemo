"""College Management & Analytics Dashboard — Streamlit mini project."""

from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


st.set_page_config(page_title="College Management Dashboard", page_icon="🎓", layout="wide")

SALES_FILE = Path(__file__).with_name("sales.csv")
DEMO_USERNAME = "admin"
DEMO_PASSWORD = "college123"


def init_state():
    defaults = {"logged_in": False, "profiles": [], "feedback": [], "gallery": []}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_page():
    st.title("🎓 College Management & Analytics Dashboard")
    st.write("Sign in to manage student information and explore college analytics.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        if username == DEMO_USERNAME and password == DEMO_PASSWORD:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Signed in successfully.")
            st.rerun()
        else:
            st.error("Username or password is incorrect.")
    st.caption("Demo credentials: admin / college123")


def sales_page():
    st.title("Sales Analysis")
    uploaded = st.file_uploader("Upload a sales CSV", type=["csv"], key="sales_csv")
    try:
        data = pd.read_csv(uploaded) if uploaded else pd.read_csv(SALES_FILE)
    except Exception as exc:
        st.error(f"Could not read the sales file: {exc}")
        return
    required = {"Product", "Category", "Region", "Units", "Revenue", "Date"}
    if not required.issubset(data.columns):
        st.error("CSV must include: Product, Category, Region, Units, Revenue, Date.")
        return
    data["Revenue"] = pd.to_numeric(data["Revenue"], errors="coerce").fillna(0)
    data["Units"] = pd.to_numeric(data["Units"], errors="coerce").fillna(0)
    with st.sidebar:
        st.subheader("Sales filters")
        products = st.multiselect("Product", sorted(data.Product.dropna().unique()))
        categories = st.multiselect("Category", sorted(data.Category.dropna().unique()))
        regions = st.multiselect("Region", sorted(data.Region.dropna().unique()))
    filtered = data.copy()
    if products: filtered = filtered[filtered.Product.isin(products)]
    if categories: filtered = filtered[filtered.Category.isin(categories)]
    if regions: filtered = filtered[filtered.Region.isin(regions)]
    avg = filtered.Revenue.mean() if len(filtered) else 0
    c1, c2, c3 = st.columns(3)
    c1.metric("Total revenue", f"₹{filtered.Revenue.sum():,.0f}")
    c2.metric("Units sold", f"{filtered.Units.sum():,.0f}")
    c3.metric("Average sale", f"₹{avg:,.0f}")
    tab1, tab2, tab3 = st.tabs(["Records", "Product sales", "Category mix"])
    with tab1: st.dataframe(filtered, use_container_width=True, hide_index=True)
    with tab2:
        by_product = filtered.groupby("Product").Units.sum().sort_values(ascending=False)
        st.bar_chart(by_product)
    with tab3:
        by_category = filtered.groupby("Category").Revenue.sum()
        if by_category.empty:
            st.info("No sales match these filters.")
        else:
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.pie(by_category, labels=by_category.index, autopct="%1.1f%%", startangle=90)
            ax.axis("equal")
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)


def profile_page():
    st.title("Student Profile")
    with st.form("profile_form", clear_on_submit=True):
        a, b = st.columns(2)
        name = a.text_input("Full name")
        email = b.text_input("Email")
        mobile = a.text_input("Mobile number")
        dob = b.date_input("Date of birth", value=date(2005, 1, 1), max_value=date.today())
        department = a.selectbox("Department", ["Computer Science", "Commerce", "Engineering", "Arts", "Science", "Other"])
        semester = b.selectbox("Semester", list(range(1, 9)))
        gender = st.radio("Gender", ["Female", "Male", "Non-binary", "Prefer not to say"], horizontal=True)
        skills = st.multiselect("Technical skills", ["Python", "Java", "C/C++", "SQL", "Web development", "Data analysis", "Other"])
        description = st.text_area("About the student")
        submitted = st.form_submit_button("Save profile", type="primary")
    if submitted:
        if not name.strip() or not email.strip():
            st.error("Name and email are required.")
        else:
            st.session_state.profiles.append({"Name": name.strip(), "Email": email.strip(), "Mobile": mobile,
                "Date of birth": dob.isoformat(), "Department": department, "Semester": semester,
                "Gender": gender, "Skills": ", ".join(skills), "About": description})
            st.success("Student profile saved.")
    if st.session_state.profiles:
        st.subheader("Saved profiles")
        st.dataframe(pd.DataFrame(st.session_state.profiles), use_container_width=True, hide_index=True)


def feedback_page():
    st.title("Student Feedback")
    with st.form("feedback_form", clear_on_submit=True):
        name = st.text_input("Student name")
        department = st.selectbox("Department", ["Computer Science", "Commerce", "Engineering", "Arts", "Science", "Other"], key="feedback_department")
        subject = st.selectbox("Subject", ["Mathematics", "Computer Science", "English", "Physics", "Other"])
        teaching = st.slider("Teaching", 1, 5, 3)
        content = st.slider("Course content", 1, 5, 3)
        labs = st.slider("Laboratories", 1, 5, 3)
        suggestions = st.text_area("Suggestions")
        submitted = st.form_submit_button("Submit feedback", type="primary")
    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        else:
            st.session_state.feedback.append({"Name": name.strip(), "Department": department, "Subject": subject,
                "Teaching": teaching, "Content": content, "Laboratories": labs, "Suggestions": suggestions})
            st.success("Thank you. Your feedback has been recorded.")
    feedback = st.session_state.feedback
    if feedback:
        df = pd.DataFrame(feedback)
        scores = df[["Teaching", "Content", "Laboratories"]].mean()
        st.metric("Average rating", f"{scores.mean():.1f} / 5")
        st.line_chart(scores)
        st.subheader("Submitted feedback")
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No feedback has been submitted yet.")


def images_page():
    st.title("Image Upload Gallery")
    files = st.file_uploader("Upload JPG, JPEG or PNG images", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
    if files:
        known = {item["name"] for item in st.session_state.gallery}
        for file in files:
            if file.name not in known:
                from PIL import Image
                image = Image.open(file)
                st.session_state.gallery.append({"name": file.name, "image": image.copy(), "size": len(file.getvalue())})
                known.add(file.name)
    if not st.session_state.gallery:
        st.info("Choose one or more images to build the gallery.")
        return
    tabs = st.tabs([f"Gallery ({len(st.session_state.gallery)})", "Details"])
    with tabs[0]:
        cols = st.columns(3)
        for i, item in enumerate(st.session_state.gallery):
            with cols[i % 3]:
                st.image(item["image"], caption=item["name"], use_container_width=True)
                st.write(f"{item['image'].width} × {item['image'].height} px · {item['size'] / 1024:.1f} KB")
    with tabs[1]:
        st.dataframe(pd.DataFrame([{"Filename": x["name"], "Dimensions": f"{x['image'].width} × {x['image'].height}", "Size (KB)": round(x["size"]/1024, 1)} for x in st.session_state.gallery]), hide_index=True, use_container_width=True)


def main():
    init_state()
    if not st.session_state.logged_in:
        login_page()
        return
    pages = {"Sales Analysis": sales_page, "Student Profile": profile_page,
             "Student Feedback": feedback_page, "Image Upload": images_page}
    with st.sidebar:
        st.title("🎓 College Portal")
        st.write(f"Signed in as **{st.session_state.get('username', 'admin')}**")
        selection = st.radio("Navigate", list(pages))
        if st.button("Log out", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
    pages[selection]()


if __name__ == "__main__":
    main()
