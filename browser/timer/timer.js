let remaining = 600;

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