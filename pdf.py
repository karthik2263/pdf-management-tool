import streamlit as st
import os
import tempfile
from pathlib import Path
import base64
from io import BytesIO
import traceback

# Set page configuration first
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
    .main-header {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }

    .feature-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    }

    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: 600;
    }

    .download-btn {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 25px;
        text-decoration: none;
        font-weight: 600;
        display: inline-block;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)


def install_packages():
    """Install required packages if not available"""
    try:
        # Try to import pypdf (newer version of PyPDF2)
        import pypdf
        return True
    except ImportError:
        st.error("Required packages not installed. Please install them using:")
        st.code("pip install pypdf pdfplumber Pillow", language="bash")
        return False


def get_download_link(file_path, file_name, link_text):
    """Generate a download link for files"""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        b64 = base64.b64encode(data).decode()
        href = f'<a class="download-btn" href="data:file/octet-stream;base64,{b64}" download="{file_name}">{link_text}</a>'
        return href
    except Exception as e:
        st.error(f"Error creating download link: {str(e)}")
        return ""


class PDFManagementTool:
    def __init__(self):
        local_css()
        if not install_packages():
            st.stop()
        self.setup_ui()

    def setup_ui(self):
        st.markdown('<h1 class="main-header">📄 PDF Management Tool</h1>', unsafe_allow_html=True)
        st.markdown(
            '<p style="text-align: center; font-size: 1.2rem; color: #666;">An all-in-one solution for all your PDF needs</p>',
            unsafe_allow_html=True)

        # Sidebar navigation
        with st.sidebar:
            st.title("🚀 Navigation")
            operation = st.radio(
                "Choose Operation:",
                ["🏠 Dashboard", "📖 Extract Text", "🔄 Merge PDFs", "✂️ Split PDF", "🖼️ PDF to JPG", "📄 JPG to PDF"]
            )

            st.markdown("---")
            st.info("💡 **Tip:** Upload your files and follow the instructions for each operation.")

        # Route to appropriate function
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
        st.header("🎯 Welcome to Your PDF Workspace!")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="feature-card">
                <h3>📖 Text Extraction</h3>
                <p>Extract text from PDF files with precision</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <h3>🖼️ PDF to Images</h3>
                <p>Convert PDF pages to high-quality JPG images</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="feature-card">
                <h3>🔄 Merge PDFs</h3>
                <p>Combine multiple PDF documents into one</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <h3>📄 Images to PDF</h3>
                <p>Transform JPG images into PDF documents</p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="feature-card">
                <h3>✂️ Split PDF</h3>
                <p>Divide large PDF files into individual pages</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <h3>⚡ Fast Processing</h3>
                <p>Quick operations with real-time progress</p>
            </div>
            """, unsafe_allow_html=True)

    def extract_text(self):
        st.header("📖 Extract Text from PDF")

        uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", key="extract")

        if uploaded_file is not None:
            try:
                import pdfplumber

                if st.button("Extract Text", key="extract_btn"):
                    with st.spinner("Extracting text..."):
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_path = tmp_file.name

                        full_text = ""
                        with pdfplumber.open(tmp_path) as pdf:
                            for page_num, page in enumerate(pdf.pages, 1):
                                text = page.extract_text()
                                if text:
                                    full_text += f"--- Page {page_num} ---\n{text}\n\n"

                        os.unlink(tmp_path)

                        if full_text.strip():
                            st.text_area("Extracted Text", full_text, height=300)

                            # Download option
                            output_filename = f"extracted_text_{Path(uploaded_file.name).stem}.txt"
                            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                                f.write(full_text)
                                temp_txt_path = f.name

                            st.markdown(
                                get_download_link(temp_txt_path, output_filename, "📥 Download Text File"),
                                unsafe_allow_html=True
                            )
                            os.unlink(temp_txt_path)
                        else:
                            st.warning("No text could be extracted from this PDF.")

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Make sure all required packages are installed: pip install pdfplumber")

    def merge_pdfs(self):
        st.header("🔄 Merge PDF Files")

        uploaded_files = st.file_uploader(
            "Choose PDF files to merge",
            type="pdf",
            accept_multiple_files=True,
            key="merge"
        )

        if uploaded_files and len(uploaded_files) > 1:
            try:
                import pypdf

                if st.button("Merge PDFs", key="merge_btn"):
                    with st.spinner("Merging PDFs..."):
                        merger = pypdf.PdfMerger()
                        temp_files = []

                        for uploaded_file in uploaded_files:
                            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
                            temp_file.write(uploaded_file.getvalue())
                            temp_file.close()
                            temp_files.append(temp_file.name)
                            merger.append(temp_file.name)

                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as merged_file:
                            merger.write(merged_file.name)
                            merger.close()

                            st.success("PDFs merged successfully!")
                            st.markdown(
                                get_download_link(merged_file.name, "merged_document.pdf", "📥 Download Merged PDF"),
                                unsafe_allow_html=True
                            )

                        # Cleanup
                        for temp_file in temp_files:
                            os.unlink(temp_file)
                        os.unlink(merged_file.name)

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Make sure pypdf is installed: pip install pypdf")
        elif uploaded_files:
            st.warning("Please upload at least 2 PDF files to merge.")

    def split_pdf(self):
        st.header("✂️ Split PDF File")

        uploaded_file = st.file_uploader("Choose a PDF file to split", type="pdf", key="split")

        if uploaded_file is not None:
            try:
                import pypdf

                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_path = tmp_file.name

                with open(tmp_path, 'rb') as file:
                    reader = pypdf.PdfReader(file)
                    total_pages = len(reader.pages)

                st.write(f"Total pages: {total_pages}")

                if st.button("Split All Pages", key="split_btn"):
                    with st.spinner("Splitting PDF..."):
                        for page_num in range(total_pages):
                            writer = pypdf.PdfWriter()
                            writer.add_page(reader.pages[page_num])

                            output_filename = f"{Path(uploaded_file.name).stem}_page_{page_num + 1}.pdf"

                            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as output_file:
                                writer.write(output_file.name)

                                st.markdown(
                                    get_download_link(output_file.name, output_filename,
                                                      f"📥 Download Page {page_num + 1}"),
                                    unsafe_allow_html=True
                                )

                            os.unlink(output_file.name)

                os.unlink(tmp_path)

            except Exception as e:
                st.error(f"Error: {str(e)}")

    def pdf_to_jpg(self):
        st.header("🖼️ Convert PDF to JPG")

        uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", key="pdf2jpg")

        if uploaded_file is not None:
            try:
                import pdfplumber
                from PIL import Image

                if st.button("Convert to JPG", key="pdf2jpg_btn"):
                    with st.spinner("Converting PDF to JPG..."):
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_path = tmp_file.name

                        with pdfplumber.open(tmp_path) as pdf:
                            for page_num, page in enumerate(pdf.pages, 1):
                                image = page.to_image()
                                pil_image = image.original

                                if pil_image.mode != 'RGB':
                                    pil_image = pil_image.convert('RGB')

                                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as jpg_file:
                                    pil_image.save(jpg_file.name, 'JPEG', quality=95)

                                    output_filename = f"{Path(uploaded_file.name).stem}_page_{page_num}.jpg"

                                    st.markdown(
                                        get_download_link(jpg_file.name, output_filename,
                                                          f"📥 Download Page {page_num}"),
                                        unsafe_allow_html=True
                                    )

                                os.unlink(jpg_file.name)

                        os.unlink(tmp_path)
                        st.success("Conversion completed!")

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Make sure pdfplumber and Pillow are installed: pip install pdfplumber Pillow")

    def jpg_to_pdf(self):
        st.header("📄 Convert JPG to PDF")

        uploaded_files = st.file_uploader(
            "Choose JPG images",
            type=["jpg", "jpeg"],
            accept_multiple_files=True,
            key="jpg2pdf"
        )

        if uploaded_files:
            try:
                from PIL import Image

                # Show image previews
                cols = st.columns(4)
                for i, file in enumerate(uploaded_files):
                    with cols[i % 4]:
                        st.image(file, use_column_width=True)
                        st.caption(f"{file.name}")

                if st.button("Convert to PDF", key="jpg2pdf_btn"):
                    with st.spinner("Converting images to PDF..."):
                        images = []
                        temp_files = []

                        for uploaded_file in uploaded_files:
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
                                tmp_file.write(uploaded_file.getvalue())
                                temp_files.append(tmp_file.name)

                            image = Image.open(tmp_file.name)
                            if image.mode != 'RGB':
                                image = image.convert('RGB')
                            images.append(image)

                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as pdf_file:
                            if images:
                                images[0].save(
                                    pdf_file.name,
                                    "PDF",
                                    save_all=True,
                                    append_images=images[1:]
                                )

                                st.success("Conversion completed!")
                                st.markdown(
                                    get_download_link(pdf_file.name, "converted_images.pdf", "📥 Download PDF"),
                                    unsafe_allow_html=True
                                )

                        # Cleanup
                        for temp_file in temp_files:
                            os.unlink(temp_file)
                        os.unlink(pdf_file.name)

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Make sure Pillow is installed: pip install Pillow")


def main():
    try:
        app = PDFManagementTool()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Please make sure all required packages are installed:")
        st.code("pip install pypdf pdfplumber Pillow", language="bash")


if __name__ == "__main__":
    main()