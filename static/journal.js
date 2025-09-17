// Function to handle form submission and save the journal entry
document.getElementById("journal-form").addEventListener("submit", async (event) => {
    event.preventDefault(); // Prevent default form submission

    const entry = document.getElementById("journal-entry").value;
    const mood = document.getElementById("mood").value;

    // Send data to the backend
    const response = await fetch("/save_entry", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ entry, mood }), // Send entry and mood in the request body
    });

    const result = await response.json();

    if (result.success) {
        alert("Journal entry saved successfully!");
        document.getElementById("journal-form").reset(); // Clear the form
        fetchEntries(); // Refresh the entries displayed on the page
    } else {
        alert("Error saving entry: " + result.message);
    }
});

// Function to fetch and display all journal entries
async function fetchEntries() {
    const response = await fetch("/get_entries");
    const entries = await response.json();

    const entriesDiv = document.getElementById("entries");
    entriesDiv.innerHTML = ""; // Clear existing entries

    if (entries.length === 0) {
        // If no entries are available, display a message
        entriesDiv.innerHTML = '<p id="no-entries-message">No entries yet. Start journaling to see your reflections here!</p>';
    } else {
        // Loop through the entries and display each one
        entries.forEach(entry => {
            const entryDiv = document.createElement("div");
            entryDiv.classList.add("entry");

            entryDiv.innerHTML = `
                <div>
                    <p><strong>Entry:</strong> ${entry[1]}</p>
                    <p><strong>Mood:</strong> ${entry[2]}</p>
                    <p><strong>Date:</strong> ${new Date(entry[3]).toLocaleString()}</p>
                </div>
                <hr>
            `;

            entriesDiv.appendChild(entryDiv);
        });
    }
}

// Fetch entries when the page loads
fetchEntries();
