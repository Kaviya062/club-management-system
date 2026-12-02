
// =====================================
// 1. SAMPLE STUDENT INFORMATION
// =====================================
let currentStudent = null;


async function displayStudentProfile(rollNumber) {

    try {

        const response = await fetch(
            `/api/student/${encodeURIComponent(rollNumber)}`
        );

        if (!response.ok) {
            alert("Student details not found!");
            return;
        }

        const student = await response.json();

        currentStudent = {
            rollNo: student.roll_no,
            name: student.name,
            degree: student.degree,
            branch: student.branch,
            section: student.section
        };

        document.getElementById("studentName").textContent = student.name;
        document.getElementById("rollNo").textContent = student.roll_no;
        document.getElementById("degree").textContent = student.degree;
        document.getElementById("branch").textContent = student.branch;
        document.getElementById("section").textContent = student.section;

        document.getElementById("studentProfile").hidden = false;

        displayMyRequests();
        displayMyEventRegistrations();

        document.getElementById("studentProfile").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {

        console.error("Error fetching student:", error);
        alert("Unable to retrieve student details.");

    }
}

// =====================================
// 2. SAMPLE CLUB INFORMATION
// =====================================

const clubs = [
    {
        id: 1,
        name: "Coding Club",
        icon: "💻",
        description: "Learn programming, solve problems and build exciting software projects.",
        members: 45,
        capacity: 50
    },

    {
        id: 2,
        name: "Robotics Club",
        icon: "🤖",
        description: "Explore robotics, automation and innovative hardware projects.",
        members: 30,
        capacity: 30
    },

    {
        id: 3,
        name: "Photography Club",
        icon: "📸",
        description: "Discover photography, editing and creative visual storytelling.",
        members: 25,
        capacity: 40
    },

    {
        id: 4,
        name: "Music Club",
        icon: "🎵",
        description: "Bring your musical talents together through performances and events.",
        members: 38,
        capacity: 50
    },

    {
        id: 5,
        name: "Dance Club",
        icon: "💃",
        description: "Express yourself through dance, choreography and performances.",
        members: 35,
        capacity: 35
    },

    {
        id: 6,
        name: "Literary Club",
        icon: "📚",
        description: "Explore writing, reading, debates and creative expression.",
        members: 20,
        capacity: 35
    }
];


// =====================================
// 3. DISPLAY CLUBS
// =====================================



    
async function displayClubs() {

    const container = document.getElementById("clubContainer");

    try {
        const response = await fetch("/api/clubs");

        const clubs = await response.json();

        container.innerHTML = "";

        clubs.forEach(club => {

            const vacancies = club.total_capacity - club.current_members;

            container.innerHTML += `
                <div class="col-md-4 mb-4">
                    <div class="card h-100 shadow">
                        <div class="card-body">
                            <h4>${club.club_name}</h4>

                            <p>${club.description}</p>

                            <p>
                                Members: ${club.current_members}
                            </p>

                            <p>
                                Vacancies: ${vacancies}
                            </p>

                            <button
                                class="btn btn-primary join-btn"
                                data-club-id="${club.club_id}"
                                ${vacancies <= 0 ? "disabled" : ""}>
                                Join
                            </button>
                        </div>
                    </div>
                </div>
            `;

        });

    } catch (error) {
        console.error("Error loading clubs:", error);
        container.innerHTML = "<p>Unable to load clubs.</p>";
    }
}




// =====================================
// 4. JOIN CLUB FUNCTIONALITY
// =====================================


document.getElementById("clubContainer")
    .addEventListener("click", function(event) {

        const button = event.target.closest(".join-btn");

        if (!button || button.disabled) {
            return;
        }

        const clubId = button.dataset.clubId;

        joinClub(clubId);

    });




// =====================================
// 5. BARCODE SCANNER
// =====================================

const startButton = document.getElementById("startScanBtn");
const stopButton = document.getElementById("stopScanBtn");

const videoElement = document.getElementById("video");

const scannerMessage = document.getElementById("scanner-message");

const barcodeResult = document.getElementById("barcodeResult");

const scannedRollNo = document.getElementById("scannedRollNo");

let codeReader = null;
let scannerControls = null;


// START CAMERA

async function startScanner() {

    try {

        if (!window.ZXingBrowser) {
            throw new Error("ZXing library could not be loaded.");
        }

        startButton.disabled = true;

        scannerMessage.textContent = "Starting camera...";

        barcodeResult.hidden = true;

        // Create barcode reader
        if (!ZXingBrowser.BrowserMultiFormatOneDReader) {
    throw new Error("1D barcode reader is unavailable. Check the ZXing library.");
}

codeReader = new ZXingBrowser.BrowserMultiFormatReader();
        // Start camera and continuously scan
        const controls = await codeReader.decodeFromVideoDevice(
            undefined,
            videoElement,

            (result, error, controls) => {

                if (result) {

                    // Extract barcode value
                    const rollNumber = result.getText().trim();

                    // Display scanned roll number
                    scannedRollNo.textContent = rollNumber;

                    barcodeResult.hidden = false;

                    scannerMessage.textContent =
                        "Barcode scanned successfully!";
                    displayStudentProfile(rollNumber);
                    // Stop scanning after successful detection
                    controls.stop();

                    scannerControls = null;

                    startButton.disabled = false;
                    stopButton.disabled = true;

                    console.log("Scanned value:", rollNumber);

                }

            }
        );

        scannerControls = controls;

        stopButton.disabled = false;

        startButton.disabled = true;

        scannerMessage.textContent =
            "Camera active. Position your barcode in front of it.";

    }

    catch (error) {

        console.error(error);

        scannerMessage.textContent =
            "Unable to access camera: " + error.message;

        startButton.disabled = false;
        stopButton.disabled = true;

    }

}


// STOP CAMERA

function stopScanner() {

    if (scannerControls) {

        scannerControls.stop();

        scannerControls = null;

    }

    // Stop any remaining camera tracks
    if (videoElement.srcObject) {

        videoElement.srcObject
            .getTracks()
            .forEach(track => track.stop());

        videoElement.srcObject = null;

    }

    scannerMessage.textContent = "Camera stopped.";

    startButton.disabled = false;
    stopButton.disabled = true;

}


// BUTTON EVENTS

startButton.addEventListener("click", startScanner);

stopButton.addEventListener("click", stopScanner);


// =====================================
// 6. INITIALIZE WEBSITE
// =====================================

displayClubs();


async function joinClub(clubId) {

    if (!currentStudent) {
        alert("Please scan your college ID card first.");
        return;
    }

    try {
        const response = await fetch("/api/join", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                roll_no: currentStudent.rollNo,
                club_id: clubId
            })
        });

        const result = await response.json();

        alert(result.message);

        if (response.ok) {
            displayMyRequests();
        }

    } catch (error) {
        console.error("Error submitting request:", error);
        alert("Unable to submit your request.");
    }
}


// DISPLAY STUDENT'S CLUB REQUESTS


async function displayMyRequests() {

    const container = document.getElementById("myRequestContainer");

    if (!currentStudent) {
        return;
    }

    try {
        const response = await fetch(
            `/api/student-requests/${encodeURIComponent(currentStudent.rollNo)}`
        );

        const requests = await response.json();

        container.innerHTML = "";

        if (requests.length === 0) {
            container.innerHTML = `
                <tr>
                    <td colspan="2">You haven't requested to join any clubs yet.</td>
                </tr>
            `;
            return;
        }

        requests.forEach(request => {

            container.innerHTML += `
                <tr>
                    <td>${request.club_name}</td>
                    <td>${request.status}</td>
                </tr>
            `;

        });

    } catch (error) {
        console.error("Error loading student requests:", error);

        container.innerHTML = `
            <tr>
                <td colspan="2">Unable to load your requests.</td>
            </tr>
        `;
    }
}

// DISPLAY EVENTS ON STUDENT DASHBOARD


async function displayStudentEvents() {

    const container = document.getElementById("studentEventContainer");

    if (!container) return;

    try {

        const response = await fetch("/api/events");
        const events = await response.json();

        container.innerHTML = "";

        if (events.length === 0) {
            container.innerHTML = `
                <p>No upcoming events have been published yet.</p>
            `;
            return;
        }

        events.forEach(event => {

            container.innerHTML += `
                <div class="col-md-6 col-lg-4">
                    <div class="card shadow-sm p-3 h-100">
                        <h5>${event.event_name}</h5>
                        <p><strong>Club:</strong> ${event.club_name || "Club unavailable"}</p>
                        <p><strong>Date:</strong> ${event.event_date}</p>
                        <p>${event.description || ""}</p>

                        <button class="btn btn-primary"
                            onclick="registerForEvent(${event.event_id})">
                            Register
                        </button>
                    </div>
                </div>
            `;

        });

    } catch (error) {

        console.error("Error loading student events:", error);

        container.innerHTML = `
            <p>Unable to load upcoming events.</p>
        `;

    }
}

displayStudentEvents();

// STUDENT EVENT REGISTRATION

async function registerForEvent(eventId) {

    if (!currentStudent) {
        alert("Please scan your ID card first!");
        return;
    }

    try {

        const response = await fetch("/api/register-event", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                roll_no: currentStudent.rollNo,
                event_id: eventId
            })
        });

        const result = await response.json();

        alert(result.message);

        if (response.ok) {
            displayMyEventRegistrations();
        }

    } catch (error) {

        console.error("Event registration error:", error);
        alert("Unable to register for the event.");

    }
}

// DISPLAY MY EVENT REGISTRATIONS

async function displayMyEventRegistrations() {

    const container = document.getElementById(
        "myEventRegistrationContainer"
    );

    if (!container || !currentStudent) return;

    try {

        const response = await fetch(
            `/api/student-event-registrations/${encodeURIComponent(currentStudent.rollNo)}`
        );

        const registrations = await response.json();

        container.innerHTML = "";

        if (registrations.length === 0) {
            container.innerHTML = `
                <tr>
                    <td colspan="2">You haven't registered for any events yet.</td>
                </tr>
            `;
            return;
        }

        registrations.forEach(registration => {

            container.innerHTML += `
                <tr>
                    <td>${registration.event_name}</td>
                    <td>Registered</td>
                </tr>
            `;

        });

    } catch (error) {

        console.error("Error loading event registrations:", error);

        container.innerHTML = `
            <tr>
                <td colspan="2">Unable to load registrations.</td>
            </tr>
        `;

    }
}
