async function getPatientSummary() {

    const patientId = document.getElementById("patientId").value;
    const result = document.getElementById("result");

    if (!patientId) {
        result.innerHTML = `
            <div class="error">
                Please enter a patient ID.
            </div>
        `;
        return;
    }

    result.innerHTML = `
        <div class="loading">
            Generating AI summary...
        </div>
    `;

    try {

        const response = await fetch(
            `http://127.0.0.1:8000/patients/${patientId}/ai-summary`
        );

        if (!response.ok) {
            throw new Error("Patient not found or server error.");
        }

        const data = await response.json();

        displayPatientSummary(data);

    } catch (error) {

        result.innerHTML = `
            <div class="error">
                ${error.message}
            </div>
        `;

    }
}


function displayPatientSummary(data) {

    const result = document.getElementById("result");

    const summary = data.ai_summary;

    result.innerHTML = `

        <div class="patient-header">
            <h2>${data.patient_name}</h2>
            <p>Patient ID: ${data.patient_id}</p>
        </div>


        <div class="summary-card">

            <h3>Patient Overview</h3>

            <p>
                ${summary.patient_overview || "No overview available."}
            </p>

        </div>


        <div class="summary-card">

            <h3>Medical History</h3>

            <ul>
                ${createList(summary.medical_history)}
            </ul>

        </div>


        <div class="summary-card">

            <h3>Current Problems</h3>

            <ul>
                ${createList(summary.current_problems)}
            </ul>

        </div>


        <div class="summary-card">

            <h3>Tests & Reports</h3>

            <ul>
                ${createList(summary.tests_and_reports)}
            </ul>

        </div>


        <div class="summary-card">

            <h3>Medications</h3>

            <ul>
                ${createList(summary.medications)}
            </ul>

        </div>


        <div class="summary-card">

            <h3>Follow-up</h3>

            <ul>
                ${createList(summary.follow_up)}
            </ul>

        </div>


        <div class="ai-card">

            <h3>AI Recommended Process</h3>

            <ul>
                ${createList(summary.recommended_process)}
            </ul>

        </div>

    `;
}


function createList(items) {

    if (!items || items.length === 0) {
        return "<li>No information available</li>";
    }

    return items
        .map(item => `<li>${item}</li>`)
        .join("");
}