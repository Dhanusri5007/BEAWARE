
let selectedType = "image";

const mediaFile = document.getElementById("mediaFile");
const fileName = document.getElementById("fileName");
const result = document.getElementById("result");
const analyseBtn = document.getElementById("analyseBtn");

const imageBtn = document.getElementById("imageBtn");
const videoBtn = document.getElementById("videoBtn");

const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const videoPreview = document.getElementById("videoPreview");
const uploadText = document.getElementById("uploadText");

let previewURL = null;

// Select image or video mode
function selectType(type) {
    selectedType = type;

    mediaFile.value = "";

    imageBtn.classList.toggle("active", type === "image");
    videoBtn.classList.toggle("active", type === "video");

    mediaFile.accept = type === "image" ? "image/*" : "video/*";

    uploadText.textContent = type === "image"
        ? "Choose an image from your device"
        : "Choose a video from your device";

    fileName.textContent = type === "image"
        ? "Supported formats: JPG, PNG, JPEG"
        : "Supported formats: MP4 and other browser-supported videos";

    clearPreview();

    result.innerHTML = `
        <div class="result-placeholder">
            <span>◈</span>
            <p>Your detection results will appear here.</p>
        </div>
    `;
}

// Remove old preview
function clearPreview() {
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    previewContainer.hidden = true;
    imagePreview.hidden = true;
    videoPreview.hidden = true;

    imagePreview.removeAttribute("src");
    videoPreview.removeAttribute("src");
    videoPreview.load();
}

// Show uploaded media preview
mediaFile.addEventListener("change", function () {
    const file = mediaFile.files[0];

    clearPreview();

    if (!file) return;

    const isValid = selectedType === "image"
        ? file.type.startsWith("image/")
        : file.type.startsWith("video/");

    if (!isValid) {
        alert("Please select a valid " + selectedType + " file.");
        mediaFile.value = "";
        return;
    }

    previewURL = URL.createObjectURL(file);

    fileName.textContent = "Selected: " + file.name;

    previewContainer.hidden = false;

    if (selectedType === "image") {
        imagePreview.src = previewURL;
        imagePreview.hidden = false;
    } else {
        videoPreview.src = previewURL;
        videoPreview.hidden = false;
    }

    result.innerHTML = `
        <div class="result-placeholder">
            <span>✓</span>
            <p>Media uploaded successfully! Ready for AI analysis.</p>
        </div>
    `;
});

// Display confidence bars
function showResult(data, isVideo) {
    const prediction = String(data.prediction || "").toUpperCase();

    const isReal = prediction === "REAL";

    let realConfidence;
    let fakeConfidence;

    if (isVideo) {
        realConfidence = Number(data.real_confidence);
        fakeConfidence = Number(data.fake_confidence);
    } else {
        const confidence = Number(data.confidence);

        if (!Number.isFinite(confidence) ||
            confidence < 0 || confidence > 100) {
            throw new Error("Invalid confidence value received.");
        }

        realConfidence = isReal ? confidence : 100 - confidence;
        fakeConfidence = isReal ? 100 - confidence : confidence;
    }

    if (
        !["REAL", "FAKE"].includes(prediction) ||
        !Number.isFinite(realConfidence) ||
        !Number.isFinite(fakeConfidence) ||
        realConfidence < 0 ||
        fakeConfidence < 0 ||
        realConfidence > 100 ||
        fakeConfidence > 100
    ) {
        throw new Error("Invalid detection result received.");
    }

    const resultClass = isReal ? "real" : "fake";

    result.innerHTML = `
        <h3>✦ Detection Complete</h3>

        <p>Your media has been analysed by the BEAWARE AI model.</p>

        <div class="prediction ${resultClass}">
            Prediction: ${prediction}
        </div>

        <div class="score-row">
            <div class="score-label">
                <span>REAL confidence</span>
                <strong>${realConfidence.toFixed(2)}%</strong>
            </div>

            <div class="score-track">
                <div class="score-fill real-fill"
                     style="width: ${realConfidence}%">
                </div>
            </div>
        </div>

        <div class="score-row">
            <div class="score-label">
                <span>FAKE confidence</span>
                <strong>${fakeConfidence.toFixed(2)}%</strong>
            </div>

            <div class="score-track">
                <div class="score-fill fake-fill"
                     style="width: ${fakeConfidence}%">
                </div>
            </div>
        </div>

        ${isVideo ? `
            <p>Frames analysed: <strong>${Number(data.frames_analysed)}</strong></p>
        ` : ""}

        <p class="result-note">
            AI confidence scores are estimates, not proof of authenticity.
            Always verify important media independently.
        </p>
    `;
}

// Analyse uploaded image or video
analyseBtn.addEventListener("click", async function () {

    const file = mediaFile.files[0];

    if (!file) {
        alert("Please upload an image or video first!");
        return;
    }

    const isValid = selectedType === "image"
        ? file.type.startsWith("image/")
        : file.type.startsWith("video/");

    if (!isValid) {
        alert("Please select a valid " + selectedType + " file.");
        return;
    }

    const isVideo = selectedType === "video";

    const endpoint = isVideo ? "/analyse-video" : "/analyse";

    const formData = new FormData();
    formData.append("media", file);

    analyseBtn.disabled = true;
    analyseBtn.textContent = "AI is analysing...";

    result.innerHTML = `
        <div class="result-placeholder">
            <span>✦</span>
            <p>BEAWARE AI is analysing your ${selectedType}...</p>
            <p>Please wait. This may take some time.</p>
        </div>
    `;

    try {
        const response = await fetch(endpoint, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed.");
        }

        showResult(data, isVideo);

    } catch (error) {
        result.innerHTML = `
            <h3>Analysis Error</h3>
            <p>${error.message}</p>
            <p class="result-note">
                Please check your connection and try again.
            </p>
        `;
    } finally {
        analyseBtn.disabled = false;
        analyseBtn.innerHTML = "<span>✦</span> Analyse Media";
    }
});
