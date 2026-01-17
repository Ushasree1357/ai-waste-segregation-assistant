import streamlit as st
import pandas as pd
from difflib import get_close_matches

st.set_page_config(page_title="Recycling Assistant (Advanced)", page_icon="♻️", layout="centered")

# -------------------------
# Load Dataset
# -------------------------
df = pd.read_csv("waste_data.csv")
df["item_lower"] = df["item"].str.lower().str.strip()

# -------------------------
# Helper Functions
# -------------------------
def smart_category_guess(text):
    text = text.lower()

    if any(word in text for word in ["banana", "peel", "food", "vegetable", "tea", "coffee", "egg"]):
        return "Wet Waste"
    if any(word in text for word in ["plastic", "paper", "cardboard", "glass", "metal", "tin", "packet"]):
        return "Dry Waste"
    if any(word in text for word in ["battery", "phone", "mobile", "charger", "laptop", "earphone", "printer"]):
        return "E-Waste"
    if any(word in text for word in ["medicine", "tablet", "syrup", "paint", "cfl", "tube", "bulb", "sanitary"]):
        return "Hazardous Waste"

    return "Unknown"

def get_disposal_tip_by_category(category):
    if category == "Wet Waste":
        return "Use wet waste bin / compost at home", "Wet waste can be composted to reduce landfill."
    if category == "Dry Waste":
        return "Use dry waste bin / recycle", "Clean and dry items improve recycling efficiency."
    if category == "E-Waste":
        return "Give to authorized e-waste collection center", "E-waste contains harmful chemicals and valuable metals."
    if category == "Hazardous Waste":
        return "Dispose safely at hazardous waste facility", "Hazardous waste must not be mixed with normal waste."
    return "No suggestion available", "Try entering a clearer waste item name."

def category_badge(category):
    if category == "Wet Waste":
        st.success("🟢 Wet Waste")
    elif category == "Dry Waste":
        st.info("🔵 Dry Waste")
    elif category == "E-Waste":
        st.warning("🟠 E-Waste")
    elif category == "Hazardous Waste":
        st.error("🔴 Hazardous Waste")
    else:
        st.write("⚫ Unknown")

# -------------------------
# UI
# -------------------------
st.title("♻️ Recycling Assistant (Advanced)")
st.write("Type a waste item and get category + disposal method + sustainability tips.")

# Sidebar
st.sidebar.header("📌 Options")
category_filter = st.sidebar.selectbox(
    "Filter dataset by category (optional)",
    ["All", "Wet Waste", "Dry Waste", "E-Waste", "Hazardous Waste"]
)

st.sidebar.download_button(
    label="⬇️ Download Dataset CSV",
    data=df.drop(columns=["item_lower"]).to_csv(index=False),
    file_name="waste_data.csv",
    mime="text/csv"
)

# Input
if "user_item" not in st.session_state:
    st.session_state.user_item = ""

user_item = st.text_input(
    "🔎 Enter waste item (Example: plastic bottle, banana peel, battery)",
    value=st.session_state.user_item
)

col1, col2, col3 = st.columns(3)

with col1:
    check_btn = st.button("✅ Check Category")
with col2:
    show_all = st.button("📋 Show Dataset Items")
with col3:
    clear_btn = st.button("🧹 Clear")

if clear_btn:
    st.session_state.user_item = ""
    st.rerun()

# Show dataset
if show_all:
    st.subheader("📌 Dataset Items")
    if category_filter == "All":
        st.dataframe(df[["item", "category", "disposal"]])
    else:
        st.dataframe(df[df["category"] == category_filter][["item", "category", "disposal"]])

# Check logic
if check_btn:
    if user_item.strip() == "":
        st.warning("Please enter an item name.")
    else:
        item_lower = user_item.lower().strip()

        # 1) Exact match
        exact_match = df[df["item_lower"] == item_lower]

        if not exact_match.empty:
            row = exact_match.iloc[0]
            st.success("✅ Exact match found in dataset!")

            st.subheader("📌 Waste Category")
            category_badge(row["category"])

            st.subheader("🗑️ Disposal Method")
            st.write(row["disposal"])

            st.subheader("🌱 Sustainability Tip")
            st.write(row["tip"])

        else:
            # 2) Close match suggestion
            all_items = df["item_lower"].tolist()
            close = get_close_matches(item_lower, all_items, n=1, cutoff=0.6)

            if close:
                suggested = close[0]
                row = df[df["item_lower"] == suggested].iloc[0]

                st.warning("⚠️ Exact item not found, but closest match found!")
                st.write(f"Did you mean: **{row['item']}** ?")

                st.subheader("📌 Waste Category")
                category_badge(row["category"])

                st.subheader("🗑️ Disposal Method")
                st.write(row["disposal"])

                st.subheader("🌱 Sustainability Tip")
                st.write(row["tip"])

            else:
                # 3) Smart AI guess
                guessed_category = smart_category_guess(item_lower)
                disposal, tip = get_disposal_tip_by_category(guessed_category)

                st.error("❌ Item not found in dataset.")
                st.info("🤖 AI Guess (based on keywords)")

                st.subheader("📌 Predicted Waste Category")
                category_badge(guessed_category)

                st.subheader("🗑️ Suggested Disposal Method")
                st.write(disposal)

                st.subheader("🌱 Sustainability Tip")
                st.write(tip)

# Extra section
st.markdown("---")
st.subheader("🌍 Why Waste Segregation is Important?")
st.write("""
✅ Reduces landfill waste  
✅ Improves recycling efficiency  
✅ Prevents pollution  
✅ Supports sustainable living  
""")

st.caption("Developed for AICTE 1M1B AI for Sustainability Internship | By Gowni Ushasree")
