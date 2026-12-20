import streamlit as st
import library as lib

st.set_page_config(page_title="Stillfinder", page_icon="🔎", layout="wide")
st.markdown("""
<style>
.block-container {max-width:1150px; padding-top:4rem}
h1 {letter-spacing:-.055em}
[data-testid="stImage"] img {aspect-ratio: 4/3; object-fit:cover; border-radius:10px}
</style>
""", unsafe_allow_html=True)

st.badge("On this device", icon=":material/lock:", color="green")
title, action = st.columns([4, 1], vertical_alignment="center")
title.title("Stillfinder")
if action.button("Re-index", icon=":material/refresh:", width="stretch"):
    bar = st.progress(0, text="Checking your library…")
    try:
        stats = lib.index(bar.progress)
        st.success("{encoded} indexed · {reused} reused · {removed} removed".format(**stats))
        if stats["skipped"]:
            st.warning("Skipped unreadable files")
            st.text("\n".join(stats["skipped"]))
    except (RuntimeError, OSError) as error:
        st.error(str(error))
    finally:
        bar.empty()

total = lib.count()
query = st.text_input("Search photos", placeholder="Try “sunset on the beach”",
                      icon=":material/search:", max_chars=250).strip()
st.caption(f"{total:,} photos indexed  ·  Press Enter to search")
if not total or not query:
    with st.container(border=True):
        st.subheader("Add photos to your library")
        st.write("Copy photos or folders here, then click **Re-index**.")
        st.code(str(lib.PHOTOS), language=None)
        st.caption("JPG, JPEG, PNG and WebP  ·  Subfolders included")
    st.stop()

with st.spinner("Finding matches…"):
    results = lib.search(query)
st.divider()
st.subheader("Best matches")
st.caption("Higher similarity means a closer match. Scores are not percentages.")
for i, (path, score) in enumerate(results):
    if i % 3 == 0:
        columns = st.columns(3)
    with columns[i % 3], st.container(border=True):
        try:
            st.image(lib.photo(path, 640), width="stretch")
        except (OSError, ValueError):
            st.warning("Photo unavailable. Re-index to refresh.")
        st.caption(f"#{i+1:02}  ·  Similarity {score:.3f}")
        with st.expander("Show full path"):
            st.code(str(path), language=None, wrap_lines=True)
