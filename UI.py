# -*- coding: utf-8 -*-
"""
Created on Fri Jun 13 20:58:06 2025

@author: natha

"""

from tlManager import tlManager
import time
import streamlit as st
from parse_recipes import parse_recipes_from_csv

st.markdown("""
    <style>
    
    .stApp {
    background-image: url('https://images.unsplash.com/photo-1511690743698-d9d85f2fbf38');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    }
    /* Main app container glass effect */
    .block-container {
        background: rgba(0, 0, 0, 0.80);  /* translucent white */
        border: 2px solid rgba(255, 255, 255, 0.2);  /* translucent border */
        border-radius: 15px;
        padding: 2rem;
        margin: 2rem 0;
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);  /* Safari */
    }
    </style>
""", unsafe_allow_html=True)


def init_session_state():
    if "delete_confirm" not in st.session_state:
        st.session_state.delete_confirm = False
    if "clear_new_list_input" not in st.session_state:
        st.session_state.clear_new_list_input = False
    if "clear_new_task" not in st.session_state:
        st.session_state.clear_new_task = False
    


def load_tasklists(tlm):
    tasklists = tlm.view_tasklists()
    titles = [tl['title'] for tl in tasklists]
    id_dict = {tl['title']: tl['id'] for tl in tasklists}
    return titles, id_dict


def select_tasklist(tasklist_titles, tasklist_dict):
    col1, col2, col3, col4 = st.columns(4)
    selected_list = col1.selectbox("Select a List", tasklist_titles)
    tasklist_id = tasklist_dict[selected_list]
    return col1, col2, col3, col4, selected_list, tasklist_id


def open_tasklist(tlm, tasklist_id):
    tl = tlm.tasklist
    tl.open_tasklist(tasklist_id=tasklist_id)
    return tl


def handle_clear_list_button(col2, tl):
    if col2.button("Clear List"):
        tl.empty_tasks()
        st.success(f"{tl.tasklist_name} Cleared")
        time.sleep(1)
        st.rerun()


def handle_create_new_list(col3, col4, tlm):
    if st.session_state.clear_new_list_input:
        st.session_state.new_list_input = ""
        st.session_state.clear_new_list_input = False  # Reset the flag

    new_tasklist = col3.text_input("Create New List", key="new_list_input")
    if col4.button("Create") and new_tasklist:
        # Check if title already exists (assuming titles are unique)
        existing_titles = [tl['title'] for tl in tlm.view_tasklists()]
        if new_tasklist not in existing_titles:
            tlm.create_tasklist(new_tasklist)
            st.session_state.clear_new_list_input = True
            st.success("New List added")
            time.sleep(1)
            st.rerun()


def handle_delete_list(col1, col2, tlm, tasklist_id):
    if col2.button("Delete List"):
        st.session_state.delete_confirm = True

    if st.session_state.delete_confirm:
        st.warning("Are you sure you want to delete this list?")

        if col1.button("Confirm Delete"):
            tlm.delete_tasklist(tasklist_id)
            st.session_state.delete_confirm = False
            st.success("Task list deleted.")
            time.sleep(1)
            st.rerun()

        if col1.button("Cancel"):
            st.session_state.delete_confirm = False
            st.rerun()


def render_recipe_selector(tl):
    col1, col2 = st.columns(2)

    # Let user upload a CSV file
    uploaded_file = col2.file_uploader("Upload a recipe CSV _(Optional)_", type="csv")

    # Use uploaded file if available, else use default path
    if uploaded_file is not None:
        recipes = parse_recipes_from_csv(uploaded_file)  # file-like object
        col2.success("Using uploaded recipe file.")
    else:
        recipes = parse_recipes_from_csv("recipe_template.csv")  # default path
        col2.info("Using default recipe file.")

    recipe_names = ["Begin typing to select…"] + list(recipes.keys())

    # Reset selected_recipe BEFORE widget creation if flagged
    if st.session_state.get("reset_recipe_selectbox", False):
        st.session_state.selected_recipe = "Begin typing to select…"
        st.session_state.reset_recipe_selectbox = False

    if "selected_recipe" not in st.session_state:
        st.session_state.selected_recipe = "Begin typing to select…"

    selected_recipe = col1.selectbox(
        "## Select a Recipe",
        recipe_names,
        index=recipe_names.index(st.session_state.selected_recipe),
        key="selected_recipe"
    )

    if selected_recipe == "Begin typing to select…":
        col1.info("Please select a recipe from the dropdown.")
        return

    recipe_ingredients = recipes[selected_recipe]

    ingredients_to_add = []
    col1.subheader(f"'**{selected_recipe}**' Ingredients")
    for ingredient in recipe_ingredients:
        if col1.checkbox(f"- {ingredient}", value=True, key=ingredient):
            ingredients_to_add.append(ingredient)

    if col1.button("Add Ingredients"):
        tl.add_tasks(ingredients_to_add)
        st.success("Ingredients added to tasklist.")
        st.session_state.reset_recipe_selectbox = True  # Flag to reset selectbox next rerun
        time.sleep(1)
        st.rerun()


def render_new_custom_item(tl):
    if st.session_state.get("clear_new_item", False):
        st.session_state.new_item_title = ""  # match widget key
        st.session_state.clear_new_item = False  # fix flag name too

    new_task = st.text_input("New Item", key="new_item_title")
    if st.button("Add Item") and new_task:
        tl.add_task(new_task)
        st.session_state.clear_new_item = True  # match flag name
        st.success("Custom Item added successfully!")
        st.rerun()


def main():
    st.title("Shopping List Generator")

    tlm = tlManager()
    init_session_state()

    tasklist_titles, tasklist_dict = load_tasklists(tlm)
    col1, col2, col3, col4, selected_list, tasklist_id = select_tasklist(tasklist_titles, tasklist_dict)

    tl = open_tasklist(tlm, tasklist_id)

    handle_clear_list_button(col2, tl)
    handle_create_new_list(col3, col4, tlm)
    handle_delete_list(col1, col2, tlm, tasklist_id)

    render_recipe_selector(tl)
    render_new_custom_item(tl)


if __name__ == "__main__":
    main()
