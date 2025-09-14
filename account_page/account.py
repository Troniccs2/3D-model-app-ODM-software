import streamlit as st

def show_account_page():
    st.title(" My Account")

    if "user_info" not in st.session_state:
        st.session_state.user_info = {
            "name": "John",
            "surname": "Doe",
            "insurance": "XYZ Health",
            "id_number": "123456789"
        }

    with st.form("account_form"):
        name = st.text_input("Name", st.session_state.user_info["name"])
        surname = st.text_input("Surname", st.session_state.user_info["surname"])
        insurance = st.text_input("Insurance", st.session_state.user_info["insurance"])
        id_number = st.text_input("ID Number", st.session_state.user_info["id_number"])

        submitted = st.form_submit_button("Update")

        if submitted:
            st.session_state.user_info.update({
                "name": name,
                "surname": surname,
                "insurance": insurance,
                "id_number": id_number
            })
            st.success("✅ Your information has been updated!")

    st.write("### Current Info")
    st.json(st.session_state.user_info)
