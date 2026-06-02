import streamlit as st
import json
import os
import urllib.parse

# ===== CONFIG =====
st.set_page_config(page_title="Prix Cassé", layout="wide")

DATA_FILE = "products.json"

# ===== STYLE CSS =====
st.markdown("""
<style>
.title {
    font-size: 40px;
    font-weight: bold;
    color: #ff4b4b;
}
.card {
    background-color: #ffffff;
    padding: 15px;
    border-radius: 15px;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}
.price {
    color: green;
    font-size: 20px;
    font-weight: bold;
}
.best {
    color: red;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ===== DATA =====
def load_products():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_products(products):
    with open(DATA_FILE, "w") as f:
        json.dump(products, f)

# ===== INIT =====
if "products" not in st.session_state:
    st.session_state.products = load_products()

if "selected" not in st.session_state:
    st.session_state.selected = None

# ===== HEADER =====
st.markdown("<div class='title'>🔥 Prix Cassé</div>", unsafe_allow_html=True)

# ===== SIDEBAR ADD PRODUCT =====
st.sidebar.header("➕ Ajouter produit")

title = st.sidebar.text_input("Nom")
description = st.sidebar.text_area("Description")
price = st.sidebar.number_input("Prix", min_value=0)
seller = st.sidebar.text_input("Vendeur")
phone = st.sidebar.text_input("Téléphone")
image = st.sidebar.file_uploader("Image", type=["png","jpg","jpeg"])

if st.sidebar.button("Ajouter"):
    if title and seller and phone:

        img_path = None
        if image:
            img_path = "img_" + title.replace(" ", "_") + ".jpg"
            with open(img_path, "wb") as f:
                f.write(image.read())

        new_product = {
            "title": title,
            "description": description,
            "price": int(price),
            "seller": seller,
            "phone": phone,
            "image": img_path
        }

        st.session_state.products.append(new_product)
        save_products(st.session_state.products)

        st.success("✅ Produit ajouté")

# ===== SEARCH =====
search = st.text_input("🔍 Rechercher un produit")

products = st.session_state.products
filtered = [p for p in products if search.lower() in p.get("title","").lower()]

# ===== LIST =====
if st.session_state.selected is None:

    if filtered:

        min_price = min(p["price"] for p in filtered)

        for i, p in enumerate(filtered):

            st.markdown("<div class='card'>", unsafe_allow_html=True)

            col1, col2 = st.columns([1,2])

            # IMAGE
            with col1:
                if p.get("image") and os.path.exists(p["image"]):
                    st.image(p["image"], use_container_width=True)

            # INFOS
            with col2:
                st.subheader(p.get("title",""))
                st.markdown(f"<div class='price'>{p.get('price',0)} FCFA</div>", unsafe_allow_html=True)

                if p["price"] == min_price:
                    st.markdown("<div class='best'>🔥 BEST DEAL</div>", unsafe_allow_html=True)

                st.write(p.get("description",""))

                colA, colB, colC = st.columns(3)

                # DETAIL
                with colA:
                    if st.button("👁️ Voir", key=f"view_{i}"):
                        st.session_state.selected = p

                # WHATSAPP
                with colB:
                    if p.get("phone"):
                        msg = f"Bonjour, je suis intéressé par {p['title']}"
                        link = f"https://wa.me/{p['phone']}?text={urllib.parse.quote(msg)}"
                        st.markdown(f"[📲 WhatsApp]({link})")

                # DELETE
                with colC:
                    if st.button("🗑️", key=f"del_{i}"):
                        st.session_state.products.remove(p)
                        save_products(st.session_state.products)
                        st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.info("Aucun produit")

# ===== DETAIL PAGE =====
else:
    p = st.session_state.selected

    col1, col2 = st.columns([1,2])

    with col1:
        if p.get("image") and os.path.exists(p["image"]):
            st.image(p["image"], use_container_width=True)

    with col2:
        st.title(p.get("title",""))
        st.markdown(f"<div class='price'>{p.get('price',0)} FCFA</div>", unsafe_allow_html=True)

        st.write("📝 Description")
        st.write(p.get("description",""))

        st.write(f"👤 {p.get('seller','')}")
        st.write(f"📞 {p.get('phone','')}")

        if p.get("phone"):
            msg = f"Bonjour, je veux acheter {p['title']}"
            link = f"https://wa.me/{p['phone']}?text={urllib.parse.quote(msg)}"
            st.markdown(f"[📲 Contacter sur WhatsApp]({link})")

    if st.button("⬅️ Retour"):
        st.session_state.selected = None