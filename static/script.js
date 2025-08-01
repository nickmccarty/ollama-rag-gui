document.getElementById("uploadForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const fileInput = document.getElementById("pdfInput");
    const file = fileInput.files[0];

    const chunksDiv = document.getElementById("chunks");
    const imagesDiv = document.getElementById("images");

    // Clear previous content
    chunksDiv.innerHTML = "";
    imagesDiv.innerHTML = "";

    if (!file) {
        chunksDiv.innerHTML = "<div id='error'>Please select a PDF file.</div>";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json();
            chunksDiv.innerHTML = `<div id='error'>${error.error}</div>`;
            return;
        }

        const data = await response.json();

        // Render images
        if (data.images && data.images.length > 0) {
            data.images.forEach((imgName) => {
                const img = document.createElement("img");
                img.src = "/uploads/" + encodeURIComponent(imgName);
                img.alt = "Extracted image";
                imagesDiv.appendChild(img);
            });
        } else {
            imagesDiv.innerHTML = "<p>No images found in the document.</p>";
        }

        // Render text chunks
        if (!data.chunks || data.chunks.length === 0) {
            chunksDiv.innerHTML = "<div>No text found in your document.</div>";
            return;
        }

        data.chunks.forEach((text, i) => {
            const div = document.createElement("div");
            div.className = "chunk";
            div.textContent = `Chunk ${i + 1}:\n` + text;
            chunksDiv.appendChild(div);
        });
    } catch (err) {
        chunksDiv.innerHTML = `<div id='error'>Upload failed: ${err}</div>`;
    }
});

// Toggle the visibility of text chunks container when the building blocks icon is clicked
document.getElementById("icon-blocks").addEventListener("click", () => {
    const chunksContainer = document.getElementById("chunks-container");
    chunksContainer.classList.toggle("hidden");
});
