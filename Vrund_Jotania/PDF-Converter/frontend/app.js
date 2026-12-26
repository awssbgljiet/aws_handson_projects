/**
 * Cloud PDF Document Converter - Frontend Application Logic
 * Pure Vanilla JavaScript (No dependencies, beginner-friendly)
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("fileInput");
  const fileDetails = document.getElementById("fileDetails");
  const textInput = document.getElementById("textInput");
  const filenameInput = document.getElementById("filenameInput");
  const charCount = document.getElementById("charCount");
  const convertBtn = document.getElementById("convertBtn");
  const btnSpinner = document.getElementById("btnSpinner");
  const btnText = document.getElementById("btnText");
  const alertBox = document.getElementById("alertBox");
  const alertIcon = document.getElementById("alertIcon");
  const alertMessage = document.getElementById("alertMessage");
  const resultCard = document.getElementById("resultCard");
  const resultMeta = document.getElementById("resultMeta");
  const downloadBtn = document.getElementById("downloadBtn");

  // Real-time character & word counter
  function updateCounts() {
    const text = textInput.value;
    const chars = text.length;
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    charCount.textContent = `${chars.toLocaleString()} characters \u2022 ${words.toLocaleString()} words`;
  }

  textInput.addEventListener("input", updateCounts);

  // Alert Box Helpers
  function showAlert(message, type = "error") {
    alertMessage.textContent = message;
    alertBox.className = `alert alert-${type}`;
    alertIcon.textContent = type === "error" ? "⚠️" : "ℹ️";
    alertBox.classList.remove("hidden");
  }

  function hideAlert() {
    alertBox.classList.add("hidden");
  }

  // Handle Text File Selection & Reading
  function handleFile(file) {
    if (!file) return;

    // Validate file type
    if (!file.name.endsWith(".txt") && file.type !== "text/plain") {
      showAlert("Please select a plain text (.txt) file.");
      return;
    }

    hideAlert();
    fileDetails.textContent = `Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;

    // Auto-fill filename without extension
    const baseName = file.name.replace(/\.[^/.]+$/, "");
    if (baseName) {
      filenameInput.value = baseName;
    }

    // Read file content
    const reader = new FileReader();
    reader.onload = (e) => {
      textInput.value = e.target.result;
      updateCounts();
      textInput.focus();
    };
    reader.onerror = () => {
      showAlert("Failed to read the selected file. Please try pasting the text instead.");
    };
    reader.readAsText(file);
  }

  // File input change
  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  });

  // Drag and drop events
  ["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.remove("dragover");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      fileInput.files = e.dataTransfer.files;
      handleFile(e.dataTransfer.files[0]);
    }
  });

  // Convert to PDF Action
  convertBtn.addEventListener("click", async () => {
    hideAlert();
    resultCard.classList.add("hidden");

    const text = textInput.value.trim();
    if (!text) {
      showAlert("Please enter some text or upload a .txt file before converting.");
      textInput.focus();
      return;
    }

    const apiEndpoint = (window.APP_CONFIG && window.APP_CONFIG.API_ENDPOINT) || "";
    if (!apiEndpoint) {
      showAlert("API Gateway endpoint is not configured. Please deploy the backend or specify the endpoint in config.js.");
      return;
    }

    const customFilename = (filenameInput.value || "converted_document").trim();

    // UI Loading State
    setLoadingState(true);

    try {
      const response = await fetch(apiEndpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          text: text,
          filename: customFilename
        })
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(data.error || `Server responded with status code ${response.status}`);
      }

      if (!data.downloadUrl) {
        throw new Error("No download link returned by the server.");
      }

      // Success Display
      resultMeta.textContent = `File: ${data.filename || customFilename + ".pdf"} (${data.sizeKb || "?"} KB) \u2022 Valid for 1 hour`;
      downloadBtn.href = data.downloadUrl;
      downloadBtn.setAttribute("download", data.filename || `${customFilename}.pdf`);
      resultCard.classList.remove("hidden");

      // Smooth scroll to result card
      resultCard.scrollIntoView({ behavior: "smooth", block: "nearest" });

    } catch (err) {
      console.error("Conversion error:", err);
      showAlert(`Conversion failed: ${err.message}`);
    } finally {
      setLoadingState(false);
    }
  });

  function setLoadingState(isLoading) {
    convertBtn.disabled = isLoading;
    if (isLoading) {
      btnSpinner.classList.remove("hidden");
      btnText.textContent = "Converting on AWS Lambda...";
    } else {
      btnSpinner.classList.add("hidden");
      btnText.textContent = "Convert to PDF";
    }
  }

  // Initialize word count on load
  updateCounts();
});

