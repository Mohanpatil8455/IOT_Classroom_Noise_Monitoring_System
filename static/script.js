let chart = null;
let voiceState = "LOW";

// -------------------------
// VOICE ALERT
// -------------------------
function speakAlert(message) {
    window.speechSynthesis.cancel();
    let speech = new SpeechSynthesisUtterance(message);
    speech.rate = 1;
    speech.pitch = 1;
    speech.volume = 1;
    window.speechSynthesis.speak(speech);
}

// -------------------------
// INIT CHART
// -------------------------
window.onload = function () {
    const canvas = document.getElementById('chart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Noise Level (dB)',
                data: [],
                borderColor: '#38bdf8',
                backgroundColor: 'rgba(56,189,248,0.08)',
                borderWidth: 2,
                tension: 0.4,
                fill: true,
                pointRadius: 2,
                pointBackgroundColor: '#38bdf8'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            plugins: {
                legend: { labels: { color: '#64748b', font: { size: 11 } } }
            },
            scales: {
                x: {
                    ticks: { color: '#64748b', font: { size: 10 } },
                    grid: { color: 'rgba(255,255,255,0.04)' }
                },
                y: {
                    beginAtZero: true,
                    suggestedMax: 120,
                    ticks: { color: '#64748b', font: { size: 10 } },
                    grid: { color: 'rgba(255,255,255,0.04)' }
                }
            }
        }
    });
    // Load last 30 readings from DB
    fetch('/recent')
        .then(res => res.json())
        .then(data => {
            data.forEach(row => {
                chart.data.labels.push(row.time.split(' ')[1]);
                chart.data.datasets[0].data.push(row.db);
            });
            chart.update();
        });
};

// -------------------------
// UPDATE DASHBOARD
// -------------------------
function updateUI() {
    fetch('/data')
        .then(res => res.json())
        .then(data => {
            if (!chart) return;

            let sound = data.sound;
            let status = data.status;
            let percentage = data.percentage;

            let soundBox = document.getElementById("sound");
            let statusBox = document.getElementById("status");
            let percentBox = document.getElementById("percentage");
            let warningBox = document.getElementById("warning");
            let percentBar = document.getElementById("percentBar");

            if (soundBox) soundBox.innerText = sound.toFixed(1) + " dB";
            if (percentBox) percentBox.innerText = percentage.toFixed(1) + "%";

            // Percentage bar fill (max 200%)
            if (percentBar) {
                let fillWidth = Math.min((percentage / 200) * 100, 100);
                percentBar.style.width = fillWidth + '%';
            }

            if (statusBox) {
                statusBox.innerText = status;
                if (status === "QUIET") {
                    statusBox.style.color = "#22c55e";
                } else if (status === "MODERATE") {
                    statusBox.style.color = "#facc15";
                } else {
                    statusBox.style.color = "#ef4444";
                }
            }

            if (warningBox) {
                if (sound > 70) {
                    warningBox.innerText = "⚠ VERY HIGH NOISE!";
                    warningBox.style.color = "#ef4444";
                    if (voiceState !== "HIGH") {
                        speakAlert("Alert! Very high noise level detected.");
                        voiceState = "HIGH";
                    }
                } else if (sound > 45) {
                    warningBox.innerText = "⚠ High Noise Level!";
                    warningBox.style.color = "#facc15";
                    voiceState = "MEDIUM";
                } else {
                    warningBox.innerText = "Normal";
                    warningBox.style.color = "#22c55e";
                    voiceState = "LOW";
                }
            }

            // Update chart
            let time = new Date().toLocaleTimeString();
            chart.data.labels.push(time);
            chart.data.datasets[0].data.push(sound);
            if (chart.data.labels.length > 40) {
                chart.data.labels.shift();
                chart.data.datasets[0].data.shift();
            }
            chart.update();
        })
        .catch(err => console.log("Fetch error:", err));
}

setInterval(updateUI, 1000);