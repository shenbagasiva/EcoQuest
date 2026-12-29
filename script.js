
// ========================================
// ECOQUEST - AI WASTE CLASSIFICATION
// Webcam + Upload + Confidence Analysis
// + XP + Scan History
// ========================================

function startJourney() {
    window.location.href = "dashboard.html";
}

const MODEL_URL = "./my_model/model.json";
const METADATA_URL = "./my_model/metadata.json";

const ECOQUEST_STORAGE_KEY = "ecoquestProgress";

let model = null;
let selectedImage = null;
let cameraStream = null;

// ========================================
// PROGRESS STORAGE
// ========================================

function getEcoQuestData() {
    try {
        return JSON.parse(
            localStorage.getItem(ECOQUEST_STORAGE_KEY)
        ) || {
            xp: 0,
            totalScans: 0,
            history: [],
            activeDays: []
        };
    } catch (error) {
        console.error("Progress loading error:", error);

        return {
            xp: 0,
            totalScans: 0,
            history: [],
            activeDays: []
        };
    }
}

function saveEcoQuestData(data) {
    localStorage.setItem(
        ECOQUEST_STORAGE_KEY,
        JSON.stringify(data)
    );
}

function recordSuccessfulScan(category, confidence) {

    const data = getEcoQuestData();

    const today = new Date().toLocaleDateString("en-CA");

    data.xp += 10;
    data.totalScans += 1;

    data.history.unshift({
        category: category,
        confidence: Number((confidence * 100).toFixed(2)),
        date: today,
        timestamp: Date.now()
    });

    data.history = data.history.slice(0, 100);

    if (!data.activeDays.includes(today)) {
        data.activeDays.push(today);
    }

    saveEcoQuestData(data);

    console.log("========== ECOQUEST PROGRESS ==========");
    console.log("XP:", data.xp);
    console.log("Total scans:", data.totalScans);
    console.log("Today's scans:", getTodayScans(data));
    console.log("=======================================");
}

function getTodayScans(data = getEcoQuestData()) {

    const today = new Date().toLocaleDateString("en-CA");

    return data.history.filter(
        scan => scan.date === today
    ).length;
}

// ========================================
// HTML ELEMENTS
// ========================================

const cameraFeed = document.getElementById("cameraFeed");
const cameraCanvas = document.getElementById("cameraCanvas");

const startCameraButton = document.getElementById("startCameraButton");
const captureButton = document.getElementById("captureButton");
const stopCameraButton = document.getElementById("stopCameraButton");

const uploadInput = document.getElementById("uploadInput");
const analyzeButton = document.getElementById("analyzeButton");

// ========================================
// LOAD AI MODEL
// ========================================

async function loadAIModel() {

    if (model) return model;

    if (typeof tmImage === "undefined") {
        throw new Error("TensorFlow libraries are not loaded.");
    }

    model = await tmImage.load(MODEL_URL, METADATA_URL);

    console.log("EcoQuest AI model loaded successfully!");

    return model;
}

// ========================================
// START CAMERA
// REAR CAMERA PREFERRED
// ========================================

if (startCameraButton) {

    startCameraButton.addEventListener("click", async function () {

        try {

            if (!navigator.mediaDevices ||
                !navigator.mediaDevices.getUserMedia) {
                throw new Error("Camera access unavailable.");
            }

            // Prefer the mobile phone's rear camera.
            cameraStream = await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: {
                        ideal: "environment"
                    }
                },
                audio: false
            });

            cameraFeed.srcObject = cameraStream;
            cameraFeed.style.display = "block";

            document.getElementById("imagePreview").style.display = "none";

            await cameraFeed.play();

            startCameraButton.hidden = true;
            captureButton.hidden = false;
            stopCameraButton.hidden = false;

            selectedImage = null;
            analyzeButton.disabled = true;

            document.getElementById("result").style.display = "none";

        } catch (error) {

            console.error("Camera error:", error);

            alert("Unable to open camera. Please allow camera permission.");

        }

    });

}

// ========================================
// CAPTURE PHOTO
// ========================================

if (captureButton) {

    captureButton.addEventListener("click", function () {

        if (!cameraStream) return;

        cameraCanvas.width = cameraFeed.videoWidth;
        cameraCanvas.height = cameraFeed.videoHeight;

        const context = cameraCanvas.getContext("2d");

        context.drawImage(
            cameraFeed,
            0,
            0,
            cameraCanvas.width,
            cameraCanvas.height
        );

        const preview = document.getElementById("imagePreview");

        preview.src = cameraCanvas.toDataURL("image/jpeg");
        preview.style.display = "block";

        selectedImage = preview;

        document.getElementById("cameraBox").classList.add("has-image");

        analyzeButton.disabled = false;

        document.getElementById("result").style.display = "none";

        stopCamera();

    });

}

// ========================================
// STOP CAMERA
// ========================================

function stopCamera() {

    if (cameraStream) {

        cameraStream.getTracks().forEach(track => track.stop());

        cameraStream = null;

    }

    if (cameraFeed) {
        cameraFeed.srcObject = null;
        cameraFeed.style.display = "none";
    }

    if (startCameraButton) startCameraButton.hidden = false;
    if (captureButton) captureButton.hidden = true;
    if (stopCameraButton) stopCameraButton.hidden = true;

}

if (stopCameraButton) {
    stopCameraButton.addEventListener("click", stopCamera);
}

// ========================================
// IMAGE UPLOAD
// ========================================

if (uploadInput) {

    uploadInput.addEventListener("change", function (event) {

        const file = event.target.files[0];

        if (!file) return;

        if (!file.type.startsWith("image/")) {
            alert("Please select a valid image.");
            return;
        }

        stopCamera();

        selectedImage = file;

        const reader = new FileReader();

        reader.onload = function (e) {

            const preview = document.getElementById("imagePreview");

            preview.src = e.target.result;
            preview.style.display = "block";

            document.getElementById("cameraBox").classList.add("has-image");

            analyzeButton.disabled = false;

            document.getElementById("result").style.display = "none";

        };

        reader.readAsDataURL(file);

    });

}

// ========================================
// CLASSIFICATION RULES
// ========================================

function getWasteCategory(className) {

    const name = className.toLowerCase().replace(/[\s_-]/g, "");

    if (name.includes("hazardous") ||
        name.includes("battery")) {

        return {
            category: "🔴 Hazardous",
            bin: "🔴 Special Battery / Hazardous Waste Collection"
        };

    }

    if (name.includes("wet") ||
        name.includes("biodegradable")) {

        return {
            category: "🟢 Wet / Biodegradable",
            bin: "🟢 Green Bin"
        };

    }

    if (name.includes("dry") ||
        name.includes("recyclable")) {

        return {
            category: "🔵 Dry / Recyclable",
            bin: "🔵 Blue Bin"
        };

    }

    if (name.includes("ewaste")) {

        return {
            category: "🟣 E-Waste",
            bin: "🟣 E-Waste Collection"
        };

    }

    return null;

}

// ========================================
// AI PREDICTION
// ========================================

async function analyzeWaste() {

    if (!selectedImage) {

        alert("Please capture or upload an image first.");

        return;

    }

    const loading = document.getElementById("loading");
    const result = document.getElementById("result");

    loading.style.display = "block";
    result.style.display = "none";

    analyzeButton.disabled = true;

    try {

        const aiModel = await loadAIModel();

        const predictions = await aiModel.predict(
            document.getElementById("imagePreview")
        );

        predictions.sort(
            (a, b) => b.probability - a.probability
        );

        const best = predictions[0];

        const confidence = best.probability;

        console.log("========== ECOQUEST AI RESULTS ==========");

        predictions.forEach(item => {

            console.log(
                item.className + ": " +
                (item.probability * 100).toFixed(2) + "%"
            );

        });

        console.log("========================================");

        const waste = getWasteCategory(best.className);

        if (!waste) {
            throw new Error("Unknown AI category: " + best.className);
        }

        document.getElementById("wasteName").textContent =
            best.className;

        document.getElementById("wasteCategory").textContent =
            waste.category;

        document.getElementById("wasteBin").textContent =
            waste.bin;

        if (confidence < 0.50) {

            document.getElementById("wasteName").textContent =
                "Uncertain Prediction";

            document.getElementById("wasteCategory").textContent =
                "Please try another clear image.";

            document.getElementById("wasteBin").textContent =
                "Manual verification recommended.";

        } else {

            // Award 10 XP for a confident prediction.
            recordSuccessfulScan(
                waste.category,
                confidence
            );

        }

        result.style.display = "block";

        console.log(
            "Top prediction confidence:",
            (confidence * 100).toFixed(2) + "%"
        );

    } catch (error) {

        console.error("AI analysis error:", error);

        alert("AI analysis failed. Check your model files and try again.");

    } finally {

        loading.style.display = "none";

        analyzeButton.disabled = false;

    }

}

// ========================================
// CLEANUP
// ========================================

window.addEventListener("pagehide", stopCamera);
