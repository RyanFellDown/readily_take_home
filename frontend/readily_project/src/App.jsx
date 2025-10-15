import React, { useState } from "react";

export default function App() {
  const [file, setFile] = useState(null);
  const [responseText, setResponseText] = useState("");

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      alert("Please select a PDF file first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/policyAnalysis", {
        method: "POST",
        body: formData,
      });

      // Try parsing JSON, but fall back to raw text if needed
      const text = await res.text();
      setResponseText(text);
    } catch (err) {
      setResponseText("Error: " + err.message);
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>PDF Upload</h2>
      <form onSubmit={handleUpload}>
        <input
          type="file"
          accept="application/pdf"
          onChange={(e) => setFile(e.target.files[0])}
        />
        <button type="submit">Upload</button>
      </form>

      <h3>Response:</h3>
      <pre
        style={{
          background: "#f2f2f2",
          padding: "10px",
          whiteSpace: "pre-wrap",
          wordWrap: "break-word",
            color: "black"
        }}
      >
        {responseText}
      </pre>
    </div>
  );
}