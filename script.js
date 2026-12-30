const gifts = {
  romashka: ["assets/romashka.png", "Romashka guli buketi"],
  chipta: ["assets/chipta.png", "Turkiyaga avia chipta"],
  iphone: ["assets/iphone.png", "Yangi iPhone"],
  uzuk: ["assets/uzuk.png", "Oltin olmos uzuk"]
};

const greetings = [
  "Happy New Year 2027!",
  "May your year be full of magic and joy",
  "Wishing you health, happiness and success",
  "May all your dreams come true",
  "Keep shining, my friend!"
];

const canvas = document.querySelector("#fireworks");
const ctx = canvas.getContext("2d");
const dialog = document.querySelector("#gift-dialog");
const giftImage = document.querySelector("#gift-image");
const giftTitle = document.querySelector("#gift-title");
const scene = document.querySelector("#scene");
let particles = [];
let greetingIndex = 0;

function resize() {
  const scale = window.devicePixelRatio || 1;
  canvas.width = innerWidth * scale;
  canvas.height = innerHeight * scale;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
}

function burst(x = Math.random() * innerWidth, y = 100 + Math.random() * innerHeight * .42) {
  const colors = ["#ffd782", "#ff7585", "#87dfff", "#ff9ed8", "#8fffb2"];
  const color = colors[Math.floor(Math.random() * colors.length)];
  for (let i = 0; i < 90; i++) {
    const angle = Math.random() * Math.PI * 2;
    const speed = 1.5 + Math.random() * 5;
    particles.push({
      x, y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: 1,
      color
    });
  }
}

function animate() {
  ctx.clearRect(0, 0, innerWidth, innerHeight);
  ctx.globalCompositeOperation = "lighter";

  particles = particles.filter(particle => particle.life > 0);
  particles.forEach(particle => {
    particle.x += particle.vx;
    particle.y += particle.vy;
    particle.vy += 0.035;
    particle.vx *= 0.992;
    particle.life -= 0.012;
    ctx.globalAlpha = particle.life;
    ctx.fillStyle = particle.color;
    ctx.beginPath();
    ctx.arc(particle.x, particle.y, 1.8, 0, Math.PI * 2);
    ctx.fill();
  });

  ctx.globalAlpha = 1;
  ctx.globalCompositeOperation = "source-over";
  requestAnimationFrame(animate);
}

document.querySelectorAll(".gift").forEach(button => {
  button.addEventListener("click", () => {
    const [src, title] = gifts[button.dataset.gift];
    giftImage.src = src;
    giftTitle.textContent = title;
    dialog.showModal();
  });
});

document.querySelector("#close-dialog").addEventListener("click", () => dialog.close());

scene.addEventListener("pointerdown", event => {
  burst(event.clientX, event.clientY);
});

setInterval(() => {
  greetingIndex = (greetingIndex + 1) % greetings.length;
  const greeting = document.querySelector("#greeting");
  greeting.animate(
    [{ opacity: 0, transform: "translateX(-50%) translateY(12px)" }, { opacity: 1, transform: "translateX(-50%) translateY(0)" }],
    { duration: 700 }
  );
  greeting.textContent = greetings[greetingIndex];
}, 5000);

addEventListener("resize", resize);
resize();
animate();

requestAnimationFrame(() => {
  requestAnimationFrame(() => scene.classList.add("is-ready"));
});

setTimeout(() => {
  burst(innerWidth * .5, innerHeight * .35);
  setInterval(() => burst(), 2400);
}, 3200);
