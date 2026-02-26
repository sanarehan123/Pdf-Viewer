import streamlit as st
from streamlit_pdf_viewer import pdf_viewer
from io import BytesIO

# ────────────────────────────────────────────────
#  Page config & title
# ────────────────────────────────────────────────

st.set_page_config(
    page_title="Multi-PDF Viewer",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Multi-PDF Viewer (up to 20 files)")
st.markdown("Upload multiple PDFs → select one to view in a proper PDF viewer")

# ────────────────────────────────────────────────
#  Initialize session state
# ────────────────────────────────────────────────

if "pdf_files" not in st.session_state:
    st.session_state.pdf_files = []         # list of {"name": str, "data": bytes}

if "selected_pdf" not in st.session_state:
    st.session_state.selected_pdf = None    # name of currently viewed file

MAX_FILES = 20

# ────────────────────────────────────────────────
#  Upload area
# ────────────────────────────────────────────────

col_upload, col_info = st.columns([3, 1])

with col_upload:
    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help=f"You can select up to {MAX_FILES} files at once from your folder"
    )

if uploaded_files:
    # Add new files (avoid duplicates by name)
    current_names = {f["name"] for f in st.session_state.pdf_files}
    
    for file in uploaded_files:
        if file.name not in current_names:
            if len(st.session_state.pdf_files) >= MAX_FILES:
                st.warning(f"Reached maximum of {MAX_FILES} files. Delete some to add more.")
                break
            st.session_state.pdf_files.append({
                "name": file.name,
                "data": file.getvalue()  # bytes
            })
            st.success(f"Added: {file.name}")

# ────────────────────────────────────────────────
#  Show list of uploaded files + delete + select
# ────────────────────────────────────────────────

if st.session_state.pdf_files:
    st.subheader(f"Uploaded files ({len(st.session_state.pdf_files)} / {MAX_FILES})")

    for i, pdf in enumerate(st.session_state.pdf_files):
        col1, col2, col3 = st.columns([5, 1, 1])
        
        with col1:
            st.write(pdf["name"])
        
        with col2:
            if st.button("View", key=f"view_{i}"):
                st.session_state.selected_pdf = pdf["name"]
        
        with col3:
            if st.button("🗑️", key=f"del_{i}"):
                st.session_state.pdf_files.pop(i)
                if st.session_state.selected_pdf == pdf["name"]:
                    st.session_state.selected_pdf = None
                st.rerun()

    st.markdown("---")

# ────────────────────────────────────────────────
#  PDF Viewer area
# ────────────────────────────────────────────────

if st.session_state.selected_pdf:
    selected_name = st.session_state.selected_pdf
    
    # Find the bytes
    pdf_bytes = next(
        (f["data"] for f in st.session_state.pdf_files if f["name"] == selected_name),
        None
    )
    
    if pdf_bytes:
        st.subheader(f"Viewing: {selected_name}")
        
        # ── Option A: Best – streamlit-pdf-viewer component ──
        pdf_viewer(
            input=pdf_bytes,                # bytes
            width=1000,
            height=900,
            render_text=True,               # allows text selection & search
            # You can add annotations/highlights later if needed
        )
        
        # Alternative B: iframe fallback (uncomment if you don't want component)
        # import base64
        # base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
        # pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="900" style="border:none;"></iframe>'
        # st.markdown(pdf_display, unsafe_allow_html=True)

else:
    if st.session_state.pdf_files:
        st.info("Select a file from the list above to view it.")
    else:
        st.info("Upload some PDF files to get started.")

# Small footer
st.markdown("---")
st.caption("Multi-PDF viewer • max 20 files • built with Streamlit")