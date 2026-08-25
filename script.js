// Start Journey
function startJourney() {
    window.location.href = "dashboard.html";
}


let selectedImage = null;

const cameraInput = document.getElementById("cameraInput");
const uploadInput = document.getElementById("uploadInput");


// Camera image selected
if (cameraInput) {
    cameraInput.addEventListener("change", handleImage);
}


// Upload image selected
if (uploadInput) {
    uploadInput.addEventListener("change", handleImage);
}


// Handle selected image
function handleImage(event) {

    const file = event.target.files[0];

    if (!file) {
        return;
    }

    selectedImage = file;

    const reader = new FileReader();

    reader.onload = function (e) {

        const preview = document.getElementById("imagePreview");

        preview.src = e.target.result;
        preview.style.display = "block";

        document.getElementById("cameraBox").classList.add("has-image");

        document.getElementById("analyzeButton").disabled = false;

        document.getElementById("result").style.display = "none";
    };

    reader.readAsDataURL(file);
}


// Analyze waste
function analyzeWaste() {

    if (!selectedImage) {
        alert("Please scan or upload a waste image first.");
        return;
    }

    const loading = document.getElementById("loading");
    const result = document.getElementById("result");

    loading.style.display = "block";
    result.style.display = "none";


    // Temporary demo result
    // We will replace this with REAL AI next.
    setTimeout(function () {

        loading.style.display = "none";

        document.getElementById("wasteName").textContent =
            "Plastic Waste";

        document.getElementById("wasteCategory").textContent =
            "🔵 Dry / Recyclable";

        document.getElementById("wasteBin").textContent =
            "🔵 Blue Bin";

        result.style.display = "block";

    }, 1500);
}