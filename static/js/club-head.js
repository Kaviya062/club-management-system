


// DISPLAY JOINING REQUESTS



async function displayRequests() {

    const container = document.getElementById("requestContainer");

    if (!container) return;

    try {

        const response = await fetch("/api/requests");

        if (!response.ok) {
            throw new Error("Unable to load requests");
        }

const requests = await response.json();

        container.innerHTML = "";

        // Update Pending Requests count
        const pendingRequests = document.getElementById("pendingRequests");

        if (pendingRequests) {
            const pendingCount = requests.filter(
                request => request.status === "Pending"
            ).length;

            pendingRequests.textContent = pendingCount;
        }

        if (requests.length === 0) {
            container.innerHTML = `
                <tr>
                    <td colspan="5">No joining requests yet.</td>
                </tr>
            `;
            return;
        }

        requests.forEach(request => {

            let actionButtons = "";

            if (request.status === "Pending") {

                actionButtons = `
                    <button class="btn btn-success btn-sm"
                        onclick="updateRequest(${request.request_id}, 'Accepted')">
                        Accept
                    </button>

                    <button class="btn btn-danger btn-sm"
                        onclick="updateRequest(${request.request_id}, 'Declined')">
                        Decline
                    </button>
                `;

            } else if (request.status === "Accepted") {

                actionButtons = `
                    <span class="badge bg-success">Accepted ✓</span>
                `;

            } else if (request.status === "Declined") {

                actionButtons = `
                    <span class="badge bg-danger">Declined</span>
                `;
            }

            container.innerHTML += `
                <tr>
                    <td>${request.student_name || "Name unavailable"}</td>
                    <td>${request.roll_no}</td>
                    <td>${request.club_name || "Club unavailable"}</td>
                    <td>${request.status}</td>
                    <td>${actionButtons}</td>
                </tr>
            `;

        });

    } catch (error) {

        console.error("Error loading requests:", error);

    }
}


async function displayEvents() {

    const container = document.getElementById("eventContainer");

    if (!container) return;

    try {

        const response = await fetch("/api/events");

        if (!response.ok) {
            throw new Error("Unable to load events");
        }

const events = await response.json();

        container.innerHTML = "";

        if (events.length === 0) {
            container.innerHTML = "<p>No events published yet.</p>";
        }

        events.forEach(event => {

            container.innerHTML += `
                <div class="col-md-6">
                    <div class="card shadow-sm p-3">
                        <h5>${event.event_name}</h5>
                        <p><strong>Club:</strong> ${event.club_name || "Club unavailable"}</p>
                        <p><strong>Date:</strong> ${event.event_date}</p>
                        <p>${event.description || ""}</p>
                    </div>
                </div>
            `;

        });

        const totalEvents = document.getElementById("totalEvents");

        if (totalEvents) {
            totalEvents.textContent = events.length;
        }

    } catch (error) {

        console.error("Error loading events:", error);
        container.innerHTML = "<p>Unable to load events.</p>";

    }
}



// ACCEPT OR DECLINE REQUEST




async function updateRequest(requestId, status) {

    try {

        const response = await fetch(`/api/update-request/${requestId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                status: status
            })
        });

        const result = await response.json();

        if (!response.ok) {
            alert(result.message || "Unable to update request.");
            return;
        }

        alert(result.message);
        await displayRequests();

       
    } catch (error) {

        console.error("Error updating request:", error);
        alert("Unable to update request.");

    }
}

// DISPLAY REQUESTS WHEN PAGE LOADS

displayRequests();

// CLUB EVENTS




const eventForm = document.getElementById("eventForm");


if (eventForm) {

    eventForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const eventName = document.getElementById("eventName").value;
        const eventDate = document.getElementById("eventDate").value;
        const eventDescription = document.getElementById("eventDescription").value;
        const eventClub = document.getElementById("eventClub").value;

        try {

            const response = await fetch("/api/events", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    event_name: eventName,
                    event_date: eventDate,
                    description: eventDescription,
                    club_id: eventClub
                })
            });

            const result = await response.json();

            if (!response.ok) {
                alert(result.message || "Unable to publish event.");
                return;
            }

            alert(result.message);
            eventForm.reset();
            displayEvents();

        } catch (error) {
            console.error("Error adding event:", error);
            alert("Unable to add event.");
        }

    });

}




// DISPLAY PUBLISHED EVENTS



// LOAD EVENTS WHEN DASHBOARD OPENS

displayEvents();
// DISPLAY EVENT REGISTRATIONS

async function displayEventRegistrations() {

    const container =
        document.getElementById("eventRegistrationContainer");

    if (!container) return;

    try {

        const response = await fetch("/api/event-registrations");

        if (!response.ok) {
            throw new Error("Unable to load event registrations");
        }

const registrations = await response.json();

        container.innerHTML = "";

        if (registrations.length === 0) {
            container.innerHTML = `
                <tr>
                    <td colspan="3">No students have registered yet.</td>
                </tr>
            `;
            return;
        }

        registrations.forEach(registration => {

            container.innerHTML += `
                <tr>
                    <td>${registration.name}</td>
                    <td>${registration.roll_no}</td>
                    <td>${registration.event_name}</td>
                </tr>
            `;

        });

    } catch (error) {

        console.error("Error loading event registrations:", error);

        container.innerHTML = `
            <tr>
                <td colspan="3">Unable to load registrations.</td>
            </tr>
        `;

    }
}


window.addEventListener("load", function() {
    displayEventRegistrations();
});
async function displayClubStatistics() {

    try {

        const response = await fetch("/api/club-statistics");
        if (!response.ok) {
            throw new Error("Unable to fetch club statistics");
        }

        const statistics = await response.json();

        const totalMembers = document.getElementById("totalMembers");

        if (totalMembers) {
            totalMembers.textContent = statistics.total_members;
        }

    } catch (error) {

        console.error("Error loading club statistics:", error);

    }
}
displayClubStatistics();
