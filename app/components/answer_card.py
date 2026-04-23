import streamlit as st


def render_answer(result: dict):
    st.subheader("Answer")
    st.write(result["answer"])

    if result.get("entities"):
        st.markdown("**Entities found**")
        st.write(" · ".join(result["entities"]))

    if result.get("sources"):
        st.markdown("**Source abstracts**")
        for pmid in sorted(set(result["sources"])):
            st.markdown(f"- [PMID {pmid}](https://pubmed.ncbi.nlm.nih.gov/{pmid}/)")
