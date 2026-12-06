async function loadAppointments() {

    const patientId = localStorage.getItem("patient_id");
    const token = localStorage.getItem("token");

    const response = await fetch(
        "/api/appointments/",
        {
            headers: {
                "Authorization": `Token ${token}`
            }
        }
    );

    if (!response.ok) {
        console.error("Failed to load appointments:", response.status);

        document.getElementById("appointmentsList").textContent =
            "Unable to load appointments. Please log in again.";

        return;
    }

    const appointments = await response.json();

    const patientAppointments = appointments.filter(
        appointment => appointment.patient === Number(patientId)
    );

    const appointmentsList = document.getElementById("appointmentsList");

    if (patientAppointments.length === 0) {

        appointmentsList.innerHTML = `
            <p>You have no appointments.</p>
        `;

        return;
    }

    appointmentsList.innerHTML = "";

    for (const appointment of patientAppointments) {

        const doctorResponse = await fetch(
            `/api/doctors/${appointment.doctor}/`
        );

        const doctor = await doctorResponse.json();

        const appointmentHTML = `
            <article class="card article-card">

                <div class="appointment-info">

                    <h3>${doctor.full_name}</h3>

                    <p>${doctor.specialty}</p>

                    <p>
                        Date: ${appointment.appointment_date}
                    </p>

                    <p>
                        Time: ${appointment.appointment_time}
                    </p>

                    <p>
                        Status: ${appointment.status}
                    </p>

                    <p>
                        Reason: ${appointment.reason}
                    </p>

                </div>

                <div class="appointment-actions">

                    <button
                        class="btn btn-primary"
                        onclick="showRescheduleForm(${appointment.id})">
                        Reschedule
                    </button>

                    <button
                        class="btn btn-danger"
                        onclick="cancelAppointment(${appointment.id})">
                        Cancel
                    </button>

                </div>

            </article>
        `;

        appointmentsList.innerHTML += appointmentHTML;
    }
}



loadAppointments();

async function cancelAppointment(appointmentId) {

    const token = localStorage.getItem("token");

    const response = await fetch(
        `/api/appointments/${appointmentId}/`,
        {
            method: "PATCH",

            headers: {
                "Authorization": `Token ${token}`,
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                status: "cancelled"
            })
        }
    );

    const data = await response.json();

    if (response.ok) {

        alert("Appointment cancelled successfully.");
        loadAppointments();

    } else {

        console.log(data);
        alert("Failed to cancel appointment.");
    }
}

async function rescheduleAppointment(appointmentId, newDate, newTime) {

    const token = localStorage.getItem("token");

    const response = await fetch(
        `/api/appointments/${appointmentId}/`,
        {
            method: "PATCH",

            headers: {
                "Authorization": `Token ${token}`,
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                appointment_date: newDate,
                appointment_time: newTime
            })
        }
    );

    const data = await response.json();

    if (response.ok) {

        alert("Appointment rescheduled successfully.");
        loadAppointments();

    } else {

        console.log(data);
        alert("Failed to reschedule appointment.");
    }
}