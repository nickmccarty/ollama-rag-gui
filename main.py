import os
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
import fitz  # PyMuPDF

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Serve frontend static assets and uploaded images
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_FOLDER), name="uploads")

def extract_images(pdf_path: str):
    """Extract images from PDF and save into uploads folder."""
    doc = fitz.open(pdf_path)
    image_files = []
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]

    for page_num, page in enumerate(doc, start=1):
        for img_index, img in enumerate(page.get_images(full=True), start=1):
            xref = img[0]
            base_image = doc.extract_image(xref)
            img_bytes = base_image["image"]
            ext = base_image["ext"]
            img_filename = f"{base_name}_page{page_num}_img{img_index}.{ext}"
            img_path = os.path.join(UPLOAD_FOLDER, img_filename)

            with open(img_path, "wb") as img_file:
                img_file.write(img_bytes)
            image_files.append(img_filename)

    return image_files

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        return JSONResponse(status_code=400, content={"error": "Only PDF files are allowed."})

    pdf_path = os.path.join(UPLOAD_FOLDER, file.filename)
    content = await file.read()
    with open(pdf_path, "wb") as f:
        f.write(content)

    images = extract_images(pdf_path)

    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=30, separator="\n")
    chunks = text_splitter.split_documents(documents)
    chunk_texts = [chunk.page_content for chunk in chunks]

    return {"chunks": chunk_texts, "images": images}
