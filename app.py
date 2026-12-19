# Teacher Edition launcher; Python 3.13 required.
import sys
from pathlib import Path
from importlib.machinery import SourcelessFileLoader
if sys.version_info[:2] != (3,13):
    import streamlit as st
    st.error("請使用 Python 3.13 執行教師展示版。")
    st.stop()
root=Path(__file__).resolve().parent
if str(root) not in sys.path: sys.path.insert(0,str(root))
exec(SourcelessFileLoader("beau_main",str(root/"beau_main.pyc")).get_code("beau_main"),globals())
