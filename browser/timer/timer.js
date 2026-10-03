const params = new URLSearchParams(window.location.search);
let seconds = parseInt(params.get("duration"), 10);
let remaining = Number.isFinite(seconds) && seconds > 0 ? seconds : 600; // Default is 10 mins

const timer = document.getElementById("timer");

function update() {
    let minutes = Math.floor(remaining / 60);
    let seconds = remaining % 60;

    timer.textContent =
    `${minutes.toString().padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;

    if (remaining > 0)
        remaining--;
}

update();

setInterval(update, 1000);