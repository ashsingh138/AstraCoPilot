async function upload() {
    const fileInput = document.getElementById("fileInput");
    if (!fileInput.files.length) {
        alert("Please select a PDF first!");
        return;
    }
    
    const file = fileInput.files[0];
    const formData = new FormData();
    formData.append("file", file); 

   
    const uploadBtn = document.querySelector(".upload-box button");
    uploadBtn.innerText = "⚙️ Processing Document...";
    uploadBtn.disabled = true;

    try {
        const response = await fetch("http://localhost:8000/upload", {
            method: "POST",
            body: formData
        });
        
        if (response.ok) {
            alert("✅ Document processed! Vector database is loaded locally.");
        } else {
            alert("❌ Error processing document.");
        }
    } catch (error) {
        console.error("Upload error:", error);
        alert("Failed to connect to backend. Is Uvicorn running?");
    } finally {
        uploadBtn.innerText = "Upload";
        uploadBtn.disabled = false;
    }
}

async function ask() {
    const query = document.getElementById("query").value;
    if (!query) return;

    const answerBox = document.getElementById("answer");
    const sourcesBox = document.getElementById("sources");
    const askBtn = document.querySelectorAll(".upload-box button")[1];

   
    answerBox.innerText = "🤖 Agent is thinking... (Executing multi-step reasoning)";
    sourcesBox.innerText = "";
    askBtn.disabled = true;

    try {
        
        const safeQuery = encodeURIComponent(query);
        const response = await fetch("http://localhost:8000/ask?query=" + safeQuery, {
            method: "POST"
        });

        const data = await response.json();
        
        
        answerBox.innerText = data.answer;
        
        
        if (data.sources && data.sources.length > 0) {
            sourcesBox.innerText = "Sources:\n" + data.sources.join("\n");
        }
    } catch (error) {
        console.error("Ask error:", error);
        answerBox.innerText = "❌ Error: Could not connect to the agent.";
    } finally {
        askBtn.disabled = false;
    }
}