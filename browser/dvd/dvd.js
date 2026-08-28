// Get random image
const logo = document.getElementById("logo");
const randomImage = images[Math.floor(Math.random() * images.length)];
logo.innerHTML = `<img src="${randomImage}">`;

// Don't let the image start outside of the screen
const buffer = 200;
let x = buffer + Math.random() * (window.innerWidth - logo.offsetWidth - buffer * 2);
let y = buffer + Math.random() * (window.innerHeight - logo.offsetHeight - buffer * 2);

// Randomise the start direction
const speed = Math.random() + 1 * 2;
let dx = speed * (Math.random() < 0.5 ? -1 : 1);
let dy = speed * (Math.random() < 0.5 ? -1 : 1);

// Move the damb thing
function animate() {
    // Bump the position by the speed
    x += dx;
    y += dy;

    // Bounce it off the walls
    if (x <= 0 || x >= window.innerWidth - logo.offsetWidth) {
        dx *= -1;
    }

    if (y <= 0 || y >= window.innerHeight - logo.offsetHeight) {
        dy *= -1;
    }

    // Change its position
    logo.style.left = `${x}px`;
    logo.style.top = `${y}px`;

    // Draw it
    requestAnimationFrame(animate);
}

// Draw it for realsies
animate();