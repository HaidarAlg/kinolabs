"""Wed 16 Dec - Demo page. Run with: uv run streamlit run src/kinolabs/app.py

For now it only runs the reader; each stage is added as it lands.
"""

import streamlit as st
from dotenv import load_dotenv

from kinolabs.reader import ReaderError, read_procedure

load_dotenv()

st.set_page_config(page_title="KinoLabs", layout="wide")
st.title("KinoLabs")
st.caption("Lab procedure in, plant design out. AI reads the procedure; engineering code computes every number.")

procedure = st.text_area("Lab procedure", height=300, placeholder="Paste a bioethanol fermentation procedure...")

if st.button("Read procedure", type="primary", disabled=not procedure.strip()):
    with st.spinner("Reading the procedure..."):
        try:
            spec = read_procedure(procedure)
        except ReaderError as e:
            st.error(str(e))
        else:
            st.subheader("Process spec")
            st.json(spec.model_dump())
