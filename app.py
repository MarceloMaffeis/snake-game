import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Snake 3D WebGL | Three.js + Streamlit + Pandas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Catálogo de frutas 3D estruturado com Pandas
df_fruits = pd.DataFrame(
    [
        {"id": 1, "nome": "Maçã", "emoji": "🍎", "hex": "#ef4444", "emissive": "#7f1d1d", "pontos": 1},
        {"id": 2, "nome": "Banana", "emoji": "🍌", "hex": "#eab308", "emissive": "#713f12", "pontos": 1},
        {"id": 3, "nome": "Uva", "emoji": "🍇", "hex": "#a855f7", "emissive": "#581c87", "pontos": 1},
        {"id": 4, "nome": "Morango", "emoji": "🍓", "hex": "#f43f5e", "emissive": "#881337", "pontos": 1},
        {"id": 5, "nome": "Laranja", "emoji": "🍊", "hex": "#f97316", "emissive": "#7c2d12", "pontos": 1},
        {"id": 6, "nome": "Melancia", "emoji": "🍉", "hex": "#10b981", "emissive": "#064e3b", "pontos": 1},
        {"id": 7, "nome": "Cereja", "emoji": "🍒", "hex": "#dc2626", "emissive": "#7f1d1d", "pontos": 1},
        {"id": 8, "nome": "Abacaxi", "emoji": "🍍", "hex": "#f59e0b", "emissive": "#78350f", "pontos": 1},
    ]
)

fruits_json = df_fruits.to_json(orient="records")

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            max-width: 780px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .header-3d {
            text-align: center;
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            margin-bottom: 0.4rem;
        }
        .header-3d h1 {
            font-size: 1.85rem;
            font-weight: 800;
            margin: 0;
            background: linear-gradient(90deg, #10b981, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .header-3d p {
            color: #94a3b8;
            font-size: 0.88rem;
            margin-top: 0.2rem;
        }
    </style>
    <div class="header-3d">
        <h1>🐍 Snake 3D Perspective (Three.js)</h1>
        <p>Motor WebGL 3D com Câmera em Perspectiva • Mouse & Touch Raycasting • Pandas</p>
    </div>
    """,
    unsafe_allow_html=True,
)

threejs_game_html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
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
        background: #0f172a;
        color: #f8fafc;
        padding: 12px 20px;
        border-radius: 14px 14px 0 0;
        border: 1px solid #334155;
        border-bottom: none;
    }}
    .hud-box {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 700;
        font-size: 1rem;
    }}
    .badge {{
        background: #1e293b;
        padding: 4px 12px;
        border-radius: 8px;
        color: #38bdf8;
        font-variant-numeric: tabular-nums;
    }}
    #webgl-container {{
        position: relative;
        width: 100%;
        max-width: 720px;
        aspect-ratio: 4 / 3;
        background: #060a14;
        border: 1px solid #334155;
        border-radius: 0 0 14px 14px;
        overflow: hidden;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.6);
        cursor: crosshair;
    }}
    #gameover-overlay {{
        position: absolute;
        inset: 0;
        background: rgba(6, 10, 20, 0.86);
        backdrop-filter: blur(6px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #f8fafc;
        text-align: center;
        padding: 20px;
        z-index: 10;
    }}
    #gameover-overlay h2 {{
        font-size: 2.3rem;
        margin: 0 0 10px 0;
        color: #f43f5e;
    }}
    #final-score-text {{
        font-size: 1.3rem;
        color: #cbd5e1;
        margin-bottom: 24px;
    }}
    #final-score-val {{
        color: #10b981;
        font-weight: 800;
        font-size: 1.75rem;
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
        box-shadow: 0 8px 22px rgba(16, 185, 129, 0.45);
        transition: transform 0.15s ease;
    }}
    #restart-btn:hover {{
        transform: translateY(-2px);
    }}
</style>
</head>
<body>

<div id="hud">
    <div class="hud-box">
        <span>Placar:</span>
        <span id="score-val" class="badge">0</span>
    </div>
    <div class="hud-box">
        <span>Fruta 3D:</span>
        <span id="fruit-val" class="badge">🍎 Maçã</span>
    </div>
    <div class="hud-box">
        <span>Velocidade:</span>
        <span id="speed-val" class="badge">1.0x</span>
    </div>
</div>

<div id="webgl-container">
    <div id="gameover-overlay">
        <h2>Fim de Jogo!</h2>
        <div id="final-score-text">
            Placar Final: <span id="final-score-val">0</span>
        </div>
        <button id="restart-btn" type="button">🔄 Reiniciar Jogo</button>
    </div>
</div>

<script>
(() => {{
    const FRUITS_DATA = {fruits_json};
    const container = document.getElementById("webgl-container");
    const scoreEl = document.getElementById("score-val");
    const fruitEl = document.getElementById("fruit-val");
    const speedEl = document.getElementById("speed-val");
    const overlay = document.getElementById("gameover-overlay");
    const finalScoreEl = document.getElementById("final-score-val");
    const restartBtn = document.getElementById("restart-btn");

    // 1. Configuração da Cena 3D, Câmera em Perspectiva e Renderizador WebGL
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x070b14);
    scene.fog = new THREE.FogExp2(0x070b14, 0.011);

    const camera = new THREE.PerspectiveCamera(
        48,
        container.clientWidth / container.clientHeight,
        0.1,
        200
    );
    // Posição elevada em perspectiva olhando para o centro da arena
    camera.position.set(0, 32, 34);
    camera.lookAt(0, 0, 2);

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(renderer.domElement);

    // 2. Iluminação 3D
    const ambientLight = new THREE.AmbientLight(0x94a3b8, 0.65);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 1.1);
    dirLight.position.set(16, 36, 20);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.camera.near = 5;
    dirLight.shadow.camera.far = 90;
    const d = 24;
    dirLight.shadow.camera.left = -d;
    dirLight.shadow.camera.right = d;
    dirLight.shadow.camera.top = d;
    dirLight.shadow.camera.bottom = -d;
    scene.add(dirLight);

    // 3. Arena Aberta sem Obstáculos (Plano 3D + Grade)
    const ARENA_HALF = 20;
    const ARENA_SIZE = ARENA_HALF * 2;

    const floorGeo = new THREE.BoxGeometry(ARENA_SIZE, 1.2, ARENA_SIZE);
    const floorMat = new THREE.MeshStandardMaterial({{
        color: 0x0f172a,
        roughness: 0.75,
        metalness: 0.15
    }});
    const floorMesh = new THREE.Mesh(floorGeo, floorMat);
    floorMesh.position.y = -0.6;
    floorMesh.receiveShadow = true;
    scene.add(floorMesh);

    const gridHelper = new THREE.GridHelper(ARENA_SIZE, 20, 0x38bdf8, 0x1e293b);
    gridHelper.position.y = 0.02;
    scene.add(gridHelper);

    // Plano invisível para Raycasting preciso do mouse e touch no chão 3D
    const raycastPlane = new THREE.Mesh(
        new THREE.PlaneGeometry(ARENA_SIZE * 2, ARENA_SIZE * 2),
        new THREE.MeshBasicMaterial({{ visible: false }})
    );
    raycastPlane.rotation.x = -Math.PI / 2;
    scene.add(raycastPlane);

    // Indicador visual 3D do ponto-alvo do mouse/toque no chão
    const cursorRing = new THREE.Mesh(
        new THREE.RingGeometry(0.45, 0.7, 24),
        new THREE.MeshBasicMaterial({{ color: 0x38bdf8, side: THREE.DoubleSide, transparent: true, opacity: 0.75 }})
    );
    cursorRing.rotation.x = -Math.PI / 2;
    cursorRing.position.y = 0.05;
    cursorRing.visible = false;
    scene.add(cursorRing);

    // 4. Malha 3D da Fruta
    const fruitGroup = new THREE.Group();
    const fruitGeo = new THREE.IcosahedronGeometry(0.95, 1);
    const fruitMat = new THREE.MeshStandardMaterial({{
        color: 0xef4444,
        emissive: 0x7f1d1d,
        roughness: 0.25,
        metalness: 0.2
    }});
    const fruitMesh = new THREE.Mesh(fruitGeo, fruitMat);
    fruitMesh.castShadow = true;
    fruitGroup.add(fruitMesh);

    const stemMesh = new THREE.Mesh(
        new THREE.CylinderGeometry(0.1, 0.14, 0.55, 8),
        new THREE.MeshStandardMaterial({{ color: 0x22c55e }})
    );
    stemMesh.position.y = 1.05;
    fruitGroup.add(stemMesh);
    scene.add(fruitGroup);

    // 5. Lógica da Cobrinha 3D
    const INITIAL_SPEED = 0.14;
    const SPEED_INCREMENT = 0.012;
    const MAX_SPEED = 0.45;
    const SEGMENT_SPACING = 6;
    const INITIAL_SEGMENTS = 12;
    const GROWTH_PER_FRUIT = 5;
    const HEAD_RADIUS = 0.85;

    let score = 0;
    let speed = INITIAL_SPEED;
    let angle = 0;
    let targetAngle = 0;
    let headPos = new THREE.Vector3(0, HEAD_RADIUS, 0);
    let pathHistory = [];
    let bodyLength = INITIAL_SEGMENTS;
    let segmentMeshes = [];
    let currentFruit = FRUITS_DATA[0];
    let pointerActive = false;
    let targetPoint3D = new THREE.Vector3(5, 0, 0);
    let isGameOver = false;
    let clockTime = 0;

    // Geometria compartilhada para desempenho máximo
    const sphereGeo = new THREE.SphereGeometry(1, 20, 16);
    const headMat = new THREE.MeshStandardMaterial({{
        color: 0x10b981,
        emissive: 0x064e3b,
        roughness: 0.3,
        metalness: 0.15
    }});
    const bodyMat = new THREE.MeshStandardMaterial({{
        color: 0x059669,
        roughness: 0.4,
        metalness: 0.1
    }});

    // Olhos 3D acoplados à cabeça
    function createHeadMesh() {{
        const group = new THREE.Group();
        const mainSphere = new THREE.Mesh(sphereGeo, headMat);
        mainSphere.scale.setScalar(HEAD_RADIUS);
        mainSphere.castShadow = true;
        group.add(mainSphere);

        const eyeGeo = new THREE.SphereGeometry(0.22, 12, 12);
        const eyeMat = new THREE.MeshBasicMaterial({{ color: 0xffffff }});
        const pupilGeo = new THREE.SphereGeometry(0.11, 10, 10);
        const pupilMat = new THREE.MeshBasicMaterial({{ color: 0x090d16 }});

        [-0.38, 0.38].forEach((side) => {{
            const eye = new THREE.Mesh(eyeGeo, eyeMat);
            eye.position.set(0.55, 0.32, side);
            const pupil = new THREE.Mesh(pupilGeo, pupilMat);
            pupil.position.set(0.14, 0, 0);
            eye.add(pupil);
            group.add(eye);
        }});

        return group;
    }}

    function syncSegmentPool() {{
        while (segmentMeshes.length < bodyLength) {{
            const idx = segmentMeshes.length;
            let mesh;
            if (idx === 0) {{
                mesh = createHeadMesh();
            }} else {{
                mesh = new THREE.Mesh(sphereGeo, bodyMat);
                mesh.castShadow = true;
            }}
            scene.add(mesh);
            segmentMeshes.push(mesh);
        }}
        while (segmentMeshes.length > bodyLength) {{
            const removed = segmentMeshes.pop();
            scene.remove(removed);
        }}
    }}

    function spawnFruit() {{
        let next = FRUITS_DATA[Math.floor(Math.random() * FRUITS_DATA.length)];
        if (FRUITS_DATA.length > 1 && next.id === currentFruit.id) {{
            const nextIdx = (FRUITS_DATA.findIndex(f => f.id === currentFruit.id) + 1) % FRUITS_DATA.length;
            next = FRUITS_DATA[nextIdx];
        }}
        currentFruit = next;
        fruitMat.color.set(currentFruit.hex);
        fruitMat.emissive.set(currentFruit.emissive);

        const margin = 3.0;
        let fx = 0, fz = 0;
        for (let i = 0; i < 30; i++) {{
            fx = (Math.random() * 2 - 1) * (ARENA_HALF - margin);
            fz = (Math.random() * 2 - 1) * (ARENA_HALF - margin);
            if (Math.hypot(fx - headPos.x, fz - headPos.z) > 5.0) break;
        }}
        fruitGroup.position.set(fx, 1.1, fz);
        fruitEl.textContent = `${{currentFruit.emoji}} ${{currentFruit.nome}}`;
    }}

    function updateHUD() {{
        scoreEl.textContent = score;
        speedEl.textContent = `${{(speed / INITIAL_SPEED).toFixed(1)}}x`;
    }}

    function resetGame() {{
        score = 0;
        speed = INITIAL_SPEED;
        angle = 0;
        targetAngle = 0;
        headPos.set(0, HEAD_RADIUS, 0);
        bodyLength = INITIAL_SEGMENTS;
        isGameOver = false;
        pointerActive = false;
        cursorRing.visible = false;

        pathHistory = [];
        const totalHist = bodyLength * SEGMENT_SPACING + 25;
        for (let i = 0; i < totalHist; i++) {{
            pathHistory.push(new THREE.Vector3(-i * (INITIAL_SPEED * 0.9), HEAD_RADIUS, 0));
        }}

        syncSegmentPool();
        spawnFruit();
        updateHUD();
        overlay.style.display = "none";
    }}

    function triggerGameOver() {{
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlay.style.display = "flex";
    }}

    // 6. Raycasting 3D para Mouse e Touch Mobile
    const raycaster = new THREE.Raycaster();
    const ndcPointer = new THREE.Vector2();

    function updatePointer3D(clientX, clientY) {{
        const rect = renderer.domElement.getBoundingClientRect();
        ndcPointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
        ndcPointer.y = -((clientY - rect.top) / rect.height) * 2 + 1;

        raycaster.setFromCamera(ndcPointer, camera);
        const hits = raycaster.intersectObject(raycastPlane);
        if (hits.length > 0) {{
            targetPoint3D.copy(hits[0].point);
            targetPoint3D.x = Math.max(-ARENA_HALF, Math.min(ARENA_HALF, targetPoint3D.x));
            targetPoint3D.z = Math.max(-ARENA_HALF, Math.min(ARENA_HALF, targetPoint3D.z));
            cursorRing.position.set(targetPoint3D.x, 0.06, targetPoint3D.z);
            cursorRing.visible = true;
            pointerActive = true;
        }}
    }}

    renderer.domElement.addEventListener("mousemove", (e) => {{
        if (!isGameOver) updatePointer3D(e.clientX, e.clientY);
    }});

    renderer.domElement.addEventListener("touchstart", (e) => {{
        if (!isGameOver && e.touches.length > 0) {{
            e.preventDefault();
            updatePointer3D(e.touches[0].clientX, e.touches[0].clientY);
        }}
    }}, {{ passive: false }});

    renderer.domElement.addEventListener("touchmove", (e) => {{
        if (!isGameOver && e.touches.length > 0) {{
            e.preventDefault();
            updatePointer3D(e.touches[0].clientX, e.touches[0].clientY);
        }}
    }}, {{ passive: false }});

    restartBtn.addEventListener("click", resetGame);

    function normalizeAngle(a) {{
        while (a > Math.PI) a -= Math.PI * 2;
        while (a < -Math.PI) a += Math.PI * 2;
        return a;
    }}

    function updatePhysics() {{
        if (isGameOver) return;

        if (pointerActive) {{
            const dx = targetPoint3D.x - headPos.x;
            const dz = targetPoint3D.z - headPos.z;
            if (Math.hypot(dx, dz) > 0.6) {{
                targetAngle = Math.atan2(dz, dx);
            }}
        }}

        const diff = normalizeAngle(targetAngle - angle);
        const turnRate = 0.09 + speed * 0.12;
        if (Math.abs(diff) < turnRate) {{
            angle = targetAngle;
        }} else {{
            angle += Math.sign(diff) * turnRate;
        }}
        angle = normalizeAngle(angle);

        let nx = headPos.x + Math.cos(angle) * speed;
        let nz = headPos.z + Math.sin(angle) * speed;

        // Tela aberta sem obstáculos: wrap-around nas bordas 3D
        if (nx < -ARENA_HALF) nx += ARENA_SIZE;
        else if (nx > ARENA_HALF) nx -= ARENA_SIZE;

        if (nz < -ARENA_HALF) nz += ARENA_SIZE;
        else if (nz > ARENA_HALF) nz -= ARENA_SIZE;

        headPos.set(nx, HEAD_RADIUS, nz);
        pathHistory.unshift(headPos.clone());

        const maxHist = (bodyLength + 5) * SEGMENT_SPACING;
        if (pathHistory.length > maxHist) pathHistory.length = maxHist;

        // Atualiza posição e escala 3D de cada esfera do corpo
        for (let i = 0; i < bodyLength; i++) {{
            const histIdx = Math.min(i * SEGMENT_SPACING, pathHistory.length - 1);
            const pos = pathHistory[histIdx];
            const mesh = segmentMeshes[i];
            if (!mesh) continue;

            const ratio = 1 - (i / bodyLength);
            const radius = Math.max(0.45, HEAD_RADIUS * (0.55 + 0.45 * ratio));
            const waveY = radius + Math.sin(clockTime * 6 - i * 0.45) * 0.08;

            mesh.position.set(pos.x, waveY, pos.z);
            if (i === 0) {{
                mesh.rotation.y = -angle;
            }} else {{
                mesh.scale.setScalar(radius);
            }}
        }}

        // Animação 3D da fruta (rotação + flutuação)
        fruitGroup.rotation.y += 0.035;
        fruitGroup.position.y = 1.15 + Math.sin(clockTime * 4) * 0.25;

        // Colisão com a fruta
        if (Math.hypot(headPos.x - fruitGroup.position.x, headPos.z - fruitGroup.position.z) < HEAD_RADIUS + 1.0) {{
            score += currentFruit.pontos;
            bodyLength += GROWTH_PER_FRUIT;
            speed = Math.min(MAX_SPEED, speed + SPEED_INCREMENT);
            syncSegmentPool();
            spawnFruit();
            updateHUD();
        }}

        // Autocolisão 3D
        const safeSegments = 18;
        for (let i = safeSegments; i < bodyLength; i++) {{
            const histIdx = i * SEGMENT_SPACING;
            if (histIdx >= pathHistory.length) break;
            const segPos = pathHistory[histIdx];
            if (Math.hypot(headPos.x - segPos.x, headPos.z - segPos.z) < HEAD_RADIUS * 1.3) {{
                triggerGameOver();
                return;
            }}
        }}
    }}

    function animate() {{
        requestAnimationFrame(animate);
        clockTime += 0.016;
        updatePhysics();
        renderer.render(scene, camera);
    }}

    window.addEventListener("resize", () => {{
        const w = container.clientWidth;
        const h = container.clientHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
    }});

    resetGame();
    animate();
}})();
</script>
</body>
</html>
"""

components.html(threejs_game_html, height=635, scrolling=False)

with st.expander("📊 Catálogo de Frutas 3D (Pandas DataFrame)", expanded=False):
    st.dataframe(
        df_fruits[["id", "emoji", "nome", "pontos", "hex"]],
        use_container_width=True,
        hide_index=True,
    )
