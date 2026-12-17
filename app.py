import streamlit as st
import streamlit.components.v1 as components

# Configuração da página para ocupar toda a largura e eliminar barras desnecessárias
st.set_page_config(
    page_title="Snake Pro | Mouse & Touch",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilização limpa da interface Streamlit
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 1rem;
            max-width: 760px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .game-header {
            text-align: center;
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            margin-bottom: 0.5rem;
        }
        .game-header h1 {
            font-size: 1.8rem;
            font-weight: 800;
            margin: 0;
            background: linear-gradient(90deg, #10b981, #3b82f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .game-header p {
            color: #94a3b8;
            font-size: 0.9rem;
            margin-top: 0.25rem;
        }
    </style>
    <div class="game-header">
        <h1>🐍 Snake Arena</h1>
        <p>Mova o mouse ou toque na tela para guiar a cobrinha • Evite colidir com o próprio corpo</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Motor completo do jogo (HTML5 Canvas + CSS + JS) embutido no Streamlit
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
    * {
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
        touch-action: none;
    }
    body {
        margin: 0;
        padding: 0;
        background-color: transparent;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    #hud {
        width: 100%;
        max-width: 700px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #0f172a;
        color: #f8fafc;
        padding: 12px 20px;
        border-radius: 14px 14px 0 0;
        border: 1px solid #1e293b;
        border-bottom: none;
    }
    .hud-box {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 1.05rem;
        font-weight: 700;
    }
    .badge {
        background: #1e293b;
        padding: 4px 12px;
        border-radius: 8px;
        color: #38bdf8;
        font-variant-numeric: tabular-nums;
    }
    #canvas-wrapper {
        position: relative;
        width: 100%;
        max-width: 700px;
        aspect-ratio: 4 / 3;
        background: #0b1120;
        border: 1px solid #1e293b;
        border-radius: 0 0 14px 14px;
        overflow: hidden;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
    }
    #game-over-overlay {
        position: absolute;
        inset: 0;
        background: rgba(11, 17, 32, 0.88);
        backdrop-filter: blur(6px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #f8fafc;
        text-align: center;
        padding: 20px;
        animation: fadeIn 0.25s ease-out;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.97); }
        to { opacity: 1; transform: scale(1); }
    }
    #game-over-overlay h2 {
        font-size: 2.2rem;
        margin: 0 0 10px 0;
        color: #f43f5e;
        letter-spacing: 0.5px;
    }
    #final-score-text {
        font-size: 1.25rem;
        color: #cbd5e1;
        margin-bottom: 24px;
    }
    #final-score-value {
        color: #10b981;
        font-weight: 800;
        font-size: 1.6rem;
    }
    #restart-btn {
        background: linear-gradient(135deg, #10b981, #059669);
        color: #ffffff;
        border: none;
        padding: 14px 32px;
        font-size: 1.1rem;
        font-weight: 700;
        border-radius: 10px;
        cursor: pointer;
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    #restart-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.55);
    }
    #restart-btn:active {
        transform: translateY(0);
    }
</style>
</head>
<body>

<div id="hud">
    <div class="hud-box">
        <span>Placar:</span>
        <span id="score-display" class="badge">0</span>
    </div>
    <div class="hud-box">
        <span>Fruta:</span>
        <span id="fruit-display" class="badge">🍎</span>
    </div>
    <div class="hud-box">
        <span>Velocidade:</span>
        <span id="speed-display" class="badge">1.0x</span>
    </div>
</div>

<div id="canvas-wrapper">
    <canvas id="gameCanvas" width="700" height="525"></canvas>
    <div id="game-over-overlay">
        <h2>Fim de Jogo!</h2>
        <div id="final-score-text">
            Placar Final: <span id="final-score-value">0</span>
        </div>
        <button id="restart-btn" type="button">🔄 Reiniciar Jogo</button>
    </div>
</div>

<script>
(() => {
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");

    const scoreDisplay = document.getElementById("score-display");
    const fruitDisplay = document.getElementById("fruit-display");
    const speedDisplay = document.getElementById("speed-display");
    const overlay = document.getElementById("game-over-overlay");
    const finalScoreValue = document.getElementById("final-score-value");
    const restartBtn = document.getElementById("restart-btn");

    // Catálogo de frutas que alternam a cada captura
    const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍒", "🍍"];

    // Parâmetros de física e jogabilidade
    const INITIAL_SPEED = 2.1;       // Velocidade inicial bem suave
    const SPEED_INCREMENT = 0.16;    // Aumento gradual de velocidade por fruta
    const MAX_SPEED = 7.2;
    const SEGMENT_SPACING = 6;       // Distância em pixels entre os nós do corpo
    const INITIAL_SEGMENTS = 14;     // Tamanho inicial da cobra
    const GROWTH_PER_FRUIT = 6;      // Quantos segmentos cresce por fruta
    const HEAD_RADIUS = 10;
    const FRUIT_RADIUS = 15;

    let score = 0;
    let speed = INITIAL_SPEED;
    let angle = 0;
    let targetAngle = 0;
    let head = { x: canvas.width / 2, y: canvas.height / 2 };
    let path = [];
    let bodyLength = INITIAL_SEGMENTS;
    let fruit = { x: 0, y: 0, icon: FRUITS[0], pulse: 0 };
    let pointerActive = false;
    let pointerPos = { x: canvas.width / 2 + 100, y: canvas.height / 2 };
    let isGameOver = false;
    let animationFrameId = null;

    function spawnFruit() {
        const margin = 45;
        let nextIcon = FRUITS[Math.floor(Math.random() * FRUITS.length)];
        // Garante troca visual de fruta sempre que possível
        if (FRUITS.length > 1 && nextIcon === fruit.icon) {
            const idx = (FRUITS.indexOf(fruit.icon) + 1) % FRUITS.length;
            nextIcon = FRUITS[idx];
        }

        let valid = false;
        let fx = margin;
        let fy = margin;

        // Evita nascer exatamente em cima da cabeça da cobra
        for (let attempts = 0; attempts < 30 && !valid; attempts++) {
            fx = margin + Math.random() * (canvas.width - margin * 2);
            fy = margin + Math.random() * (canvas.height - margin * 2);
            const dist = Math.hypot(fx - head.x, fy - head.y);
            if (dist > 80) valid = true;
        }

        fruit = { x: fx, y: fy, icon: nextIcon, pulse: 0 };
        fruitDisplay.textContent = fruit.icon;
    }

    function updateHUD() {
        scoreDisplay.textContent = score;
        const speedMultiplier = (speed / INITIAL_SPEED).toFixed(1);
        speedDisplay.textContent = `${speedMultiplier}x`;
    }

    function resetGame() {
        score = 0;
        speed = INITIAL_SPEED;
        angle = 0;
        targetAngle = 0;
        head = { x: canvas.width / 2, y: canvas.height / 2 };
        bodyLength = INITIAL_SEGMENTS;
        isGameOver = false;
        pointerActive = false;

        // Preenche o histórico inicial do corpo alinhado à esquerda da cabeça
        path = [];
        const totalHistory = bodyLength * SEGMENT_SPACING + 20;
        for (let i = 0; i < totalHistory; i++) {
            path.push({ x: head.x - i, y: head.y });
        }

        overlay.style.display = "none";
        spawnFruit();
        updateHUD();

        if (animationFrameId) cancelAnimationFrame(animationFrameId);
        loop();
    }

    function triggerGameOver() {
        isGameOver = true;
        finalScoreValue.textContent = score;
        overlay.style.display = "flex";
    }

    // Conversão precisa de coordenadas de tela (mouse/touch) para resolução interna do Canvas
    function updatePointerFromEvent(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        pointerPos.x = (clientX - rect.left) * scaleX;
        pointerPos.y = (clientY - rect.top) * scaleY;
        pointerActive = true;
    }

    canvas.addEventListener("mousemove", (e) => {
        if (!isGameOver) updatePointerFromEvent(e.clientX, e.clientY);
    });

    canvas.addEventListener("touchstart", (e) => {
        if (!isGameOver && e.touches.length > 0) {
            e.preventDefault();
            updatePointerFromEvent(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    canvas.addEventListener("touchmove", (e) => {
        if (!isGameOver && e.touches.length > 0) {
            e.preventDefault();
            updatePointerFromEvent(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    restartBtn.addEventListener("click", resetGame);

    function normalizeAngle(a) {
        while (a > Math.PI) a -= Math.PI * 2;
        while (a < -Math.PI) a += Math.PI * 2;
        return a;
    }

    function update() {
        if (isGameOver) return;

        // Calcula direção em relação ao cursor do mouse ou dedo na tela
        if (pointerActive) {
            const dx = pointerPos.x - head.x;
            const dy = pointerPos.y - head.y;
            if (Math.hypot(dx, dy) > 8) {
                targetAngle = Math.atan2(dy, dx);
            }
        }

        // Rotação suave com limite de curvatura realista (evita giro instantâneo de 180° que causaria autocolisão acidental)
        const diff = normalizeAngle(targetAngle - angle);
        const turnSpeed = 0.085 + (speed * 0.008);
        if (Math.abs(diff) < turnSpeed) {
            angle = targetAngle;
        } else {
            angle += Math.sign(diff) * turnSpeed;
        }
        angle = normalizeAngle(angle);

        // Movimenta a cabeça
        let nextX = head.x + Math.cos(angle) * speed;
        let nextY = head.y + Math.sin(angle) * speed;

        // Tela aberta sem obstáculos: atravessa as bordas suavemente (wrap-around)
        let wrapped = false;
        if (nextX < 0) { nextX += canvas.width; wrapped = true; }
        else if (nextX > canvas.width) { nextX -= canvas.width; wrapped = true; }

        if (nextY < 0) { nextY += canvas.height; wrapped = true; }
        else if (nextY > canvas.height) { nextY -= canvas.height; wrapped = true; }

        head = { x: nextX, y: nextY, wrapped: wrapped };
        path.unshift({ ...head });

        // Limita o array de trajetória ao tamanho atual da cobra
        const maxHistory = (bodyLength + 5) * SEGMENT_SPACING;
        if (path.length > maxHistory) {
            path.length = maxHistory;
        }

        // Verifica colisão com a fruta
        const distFruit = Math.hypot(head.x - fruit.x, head.y - fruit.y);
        if (distFruit < HEAD_RADIUS + FRUIT_RADIUS) {
            score += 1;
            bodyLength += GROWTH_PER_FRUIT;
            speed = Math.min(MAX_SPEED, speed + SPEED_INCREMENT);
            spawnFruit();
            updateHUD();
        }

        // Verifica autocolisão (cabeça tocando nos segmentos posteriores do próprio corpo)
        // Ignora os primeiros 18 índices para não detectar o próprio pescoço
        const safeOffset = 22;
        for (let i = safeOffset; i < bodyLength; i++) {
            const pathIndex = i * SEGMENT_SPACING;
            if (pathIndex >= path.length) break;

            const seg = path[pathIndex];
            const distSelf = Math.hypot(head.x - seg.x, head.y - seg.y);
            if (distSelf < HEAD_RADIUS * 1.35) {
                triggerGameOver();
                return;
            }
        }

        fruit.pulse += 0.08;
    }

    function drawGrid() {
        ctx.strokeStyle = "rgba(30, 41, 59, 0.45)";
        ctx.lineWidth = 1;
        const step = 35;

        for (let x = 0; x <= canvas.width; x += step) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, canvas.height);
            ctx.stroke();
        }
        for (let y = 0; y <= canvas.height; y += step) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(canvas.width, y);
            ctx.stroke();
        }
    }

    function drawPointerGuide() {
        if (!pointerActive || isGameOver) return;
        ctx.save();
        ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(head.x, head.y);
        // Só desenha guia se não estiver atravessando a borda
        if (Math.hypot(pointerPos.x - head.x, pointerPos.y - head.y) < 350) {
            ctx.lineTo(pointerPos.x, pointerPos.y);
            ctx.stroke();
        }

        ctx.setLineDash([]);
        ctx.fillStyle = "rgba(56, 189, 248, 0.35)";
        ctx.beginPath();
        ctx.arc(pointerPos.x, pointerPos.y, 5, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }

    function drawFruit() {
        const scale = 1 + Math.sin(fruit.pulse) * 0.1;
        ctx.save();
        ctx.translate(fruit.x, fruit.y);

        // Aura luminosa sob a fruta
        const gradient = ctx.createRadialGradient(0, 0, 2, 0, 0, 22);
        gradient.addColorStop(0, "rgba(250, 204, 21, 0.35)");
        gradient.addColorStop(1, "rgba(250, 204, 21, 0)");
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(0, 0, 22, 0, Math.PI * 2);
        ctx.fill();

        ctx.scale(scale, scale);
        ctx.font = "26px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(fruit.icon, 0, 2);
        ctx.restore();
    }

    function drawSnake() {
        // Desenha da cauda para a cabeça para sobreposição visual correta
        for (let i = bodyLength - 1; i >= 0; i--) {
            const pathIndex = i * SEGMENT_SPACING;
            if (pathIndex >= path.length) continue;

            const pt = path[pathIndex];
            const ratio = 1 - (i / bodyLength);
            const radius = Math.max(5.5, HEAD_RADIUS * (0.55 + 0.45 * ratio));

            ctx.beginPath();
            ctx.arc(pt.x, pt.y, radius, 0, Math.PI * 2);

            if (i === 0) {
                ctx.fillStyle = "#34d399";
            } else {
                // Gradiente vibrante ao longo do corpo
                const hue = 152 + (i * 1.4) % 45;
                ctx.fillStyle = `hsl(${hue}, 78%, 46%)`;
            }
            ctx.fill();
        }

        // Olhos na cabeça direcionados para o ângulo de movimento
        ctx.save();
        ctx.translate(head.x, head.y);
        ctx.rotate(angle);

        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(4, -4.5, 3.2, 0, Math.PI * 2);
        ctx.arc(4, 4.5, 3.2, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = "#0f172a";
        ctx.beginPath();
        ctx.arc(5, -4.5, 1.6, 0, Math.PI * 2);
        ctx.arc(5, 4.5, 1.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }

    function draw() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        drawGrid();
        drawPointerGuide();
        drawFruit();
        drawSnake();
    }

    function loop() {
        update();
        draw();
        if (!isGameOver) {
            animationFrameId = requestAnimationFrame(loop);
        }
    }

    // Inicia o jogo automaticamente
    resetGame();
})();
</script>
</body>
</html>
"""

# Renderiza o jogo na página Streamlit
components.html(game_html, height=620, scrolling=False)
