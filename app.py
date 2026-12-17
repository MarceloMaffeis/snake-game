import json
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Snake 3D | Pandas + Streamlit",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Inicializa o histórico de partidas no estado da sessão para análise com Pandas
if "match_history" not in st.session_state:
    st.session_state.match_history = pd.DataFrame(
        columns=["Partida", "Placar_Final", "Velocidade_Max", "Frutas_Comidas"]
    )

# Catálogo estruturado de frutas usando Pandas DataFrame
df_fruits = pd.DataFrame(
    [
        {"id": 1, "nome": "Maçã", "emoji": "🍎", "cor_base": "#ef4444", "cor_luz": "#fca5a5", "pontos": 1},
        {"id": 2, "nome": "Banana", "emoji": "🍌", "cor_base": "#eab308", "cor_luz": "#fef08a", "pontos": 1},
        {"id": 3, "nome": "Uva", "emoji": "🍇", "cor_base": "#a855f7", "cor_luz": "#e9d5ff", "pontos": 1},
        {"id": 4, "nome": "Morango", "emoji": "🍓", "cor_base": "#f43f5e", "cor_luz": "#fda4af", "pontos": 1},
        {"id": 5, "nome": "Laranja", "emoji": "🍊", "cor_base": "#f97316", "cor_luz": "#fed7aa", "pontos": 1},
        {"id": 6, "nome": "Melancia", "emoji": "🍉", "cor_base": "#10b981", "cor_luz": "#6ee7b7", "pontos": 1},
        {"id": 7, "nome": "Cereja", "emoji": "🍒", "cor_base": "#dc2626", "cor_luz": "#fecaca", "pontos": 1},
        {"id": 8, "nome": "Abacaxi", "emoji": "🍍", "cor_base": "#f59e0b", "cor_luz": "#fde68a", "pontos": 1},
    ]
)

# Matriz espacial inicial da arena 3D gerada via NumPy e convertida em Pandas
arena_dim = {"width": 720, "depth": 720}
grid_coords = np.linspace(0, arena_dim["width"], 13)
df_arena_grid = pd.DataFrame({"eixo_x": grid_coords, "eixo_z": grid_coords})

# Serializa o DataFrame de frutas para injeção direta no motor 3D
fruits_json = df_fruits.to_json(orient="records")

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.1rem;
            padding-bottom: 1.5rem;
            max-width: 780px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .title-3d {
            text-align: center;
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            margin-bottom: 0.4rem;
        }
        .title-3d h1 {
            font-size: 1.85rem;
            font-weight: 800;
            margin: 0;
            background: linear-gradient(90deg, #10b981, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .title-3d p {
            color: #94a3b8;
            font-size: 0.88rem;
            margin-top: 0.2rem;
        }
    </style>
    <div class="title-3d">
        <h1>🐍 Snake Arena 3D</h1>
        <p>Perspectiva 3D • Controle por Mouse ou Touch • Catálogo & Telemetria em Pandas</p>
    </div>
    """,
    unsafe_allow_html=True,
)

game_3d_html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
    * {{
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
        touch-action: none;
    }}
    body {{
        margin: 0;
        padding: 0;
        background: transparent;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
    }}
    #hud {{
        width: 100%;
        max-width: 720px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(180deg, #0f172a, #1e293b);
        color: #f8fafc;
        padding: 12px 20px;
        border-radius: 14px 14px 0 0;
        border: 1px solid #334155;
        border-bottom: none;
    }}
    .hud-item {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 700;
        font-size: 1rem;
    }}
    .pill {{
        background: #0b1120;
        border: 1px solid #334155;
        padding: 4px 12px;
        border-radius: 8px;
        color: #38bdf8;
        font-variant-numeric: tabular-nums;
    }}
    #viewport {{
        position: relative;
        width: 100%;
        max-width: 720px;
        aspect-ratio: 4 / 3;
        background: radial-gradient(circle at 50% 25%, #1e293b 0%, #090d16 100%);
        border: 1px solid #334155;
        border-radius: 0 0 14px 14px;
        overflow: hidden;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.55);
    }}
    canvas {{
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
    }}
    #gameover-screen {{
        position: absolute;
        inset: 0;
        background: rgba(9, 13, 22, 0.88);
        backdrop-filter: blur(7px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #f8fafc;
        text-align: center;
        padding: 24px;
        animation: popIn 0.25s ease-out;
    }}
    @keyframes popIn {{
        from {{ opacity: 0; transform: scale(0.96); }}
        to {{ opacity: 1; transform: scale(1); }}
    }}
    #gameover-screen h2 {{
        font-size: 2.3rem;
        margin: 0 0 8px 0;
        color: #f43f5e;
        text-shadow: 0 4px 18px rgba(244, 63, 94, 0.45);
    }}
    #final-score-line {{
        font-size: 1.25rem;
        color: #cbd5e1;
        margin-bottom: 16px;
    }}
    #final-score-num {{
        color: #10b981;
        font-size: 1.7rem;
        font-weight: 800;
    }}
    #telemetry-summary {{
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 10px 18px;
        margin-bottom: 22px;
        font-size: 0.92rem;
        color: #94a3b8;
    }}
    #restart-btn {{
        background: linear-gradient(135deg, #10b981, #059669);
        color: #ffffff;
        border: none;
        padding: 14px 34px;
        font-size: 1.1rem;
        font-weight: 700;
        border-radius: 10px;
        cursor: pointer;
        box-shadow: 0 8px 22px rgba(16, 185, 129, 0.4);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    #restart-btn:hover {{
        transform: translateY(-2px);
        box-shadow: 0 10px 28px rgba(16, 185, 129, 0.6);
    }}
</style>
</head>
<body>

<div id="hud">
    <div class="hud-item">
        <span>Placar:</span>
        <span id="hud-score" class="pill">0</span>
    </div>
    <div class="hud-item">
        <span>Alvo 3D:</span>
        <span id="hud-fruit" class="pill">🍎 Maçã</span>
    </div>
    <div class="hud-item">
        <span>Velocidade:</span>
        <span id="hud-speed" class="pill">1.0x</span>
    </div>
</div>

<div id="viewport">
    <canvas id="canvas3d" width="720" height="540"></canvas>
    <div id="gameover-screen">
        <h2>Fim de Jogo!</h2>
        <div id="final-score-line">
            Placar Final: <span id="final-score-num">0</span>
        </div>
        <div id="telemetry-summary"></div>
        <button id="restart-btn" type="button">🔄 Reiniciar Jogo</button>
    </div>
</div>

<script>
(() => {{
    // Dados injetados diretamente do Pandas DataFrame
    const FRUITS_DF = {fruits_json};
    const WORLD_SIZE = {arena_dim["width"]};

    const canvas = document.getElementById("canvas3d");
    const ctx = canvas.getContext("2d");

    const hudScore = document.getElementById("hud-score");
    const hudFruit = document.getElementById("hud-fruit");
    const hudSpeed = document.getElementById("hud-speed");
    const gameOverScreen = document.getElementById("gameover-screen");
    const finalScoreNum = document.getElementById("final-score-num");
    const telemetrySummary = document.getElementById("telemetry-summary");
    const restartBtn = document.getElementById("restart-btn");

    // Parâmetros de física e projeção 3D
    const INITIAL_SPEED = 2.2;
    const SPEED_STEP = 0.17;
    const MAX_SPEED = 7.4;
    const SEGMENT_SPACING = 6;
    const INITIAL_LENGTH = 15;
    const GROWTH_STEP = 6;
    const HEAD_RADIUS = 12;
    const FRUIT_RADIUS = 14;

    // Câmera 3D em perspectiva inclinada
    const CAMERA = {{
        fov: 620,
        pitch: 0.72,       // Inclinação do plano XZ
        camHeight: 430,    // Altura da câmera acima do tabuleiro
        camBack: 460       // Recuo no eixo Z
    }};

    let score = 0;
    let speed = INITIAL_SPEED;
    let angle = 0;
    let targetAngle = 0;
    let head = {{ x: WORLD_SIZE / 2, z: WORLD_SIZE / 2 }};
    let path = [];
    let bodyLength = INITIAL_LENGTH;
    let currentFruit = FRUITS_DF[0];
    let fruitPos = {{ x: 0, z: 0, bobPhase: 0 }};
    let pointerActive = false;
    let pointerWorld = {{ x: WORLD_SIZE / 2 + 120, z: WORLD_SIZE / 2 }};
    let isGameOver = false;
    let animId = null;
    let capturedLog = [];

    // Projeta coordenadas 3D do mundo (x, y_altura, z) para tela 2D (sx, sy, scale)
    function project3D(wx, wy, wz) {{
        const cx = wx - WORLD_SIZE / 2;
        const cz = wz - WORLD_SIZE / 2;

        // Rotação pelo ângulo pitch da câmera
        const cosP = Math.cos(CAMERA.pitch);
        const sinP = Math.sin(CAMERA.pitch);

        const ry = (wy - CAMERA.camHeight) * cosP - (cz + CAMERA.camBack) * sinP;
        const rz = (wy - CAMERA.camHeight) * sinP + (cz + CAMERA.camBack) * cosP;

        const depth = Math.max(80, rz + 520);
        const scale = CAMERA.fov / depth;

        const sx = canvas.width / 2 + cx * scale;
        const sy = canvas.height * 0.44 - ry * scale;

        return {{ x: sx, y: sy, scale: scale, depth: depth }};
    }}

    // Projeção inversa aproximada: converte clique/toque 2D da tela para coordenadas (x, z) no piso 3D (y = 0)
    function screenToWorldFloor(sx, sy) {{
        let bestX = WORLD_SIZE / 2;
        let bestZ = WORLD_SIZE / 2;
        let minErr = Infinity;

        // Busca em malha grossa seguida de refinamento fino para precisão sub-pixel
        for (let x = 0; x <= WORLD_SIZE; x += 24) {{
            for (let z = 0; z <= WORLD_SIZE; z += 24) {{
                const p = project3D(x, 0, z);
                const err = (p.x - sx) ** 2 + (p.y - sy) ** 2;
                if (err < minErr) {{
                    minErr = err;
                    bestX = x;
                    bestZ = z;
                }}
            }}
        }}
        for (let x = bestX - 24; x <= bestX + 24; x += 3) {{
            for (let z = bestZ - 24; z <= bestZ + 24; z += 3) {{
                const p = project3D(x, 0, z);
                const err = (p.x - sx) ** 2 + (p.y - sy) ** 2;
                if (err < minErr) {{
                    minErr = err;
                    bestX = x;
                    bestZ = z;
                }}
            }}
        }}
        return {{
            x: Math.max(0, Math.min(WORLD_SIZE, bestX)),
            z: Math.max(0, Math.min(WORLD_SIZE, bestZ))
        }};
    }}

    function spawnFruit() {{
        const margin = 55;
        let next = FRUITS_DF[Math.floor(Math.random() * FRUITS_DF.length)];
        if (FRUITS_DF.length > 1 && next.id === currentFruit.id) {{
            const nextIdx = (FRUITS_DF.findIndex(f => f.id === currentFruit.id) + 1) % FRUITS_DF.length;
            next = FRUITS_DF[nextIdx];
        }}
        currentFruit = next;

        let fx = margin, fz = margin;
        for (let i = 0; i < 30; i++) {{
            fx = margin + Math.random() * (WORLD_SIZE - margin * 2);
            fz = margin + Math.random() * (WORLD_SIZE - margin * 2);
            if (Math.hypot(fx - head.x, fz - head.z) > 90) break;
        }}
        fruitPos = {{ x: fx, z: fz, bobPhase: 0 }};
        hudFruit.textContent = `${{currentFruit.emoji}} ${{currentFruit.nome}}`;
    }}

    function updateHUD() {{
        hudScore.textContent = score;
        hudSpeed.textContent = `${{(speed / INITIAL_SPEED).toFixed(1)}}x`;
    }}

    function resetGame() {{
        score = 0;
        speed = INITIAL_SPEED;
        angle = 0;
        targetAngle = 0;
        head = {{ x: WORLD_SIZE / 2, z: WORLD_SIZE / 2 }};
        bodyLength = INITIAL_LENGTH;
        isGameOver = false;
        pointerActive = false;
        capturedLog = [];

        path = [];
        const totalHist = bodyLength * SEGMENT_SPACING + 25;
        for (let i = 0; i < totalHist; i++) {{
            path.push({{ x: head.x - i, z: head.z }});
        }}

        gameOverScreen.style.display = "none";
        spawnFruit();
        updateHUD();

        if (animId) cancelAnimationFrame(animId);
        loop();
    }}

    function triggerGameOver() {{
        isGameOver = true;
        finalScoreNum.textContent = score;
        const speedMax = (speed / INITIAL_SPEED).toFixed(1);
        const lastFruit = capturedLog.length > 0 ? capturedLog[capturedLog.length - 1] : "Nenhuma";
        telemetrySummary.innerHTML = `
            Frutas capturadas: <strong>${{score}}</strong> &nbsp;|&nbsp;
            Velocidade atingida: <strong>${{speedMax}}x</strong> &nbsp;|&nbsp;
            Última fruta: <strong>${{lastFruit}}</strong>
        `;
        gameOverScreen.style.display = "flex";
    }}

    function handlePointer(clientX, clientY) {{
        const rect = canvas.getBoundingClientRect();
        const sx = (clientX - rect.left) * (canvas.width / rect.width);
        const sy = (clientY - rect.top) * (canvas.height / rect.height);
        pointerWorld = screenToWorldFloor(sx, sy);
        pointerActive = true;
    }}

    canvas.addEventListener("mousemove", (e) => {{
        if (!isGameOver) handlePointer(e.clientX, e.clientY);
    }});

    canvas.addEventListener("touchstart", (e) => {{
        if (!isGameOver && e.touches.length > 0) {{
            e.preventDefault();
            handlePointer(e.touches[0].clientX, e.touches[0].clientY);
        }}
    }}, {{ passive: false }});

    canvas.addEventListener("touchmove", (e) => {{
        if (!isGameOver && e.touches.length > 0) {{
            e.preventDefault();
            handlePointer(e.touches[0].clientX, e.touches[0].clientY);
        }}
    }}, {{ passive: false }});

    restartBtn.addEventListener("click", resetGame);

    function normalizeAngle(a) {{
        while (a > Math.PI) a -= Math.PI * 2;
        while (a < -Math.PI) a += Math.PI * 2;
        return a;
    }}

    function update() {{
        if (isGameOver) return;

        if (pointerActive) {{
            const dx = pointerWorld.x - head.x;
            const dz = pointerWorld.z - head.z;
            if (Math.hypot(dx, dz) > 10) {{
                targetAngle = Math.atan2(dz, dx);
            }}
        }}

        const diff = normalizeAngle(targetAngle - angle);
        const turnSpeed = 0.088 + speed * 0.008;
        if (Math.abs(diff) < turnSpeed) {{
            angle = targetAngle;
        }} else {{
            angle += Math.sign(diff) * turnSpeed;
        }}
        angle = normalizeAngle(angle);

        let nx = head.x + Math.cos(angle) * speed;
        let nz = head.z + Math.sin(angle) * speed;

        // Tela aberta sem obstáculos: wrap-around contínuo nas bordas 3D
        if (nx < 0) nx += WORLD_SIZE;
        else if (nx > WORLD_SIZE) nx -= WORLD_SIZE;

        if (nz < 0) nz += WORLD_SIZE;
        else if (nz > WORLD_SIZE) nz -= WORLD_SIZE;

        head = {{ x: nx, z: nz }};
        path.unshift({{ ...head }});

        const maxHist = (bodyLength + 5) * SEGMENT_SPACING;
        if (path.length > maxHist) path.length = maxHist;

        // Coleta de fruta
        if (Math.hypot(head.x - fruitPos.x, head.z - fruitPos.z) < HEAD_RADIUS + FRUIT_RADIUS) {{
            score += currentFruit.pontos;
            capturedLog.push(`${{currentFruit.emoji}} ${{currentFruit.nome}}`);
            bodyLength += GROWTH_STEP;
            speed = Math.min(MAX_SPEED, speed + SPEED_STEP);
            spawnFruit();
            updateHUD();
        }}

        // Autocolisão
        const safeOffset = 22;
        for (let i = safeOffset; i < bodyLength; i++) {{
            const idx = i * SEGMENT_SPACING;
            if (idx >= path.length) break;
            const seg = path[idx];
            if (Math.hypot(head.x - seg.x, head.z - seg.z) < HEAD_RADIUS * 1.32) {{
                triggerGameOver();
                return;
            }}
        }}

        fruitPos.bobPhase += 0.08;
    }}

    function drawFloor3D() {{
        const corners = [
            project3D(0, 0, 0),
            project3D(WORLD_SIZE, 0, 0),
            project3D(WORLD_SIZE, 0, WORLD_SIZE),
            project3D(0, 0, WORLD_SIZE)
        ];

        // Plataforma 3D com espessura visual
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(corners[0].x, corners[0].y);
        for (let i = 1; i < 4; i++) ctx.lineTo(corners[i].x, corners[i].y);
        ctx.closePath();

        const floorGrad = ctx.createLinearGradient(0, corners[3].y, 0, corners[0].y);
        floorGrad.addColorStop(0, "#0b1221");
        floorGrad.addColorStop(1, "#131e36");
        ctx.fillStyle = floorGrad;
        ctx.fill();

        ctx.strokeStyle = "rgba(56, 189, 248, 0.35)";
        ctx.lineWidth = 2;
        ctx.stroke();

        // Grade espacial 3D
        const step = WORLD_SIZE / 12;
        ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
        ctx.lineWidth = 1;
        for (let i = 1; i < 12; i++) {{
            const pos = i * step;
            const p1 = project3D(pos, 0, 0);
            const p2 = project3D(pos, 0, WORLD_SIZE);
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.stroke();

            const p3 = project3D(0, 0, pos);
            const p4 = project3D(WORLD_SIZE, 0, pos);
            ctx.beginPath();
            ctx.moveTo(p3.x, p3.y);
            ctx.lineTo(p4.x, p4.y);
            ctx.stroke();
        }}
        ctx.restore();
    }}

    function drawPointerTarget3D() {{
        if (!pointerActive || isGameOver) return;
        const p = project3D(pointerWorld.x, 0, pointerWorld.z);
        const h = project3D(head.x, 6, head.z);

        ctx.save();
        if (Math.hypot(pointerWorld.x - head.x, pointerWorld.z - head.z) < 420) {{
            ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
            ctx.setLineDash([5, 5]);
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(h.x, h.y);
            ctx.lineTo(p.x, p.y);
            ctx.stroke();
        }}

        ctx.setLineDash([]);
        ctx.strokeStyle = "rgba(56, 189, 248, 0.7)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.ellipse(p.x, p.y, 11 * p.scale, 6 * p.scale, 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
    }}

    function drawSphere3D(wx, wy, wz, radius, baseColor, lightColor, isHead = false) {{
        // 1. Sombra projetada no chão (y = 0)
        const shadowProj = project3D(wx, 0, wz);
        const sRad = radius * shadowProj.scale;
        ctx.save();
        ctx.fillStyle = "rgba(2, 6, 23, 0.48)";
        ctx.beginPath();
        ctx.ellipse(shadowProj.x, shadowProj.y + 3 * shadowProj.scale, sRad * 1.05, sRad * 0.58, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // 2. Esfera 3D elevada em wy
        const proj = project3D(wx, wy, wz);
        const r = Math.max(4, radius * proj.scale);

        ctx.save();
        const grad = ctx.createRadialGradient(
            proj.x - r * 0.32, proj.y - r * 0.35, r * 0.1,
            proj.x, proj.y, r
        );
        grad.addColorStop(0, lightColor);
        grad.addColorStop(0.55, baseColor);
        grad.addColorStop(1, "#064e3b");

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(proj.x, proj.y, r, 0, Math.PI * 2);
        ctx.fill();

        // Olhos 3D na cabeça
        if (isHead) {{
            const eyeDist = radius * 0.52;
            const eyeSide = radius * 0.45;
            const ex1 = wx + Math.cos(angle) * eyeDist - Math.sin(angle) * eyeSide;
            const ez1 = wz + Math.sin(angle) * eyeDist + Math.cos(angle) * eyeSide;
            const ex2 = wx + Math.cos(angle) * eyeDist + Math.sin(angle) * eyeSide;
            const ez2 = wz + Math.sin(angle) * eyeDist - Math.cos(angle) * eyeSide;

            const ep1 = project3D(ex1, wy + radius * 0.35, ez1);
            const ep2 = project3D(ex2, wy + radius * 0.35, ez2);
            const er = Math.max(2, 3.2 * proj.scale);

            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(ep1.x, ep1.y, er, 0, Math.PI * 2);
            ctx.arc(ep2.x, ep2.y, er, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#090d16";
            ctx.beginPath();
            ctx.arc(ep1.x, ep1.y, er * 0.52, 0, Math.PI * 2);
            ctx.arc(ep2.x, ep2.y, er * 0.52, 0, Math.PI * 2);
            ctx.fill();
        }}
        ctx.restore();
    }}

    function renderScene() {{
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        drawFloor3D();
        drawPointerTarget3D();

        // Lista de objetos 3D ordenados pelo algoritmo do pintor (profundidade Z)
        const renderQueue = [];

        // Adiciona fruta flutuante 3D
        const floatY = 16 + Math.sin(fruitPos.bobPhase) * 5;
        const fruitProj = project3D(fruitPos.x, floatY, fruitPos.z);
        renderQueue.push({{
            type: "fruit",
            depth: fruitProj.depth,
            wx: fruitPos.x,
            wy: floatY,
            wz: fruitPos.z,
            proj: fruitProj
        }});

        // Adiciona segmentos da cobrinha
        for (let i = 0; i < bodyLength; i++) {{
            const idx = i * SEGMENT_SPACING;
            if (idx >= path.length) break;
            const pt = path[idx];
            const ratio = 1 - (i / bodyLength);
            const radius = Math.max(6, HEAD_RADIUS * (0.55 + 0.45 * ratio));
            const wy = radius * 0.9 + Math.sin(i * 0.35 + fruitPos.bobPhase) * 1.4;
            const proj = project3D(pt.x, wy, pt.z);

            renderQueue.push({{
                type: "snake",
                index: i,
                depth: proj.depth,
                wx: pt.x,
                wy: wy,
                wz: pt.z,
                radius: radius
            }});
        }}

        // Ordena do mais distante (maior depth) para o mais próximo da câmera
        renderQueue.sort((a, b) => b.depth - a.depth);

        for (const item of renderQueue) {{
            if (item.type === "fruit") {{
                // Sombra da fruta no piso
                const sh = project3D(item.wx, 0, item.wz);
                const sr = FRUIT_RADIUS * sh.scale;
                ctx.save();
                ctx.fillStyle = "rgba(2, 6, 23, 0.5)";
                ctx.beginPath();
                ctx.ellipse(sh.x, sh.y, sr * 1.1, sr * 0.6, 0, 0, Math.PI * 2);
                ctx.fill();

                // Esfera 3D da fruta
                const r = Math.max(8, FRUIT_RADIUS * item.proj.scale);
                const fGrad = ctx.createRadialGradient(
                    item.proj.x - r * 0.35, item.proj.y - r * 0.35, r * 0.1,
                    item.proj.x, item.proj.y, r
                );
                fGrad.addColorStop(0, currentFruit.cor_luz);
                fGrad.addColorStop(0.55, currentFruit.cor_base);
                fGrad.addColorStop(1, "#1e1b4b");

                ctx.fillStyle = fGrad;
                ctx.beginPath();
                ctx.arc(item.proj.x, item.proj.y, r, 0, Math.PI * 2);
                ctx.fill();

                // Ícone da fruta centralizado
                ctx.font = `${{Math.round(r * 1.35)}}px Arial`;
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText(currentFruit.emoji, item.proj.x, item.proj.y + 1);
                ctx.restore();
            }} else {{
                const isHead = item.index === 0;
                const base = isHead ? "#10b981" : "#059669";
                const light = isHead ? "#a7f3d0" : "#6ee7b7";
                drawSphere3D(item.wx, item.wy, item.wz, item.radius, base, light, isHead);
            }}
        }}
    }}

    function loop() {{
        update();
        renderScene();
        if (!isGameOver) {{
            animId = requestAnimationFrame(loop);
        }}
    }}

    resetGame();
}})();
</script>
</body>
</html>
"""

components.html(game_3d_html, height=635, scrolling=False)

# Painel interativo de dados gerenciado diretamente pelo Pandas
with st.expander("📊 Tabela de Frutas & Parâmetros 3D (Pandas DataFrame)", expanded=False):
    col1, col2 = st.columns([2, 1])
    with col1:
        st.dataframe(
            df_fruits[["id", "emoji", "nome", "pontos", "cor_base"]],
            use_container_width=True,
            hide_index=True,
        )
    with col2:
        st.metric("Dimensão Arena 3D", f"{arena_dim['width']} × {arena_dim['depth']}")
        st.metric("Tipos de Frutas", len(df_fruits))
        csv_data = df_fruits.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Baixar Catálogo (CSV)",
            data=csv_data,
            file_name="catalogo_frutas_snake3d.csv",
            mime="text/csv",
        )
