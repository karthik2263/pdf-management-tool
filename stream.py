import streamlit as st
import os
import tempfile
from pathlib import Path
import base64
from io import BytesIO

# PDF Libraries
import PyPDF2
from PyPDF2 import PdfReader, PdfWriter, PdfMerger
import pdfplumber

# Image Processing
from PIL import Image

# Set page configuration with custom theme
st.set_page_config(
    page_title="PDF Management Tool",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS for styling
def local_css():
    st.markdown("""
    <style>
    /* Main styling */
    .main-header {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }

    .sub-header {
        font-size: 1.5rem;
        color: #4a5568;
        text-align: center;
        margin-bottom: 2rem;
    }

    /* Card styling */
    .feature-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
    }

    .feature-card:hover {
        transform: translateY(-5px);
    }

    .operation-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        border-left: 5px solid #667eea;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        margin: 1rem 0;
    }

    /* Button styling */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }

    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
    }

    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #4a5568 0%, #2d3748 100%);
    }

    .sidebar-title {
        color: white !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        text-align: center;
        margin-bottom: 2rem !important;
    }

    /* File uploader styling */
    .uploadedFile {
        background: #f7fafc;
        border: 2px dashed #cbd5e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }

    /* Progress and status */
    .success-message {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
    }

    .warning-message {
        background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
    }

    .error-message {
        background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
    }

    /* Download button styling */
    .download-btn {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 25px;
        text-decoration: none;
        font-weight: 600;
        display: inline-block;
        margin: 0.5rem 0;
        text-align: center;
        transition: all 0.3s ease;
    }

    .download-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(72, 187, 120, 0.3);
        color: white;
        text-decoration: none;
    }

    /* Icon styling */
    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
        display: block;
        text-align: center;
    }

    /* Custom radio buttons */
    .stRadio > div {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        margin: 0.5rem;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    </style>
    """, unsafe_allow_html=True)


class PDFManagementTool:
    def __init__(self):
        local_css()
        self.setup_ui()

    def setup_ui(self):
        # Main header with gradient
        st.markdown('<h1 class="main-header">📄 PDF Management Tool</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">An all-in-one solution for all your PDF needs</p>', unsafe_allow_html=True)

        # Sidebar for navigation with custom styling
        with st.sidebar:
            st.markdown('<h2 class="sidebar-title">🚀 Navigation</h2>', unsafe_allow_html=True)

            operation = st.radio(
                "Choose Operation:",
                ["🏠 Dashboard", "📖 Extract Text", "🔄 Merge PDFs", "✂️ Split PDF", "🖼️ PDF to JPG", "📄 JPG to PDF"],
                key="nav"
            )

            # Add some metrics in sidebar
            st.markdown("---")
            st.markdown("### 📊 Quick Stats")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Operations", "6", "All-in-One")
            with col2:
                st.metric("Format Support", "PDF/JPG", "Dual")

            st.markdown("---")
            st.markdown("### 🛠️ Built With")
            st.markdown("""
            - **Streamlit** - Web Framework
            - **PyPDF2** - PDF Processing
            - **pdfplumber** - Text Extraction
            - **Pillow** - Image Processing
            """)

        # Main content based on selection
        if operation == "🏠 Dashboard":
            self.show_dashboard()
        elif operation == "📖 Extract Text":
            self.extract_text()
        elif operation == "🔄 Merge PDFs":
            self.merge_pdfs()
        elif operation == "✂️ Split PDF":
            self.split_pdf()
        elif operation == "🖼️ PDF to JPG":
            self.pdf_to_jpg()
        elif operation == "📄 JPG to PDF":
            self.jpg_to_pdf()

    def show_dashboard(self):
        st.markdown("## 🎯 Welcome to Your PDF Workspace!")

        # Feature cards
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">📖</span>
                <h3>Text Extraction</h3>
                <p>Extract text from PDF files with precision and save as readable text files</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">🖼️</span>
                <h3>PDF to Images</h3>
                <p>Convert PDF pages to high-quality JPG images with adjustable quality settings</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">🔄</span>
                <h3>Merge PDFs</h3>
                <p>Combine multiple PDF documents into one seamless file with preserved quality</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">📄</span>
                <h3>Images to PDF</h3>
                <p>Transform your JPG images into professional PDF documents</p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">✂️</span>
                <h3>Split PDF</h3>
                <p>Divide large PDF files into individual pages or custom ranges</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <span class="feature-icon">⚡</span>
                <h3>Fast Processing</h3>
                <p>Lightning-fast operations with real-time progress indicators</p>
            </div>
            """, unsafe_allow_html=True)

        # How to use section
        st.markdown("---")
        st.markdown("## 🚀 How to Get Started")

        steps_col1, steps_col2, steps_col3, steps_col4 = st.columns(4)

        with steps_col1:
            st.markdown("""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; margin-bottom: 1rem;">1️⃣</div>
                <h4>Select Operation</h4>
                <p>Choose from the sidebar what you want to do</p>
            </div>
            """, unsafe_allow_html=True)

        with steps_col2:
            st.markdown("""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; margin-bottom: 1rem;">2️⃣</div>
                <h4>Upload Files</h4>
                <p>Select your PDF or image files</p>
            </div>
            """, unsafe_allow_html=True)

        with steps_col3:
            st.markdown("""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; margin-bottom: 1rem;">3️⃣</div>
                <h4>Configure</h4>
                <p>Adjust settings as needed</p>
            </div>
            """, unsafe_allow_html=True)

        with steps_col4:
            st.markdown("""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; margin-bottom: 1rem;">4️⃣</div>
                <h4>Download</h4>
                <p>Get your processed files</p>
            </div>
            """, unsafe_allow_html=True)

    def get_download_link(self, file_path, file_name, link_text):
        """Generate a styled download link for files"""
        with open(file_path, "rb") as f:
            data = f.read()
        b64 = base64.b64encode(data).decode()
        href = f'<a class="download-btn" href="data:file/octet-stream;base64,{b64}" download="{file_name}">{link_text}</a>'
        return href

    def extract_text(self):
        st.markdown("## 📖 Extract Text from PDF")
        st.markdown("Convert your PDF documents into editable text format")

        with st.container():
            st.markdown('<div class="operation-card">', unsafe_allow_html=True)

            uploaded_file = st.file_uploader("📤 Choose a PDF file", type="pdf", key="extract")

            if uploaded_file is not None:
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.markdown("### 📊 File Info")
                    st.info(f"**File:** {uploaded_file.name}")
                    st.info(f"**Size:** {uploaded_file.size / 1024:.2f} KB")

                    st.markdown("### ⚙️ Options")
                    include_page_numbers = st.checkbox("Include page numbers", value=True, key="page_nums")
                    extract_all = st.button("🚀 Extract Text", use_container_width=True)

                with col2:
                    if extract_all:
                        try:
                            with st.spinner("🔍 Extracting text from PDF..."):
                                # Create a temporary file
                                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                                    tmp_file.write(uploaded_file.getvalue())
                                    tmp_path = tmp_file.name

                                # Extract text using pdfplumber
                                full_text = ""
                                with pdfplumber.open(tmp_path) as pdf:
                                    for page_num, page in enumerate(pdf.pages, 1):
                                        text = page.extract_text()
                                        if text:
                                            if include_page_numbers:
                                                full_text += f"--- Page {page_num} ---\n"
                                            full_text += text + "\n\n"

                                # Clean up temporary file
                                os.unlink(tmp_path)

                                if full_text.strip():
                                    st.markdown("### 📝 Extracted Text")
                                    st.text_area("Text Content", full_text, height=300, label_visibility="collapsed")

                                    # Download option
                                    output_filename = f"extracted_text_{Path(uploaded_file.name).stem}.txt"
                                    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                                        f.write(full_text)
                                        temp_txt_path = f.name

                                    st.markdown("---")
                                    st.markdown("### 📥 Download")
                                    st.markdown(
                                        self.get_download_link(temp_txt_path, output_filename, "💾 Download Text File"),
                                        unsafe_allow_html=True
                                    )

                                    # Clean up
                                    os.unlink(temp_txt_path)
                                else:
                                    st.warning("❌ No text could be extracted from this PDF.")

                        except Exception as e:
                            st.error(f"🚨 Error extracting text: {str(e)}")

            st.markdown('</div>', unsafe_allow_html=True)

    def merge_pdfs(self):
        st.markdown("## 🔄 Merge PDF Files")
        st.markdown("Combine multiple PDF documents into one unified file")

        with st.container():
            st.markdown('<div class="operation-card">', unsafe_allow_html=True)

            uploaded_files = st.file_uploader(
                "📤 Choose PDF files to merge",
                type="pdf",
                accept_multiple_files=True,
                key="merge"
            )

            if uploaded_files:
                st.markdown("### 📋 Selected Files")
                for i, file in enumerate(uploaded_files):
                    st.markdown(f'<div class="uploadedFile">📄 {i + 1}. {file.name} ({file.size / 1024:.2f} KB)</div>',
                                unsafe_allow_html=True)

                if len(uploaded_files) > 1:
                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### ⚙️ Settings")
                        output_filename = st.text_input("Output filename", "merged_document.pdf", key="merge_output")

                    with col2:
                        st.markdown("### 🚀 Action")
                        merge_button = st.button("🔄 Merge PDFs", use_container_width=True)

                    if merge_button:
                        try:
                            with st.spinner("🔄 Merging your PDFs..."):
                                merger = PdfMerger()

                                # Create temporary files and merge
                                temp_files = []
                                for uploaded_file in uploaded_files:
                                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
                                    temp_file.write(uploaded_file.getvalue())
                                    temp_file.close()
                                    temp_files.append(temp_file.name)
                                    merger.append(temp_file.name)

                                # Write merged PDF
                                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as merged_file:
                                    merger.write(merged_file.name)
                                    merger.close()

                                    # Success message and download
                                    st.markdown('<div class="success-message">✅ PDFs merged successfully!</div>',
                                                unsafe_allow_html=True)
                                    st.markdown("### 📥 Download Merged File")
                                    st.markdown(
                                        self.get_download_link(merged_file.name, output_filename,
                                                               "💾 Download Merged PDF"),
                                        unsafe_allow_html=True
                                    )

                                # Clean up temporary files
                                for temp_file in temp_files:
                                    os.unlink(temp_file)
                                os.unlink(merged_file.name)

                        except Exception as e:
                            st.error(f"🚨 Error merging PDFs: {str(e)}")
                else:
                    st.warning("⚠️ Please upload at least 2 PDF files to merge.")

            st.markdown('</div>', unsafe_allow_html=True)

    def split_pdf(self):
        st.markdown("## ✂️ Split PDF File")
        st.markdown("Divide your PDF into individual pages or custom ranges")

        with st.container():
            st.markdown('<div class="operation-card">', unsafe_allow_html=True)

            uploaded_file = st.file_uploader("📤 Choose a PDF file to split", type="pdf", key="split")

            if uploaded_file is not None:
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name

                    # Get PDF info
                    with open(tmp_path, 'rb') as file:
                        reader = PdfReader(file)
                        total_pages = len(reader.pages)

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### 📊 Document Info")
                        st.success(f"**Total pages:** {total_pages}")
                        st.success(f"**File name:** {uploaded_file.name}")

                    with col2:
                        st.markdown("### ⚙️ Split Options")
                        split_all = st.button("🔄 Split All Pages", use_container_width=True)
                        custom_range = st.checkbox("Split custom page range")

                        if custom_range:
                            col_range1, col_range2 = st.columns(2)
                            with col_range1:
                                start_page = st.number_input("Start page", min_value=1, max_value=total_pages, value=1)
                            with col_range2:
                                end_page = st.number_input("End page", min_value=1, max_value=total_pages,
                                                           value=total_pages)
                            split_range = st.button("🎯 Split Range", use_container_width=True)
                        else:
                            split_range = False

                    if split_all or split_range:
                        with st.spinner("✂️ Splitting PDF pages..."):
                            pages_to_split = range(total_pages) if split_all else range(start_page - 1, end_page)

                            st.markdown("### 📥 Download Individual Pages")
                            for page_num in pages_to_split:
                                writer = PdfWriter()
                                writer.add_page(reader.pages[page_num])

                                output_filename = f"{Path(uploaded_file.name).stem}_page_{page_num + 1}.pdf"

                                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as output_file:
                                    writer.write(output_file.name)

                                    col_dl1, col_dl2 = st.columns([3, 1])
                                    with col_dl1:
                                        st.markdown(f"**Page {page_num + 1}**")
                                    with col_dl2:
                                        st.markdown(
                                            self.get_download_link(output_file.name, output_filename, "📥 Download"),
                                            unsafe_allow_html=True
                                        )

                                # Clean up temporary file
                                os.unlink(output_file.name)

                    # Clean up original temp file
                    os.unlink(tmp_path)

                except Exception as e:
                    st.error(f"🚨 Error splitting PDF: {str(e)}")

            st.markdown('</div>', unsafe_allow_html=True)

    def pdf_to_jpg(self):
        st.markdown("## 🖼️ Convert PDF to JPG")
        st.markdown("Transform PDF pages into high-quality JPG images")

        with st.container():
            st.markdown('<div class="operation-card">', unsafe_allow_html=True)

            uploaded_file = st.file_uploader("📤 Choose a PDF file", type="pdf", key="pdf2jpg")

            if uploaded_file is not None:
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### ⚙️ Conversion Settings")
                    quality = st.slider("🖼️ JPG Quality", min_value=50, max_value=100, value=95)
                    dpi = st.slider("📏 Resolution (DPI)", min_value=72, max_value=300, value=150)
                    convert_all = st.button("🔄 Convert to JPG", use_container_width=True)

                with col2:
                    st.markdown("### 📊 File Information")
                    st.info(f"**File:** {uploaded_file.name}")
                    st.info(f"**Size:** {uploaded_file.size / 1024:.2f} KB")

                if convert_all:
                    try:
                        with st.spinner("🎨 Converting PDF to JPG images..."):
                            # Create temporary file
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                                tmp_file.write(uploaded_file.getvalue())
                                tmp_path = tmp_file.name

                            # Convert each page to JPG
                            with pdfplumber.open(tmp_path) as pdf:
                                total_pages = len(pdf.pages)
                                st.markdown(f"### 📄 Converting {total_pages} pages...")

                                progress_bar = st.progress(0)

                                for page_num, page in enumerate(pdf.pages, 1):
                                    image = page.to_image(resolution=dpi)
                                    pil_image = image.original

                                    if pil_image.mode != 'RGB':
                                        pil_image = pil_image.convert('RGB')

                                    # Save as temporary JPG
                                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as jpg_file:
                                        pil_image.save(jpg_file.name, 'JPEG', quality=quality)

                                        output_filename = f"{Path(uploaded_file.name).stem}_page_{page_num}.jpg"

                                        col_img1, col_img2 = st.columns([3, 1])
                                        with col_img1:
                                            st.image(jpg_file.name, caption=f"Page {page_num}", use_column_width=True)
                                        with col_img2:
                                            st.markdown(
                                                self.get_download_link(jpg_file.name, output_filename, "📥 Download"),
                                                unsafe_allow_html=True
                                            )

                                    # Clean up temporary JPG file
                                    os.unlink(jpg_file.name)
                                    progress_bar.progress(page_num / total_pages)

                            # Clean up temporary PDF file
                            os.unlink(tmp_path)

                            st.markdown('<div class="success-message">✅ Conversion completed successfully!</div>',
                                        unsafe_allow_html=True)

                    except Exception as e:
                        st.error(f"🚨 Error converting PDF to JPG: {str(e)}")

            st.markdown('</div>', unsafe_allow_html=True)

    def jpg_to_pdf(self):
        st.markdown("## 📄 Convert JPG to PDF")
        st.markdown("Create PDF documents from your JPG images")

        with st.container():
            st.markdown('<div class="operation-card">', unsafe_allow_html=True)

            uploaded_files = st.file_uploader(
                "📤 Choose JPG images",
                type=["jpg", "jpeg"],
                accept_multiple_files=True,
                key="jpg2pdf"
            )

            if uploaded_files:
                st.markdown("### 🖼️ Image Preview")
                cols = st.columns(4)
                for i, file in enumerate(uploaded_files):
                    with cols[i % 4]:
                        st.image(file, use_column_width=True)
                        st.caption(f"{file.name}")

                if uploaded_files:
                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### ⚙️ PDF Settings")
                        output_filename = st.text_input("Output PDF filename", "converted_images.pdf", key="jpg_output")
                        page_size = st.selectbox("Page Size", ["A4", "Letter", "Legal", "A3"])

                    with col2:
                        st.markdown("### 🚀 Action")
                        convert_button = st.button("📄 Convert to PDF", use_container_width=True)

                    if convert_button:
                        try:
                            with st.spinner("📄 Creating PDF from images..."):
                                images = []
                                temp_files = []

                                # Process each image
                                for uploaded_file in uploaded_files:
                                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
                                        tmp_file.write(uploaded_file.getvalue())
                                        temp_files.append(tmp_file.name)

                                    image = Image.open(tmp_file.name)
                                    if image.mode != 'RGB':
                                        image = image.convert('RGB')

                                    # Resize based on page size
                                    if page_size == "A4":
                                        new_size = (2480, 3508)  # A4 at 300 DPI
                                    elif page_size == "Letter":
                                        new_size = (2550, 3300)  # Letter at 300 DPI
                                    elif page_size == "Legal":
                                        new_size = (2550, 4200)  # Legal at 300 DPI
                                    else:  # A3
                                        new_size = (3508, 4960)  # A3 at 300 DPI

                                    image = image.resize(new_size, Image.Resampling.LANCZOS)
                                    images.append(image)

                                # Save as PDF
                                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as pdf_file:
                                    if images:
                                        images[0].save(
                                            pdf_file.name,
                                            "PDF",
                                            resolution=100.0,
                                            save_all=True,
                                            append_images=images[1:]
                                        )

                                        st.markdown(
                                            '<div class="success-message">✅ Conversion completed successfully!</div>',
                                            unsafe_allow_html=True)
                                        st.markdown("### 📥 Download PDF")
                                        st.markdown(
                                            self.get_download_link(pdf_file.name, output_filename,
                                                                   "💾 Download PDF Document"),
                                            unsafe_allow_html=True
                                        )

                                # Clean up temporary files
                                for temp_file in temp_files:
                                    os.unlink(temp_file)
                                os.unlink(pdf_file.name)

                        except Exception as e:
                            st.error(f"🚨 Error converting JPG to PDF: {str(e)}")

            st.markdown('</div>', unsafe_allow_html=True)


def main():
    # Check if required packages are installed
    try:
        import PyPDF2
        import pdfplumber
        from PIL import Image
    except ImportError as e:
        st.error(f"🚨 Missing required packages: {str(e)}")
        st.info("💡 Please install required packages using:")
        st.code("pip install PyPDF2 pdfplumber Pillow", language="bash")
        return

    # Initialize and run the app
    app = PDFManagementTool()


if __name__ == "__main__":
    main()