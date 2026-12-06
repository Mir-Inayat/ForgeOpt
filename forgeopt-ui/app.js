document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const timeScrubber = document.getElementById('time-scrubber');
    const currentTimeDisplay = document.getElementById('current-time');
    const wsStatusDisplay = document.getElementById('ws-status');
    const statusText = wsStatusDisplay.querySelector('.status-text');
    const telemetryLog = document.getElementById('telemetry-log');
    const btnResourceOutage = document.getElementById('btn-resource-outage');
    const btnRushBlock = document.getElementById('btn-rush-block');
    const btnFitBays = document.getElementById('btn-fit-bays');
    const btnFitGantt = document.getElementById('btn-fit-gantt');

    // Canvases
    const bayCanvas = document.getElementById('bay-canvas');
    const bayCtx = bayCanvas.getContext('2d');
    const ganttCanvas = document.getElementById('gantt-canvas');
    const ganttCtx = ganttCanvas.getContext('2d');

    // Palette
    const COLORS = {
        bg: '#0f172a',
        grid: '#1e293b',
        text: '#f8fafc',
        textMuted: '#94a3b8',
        ready: '#06b6d4',
        dueOnTime: '#16a34a',
        dueTardy: '#dc2626',
        bays: [
            '#3b82f6', // blue
            '#8b5cf6', // violet
            '#ec4899', // pink
            '#10b981', // emerald
        ]
    };

    // State
    let currentTime = 0;
    const maxTime = 100;

    const MOCK_DATA = {
        bays: [
            { id: 0, name: "Bay 1", width: 200, height: 400 },
            { id: 1, name: "Bay 2", width: 200, height: 400 }
        ],
        blocks: [
            { id: "B-01", bay_id: 0, x: 10, y: 10, w: 60, h: 80, entry: 0, exit: 30, release: 0, due: 35 },
            { id: "B-02", bay_id: 0, x: 80, y: 10, w: 100, h: 50, entry: 15, exit: 45, release: 5, due: 40 },
            { id: "B-03", bay_id: 1, x: 10, y: 50, w: 80, h: 120, entry: 10, exit: 60, release: 5, due: 50 },
            { id: "B-04", bay_id: 1, x: 100, y: 100, w: 90, h: 70, entry: 25, exit: 80, release: 20, due: 70 }, // tardy
            { id: "B-05", bay_id: 0, x: 10, y: 100, w: 120, h: 60, entry: 35, exit: 90, release: 30, due: 85 } // tardy
        ]
    };

    // --- Resizing & High DPI ---
    function setupCanvas(canvas, ctx) {
        const rect = canvas.parentElement.getBoundingClientRect();
        const dpr = window.devicePixelRatio || 1;
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);
        canvas.style.width = `${rect.width}px`;
        canvas.style.height = `${rect.height}px`;
        return { w: rect.width, h: rect.height };
    }

    let bayDims = { w: 0, h: 0 };
    let ganttDims = { w: 0, h: 0 };

    function handleResize() {
        bayDims = setupCanvas(bayCanvas, bayCtx);
        ganttDims = setupCanvas(ganttCanvas, ganttCtx);
        render();
    }
    window.addEventListener('resize', handleResize);

    // --- Rendering ---
    
    function drawGrid(ctx, w, h, step = 50) {
        ctx.strokeStyle = COLORS.grid;
        ctx.lineWidth = 1;
        ctx.beginPath();
        for(let x=0; x<=w; x+=step) { ctx.moveTo(x, 0); ctx.lineTo(x, h); }
        for(let y=0; y<=h; y+=step) { ctx.moveTo(0, y); ctx.lineTo(w, y); }
        ctx.stroke();
    }

    function renderBay() {
        const { w, h } = bayDims;
        bayCtx.clearRect(0, 0, w, h);
        drawGrid(bayCtx, w, h, 20);

        // Layout settings
        const padding = 40;
        const totalBays = MOCK_DATA.bays.length;
        
        let offsetX = padding;
        const scale = Math.min((h - padding * 2) / 400, (w - padding * (totalBays + 1)) / (totalBays * 200));

        MOCK_DATA.bays.forEach((bay, i) => {
            const bx = offsetX;
            const by = padding;
            const bw = bay.width * scale;
            const bh = bay.height * scale;

            // Draw Bay outline
            bayCtx.strokeStyle = COLORS.textMuted;
            bayCtx.lineWidth = 2;
            bayCtx.strokeRect(bx, by, bw, bh);
            
            // Bay label
            bayCtx.fillStyle = COLORS.textMuted;
            bayCtx.font = '12px Inter';
            bayCtx.fillText(bay.name, bx, by - 10);

            // Draw active blocks in this bay
            MOCK_DATA.blocks.forEach(blk => {
                if (blk.bay_id === bay.id) {
                    const isActive = currentTime >= blk.entry && currentTime <= blk.exit;
                    const isUpcoming = currentTime < blk.entry;
                    const isDone = currentTime > blk.exit;

                    if (isDone) return; // Hide completed

                    const blkX = bx + blk.x * scale;
                    const blkY = by + blk.y * scale;
                    const blkW = blk.w * scale;
                    const blkH = blk.h * scale;

                    bayCtx.fillStyle = COLORS.bays[blk.bay_id % COLORS.bays.length];
                    
                    if (isUpcoming) {
                        bayCtx.globalAlpha = 0.2;
                    } else {
                        bayCtx.globalAlpha = 0.85;
                        // Draw shadow for active
                        bayCtx.shadowColor = 'rgba(0,0,0,0.5)';
                        bayCtx.shadowBlur = 8;
                        bayCtx.shadowOffsetY = 4;
                    }

                    bayCtx.fillRect(blkX, blkY, blkW, blkH);
                    
                    // Reset shadow
                    bayCtx.shadowColor = 'transparent';
                    bayCtx.shadowBlur = 0;
                    
                    // Border
                    bayCtx.strokeStyle = '#fff';
                    bayCtx.lineWidth = 1;
                    bayCtx.strokeRect(blkX, blkY, blkW, blkH);

                    // Text
                    bayCtx.fillStyle = '#fff';
                    bayCtx.font = 'bold 10px Inter';
                    bayCtx.fillText(blk.id, blkX + 4, blkY + 12);
                    
                    bayCtx.globalAlpha = 1.0;
                }
            });

            offsetX += bw + padding;
        });
    }

    function renderGantt() {
        const { w, h } = ganttDims;
        ganttCtx.clearRect(0, 0, w, h);
        drawGrid(ganttCtx, w, h, 50);

        const rowHeight = 36;
        const headerHeight = 30;
        const labelWidth = 60;
        const timeScale = (w - labelWidth - 40) / maxTime;

        // Draw Headers
        ganttCtx.fillStyle = COLORS.grid;
        ganttCtx.fillRect(0, 0, w, headerHeight);
        
        ganttCtx.fillStyle = COLORS.textMuted;
        ganttCtx.font = '11px Inter';
        for (let t = 0; t <= maxTime; t += 10) {
            const x = labelWidth + t * timeScale;
            ganttCtx.fillText(t.toString(), x, headerHeight - 10);
            
            // tick
            ganttCtx.beginPath();
            ganttCtx.moveTo(x, headerHeight - 5);
            ganttCtx.lineTo(x, headerHeight);
            ganttCtx.stroke();
        }

        // Draw Blocks (Rows)
        let yOffset = headerHeight + 10;
        MOCK_DATA.blocks.forEach(blk => {
            // Row Label
            ganttCtx.fillStyle = COLORS.text;
            ganttCtx.font = '12px Inter';
            ganttCtx.fillText(blk.id, 10, yOffset + rowHeight/2 + 4);

            const startX = labelWidth + blk.entry * timeScale;
            const width = (blk.exit - blk.entry) * timeScale;
            
            // Release line (Ready)
            const releaseX = labelWidth + blk.release * timeScale;
            ganttCtx.strokeStyle = COLORS.ready;
            ganttCtx.lineWidth = 1;
            ganttCtx.beginPath();
            ganttCtx.moveTo(releaseX, yOffset + rowHeight/2);
            ganttCtx.lineTo(startX, yOffset + rowHeight/2);
            ganttCtx.stroke();
            
            // Draw main bar
            ganttCtx.fillStyle = COLORS.bays[blk.bay_id % COLORS.bays.length];
            ganttCtx.fillRect(startX, yOffset + 4, width, rowHeight - 8);
            
            // Draw Due indicator
            const dueX = labelWidth + blk.due * timeScale;
            const isTardy = blk.exit > blk.due;
            
            ganttCtx.strokeStyle = isTardy ? COLORS.dueTardy : COLORS.dueOnTime;
            ganttCtx.lineWidth = 2;
            ganttCtx.beginPath();
            ganttCtx.moveTo(dueX, yOffset);
            ganttCtx.lineTo(dueX, yOffset + rowHeight);
            ganttCtx.stroke();

            // If tardy, draw red hatch on the tardy part of the bar
            if (isTardy) {
                const tardyStartX = Math.max(startX, dueX);
                const tardyWidth = (labelWidth + blk.exit * timeScale) - tardyStartX;
                
                ganttCtx.save();
                ganttCtx.rect(tardyStartX, yOffset + 4, tardyWidth, rowHeight - 8);
                ganttCtx.clip();

                ganttCtx.strokeStyle = 'rgba(255,255,255,0.4)';
                ganttCtx.lineWidth = 2;
                for (let i = -rowHeight; i < tardyWidth + rowHeight; i += 6) {
                    ganttCtx.beginPath();
                    ganttCtx.moveTo(tardyStartX + i, yOffset + 4);
                    ganttCtx.lineTo(tardyStartX + i + rowHeight, yOffset + 4 + rowHeight);
                    ganttCtx.stroke();
                }
                ganttCtx.restore();
                
                // Red border
                ganttCtx.strokeStyle = COLORS.dueTardy;
                ganttCtx.strokeRect(startX, yOffset + 4, width, rowHeight - 8);
            }

            yOffset += rowHeight;
        });

        // Draw Current Time Indicator
        const cx = labelWidth + currentTime * timeScale;
        ganttCtx.strokeStyle = 'rgba(255, 255, 255, 0.7)';
        ganttCtx.lineWidth = 2;
        ganttCtx.beginPath();
        ganttCtx.moveTo(cx, headerHeight);
        ganttCtx.lineTo(cx, h);
        ganttCtx.stroke();
        
        // Time bubble
        ganttCtx.fillStyle = 'rgba(255, 255, 255, 0.9)';
        ganttCtx.fillRect(cx - 15, 0, 30, 20);
        ganttCtx.fillStyle = '#000';
        ganttCtx.font = 'bold 11px Inter';
        ganttCtx.fillText(currentTime.toString(), cx - 8, 14);
    }

    function render() {
        renderBay();
        renderGantt();
    }

    // --- Interactions ---

    timeScrubber.addEventListener('input', (e) => {
        currentTime = parseInt(e.target.value, 10);
        currentTimeDisplay.textContent = currentTime;
        render();
    });

    btnFitBays.addEventListener('click', () => { render(); });
    btnFitGantt.addEventListener('click', () => { render(); });

    // --- Telemetry Logging ---
    
    function logTelemetry(message, type = 'info') {
        const entry = document.createElement('div');
        entry.className = `log-entry event-${type}`;
        const timestamp = new Date().toLocaleTimeString('en-US', { hour12: false });
        entry.innerHTML = `<span class="timestamp">[${timestamp}]</span> ${message}`;
        telemetryLog.prepend(entry);
    }

    // --- WebSocket Handlers (Live with Mock Fallback) ---
    const DEMO_PLAN_ID = "00000000-0000-0000-0000-000000000000";

    function connectLiveWebSocket() {
        if (!window.location.host || window.location.protocol === 'file:') {
            connectMockWebSocket();
            return;
        }

        const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${wsProtocol}//${window.location.host}/api/v1/ws/plans/${DEMO_PLAN_ID}/stream`;
        logTelemetry(`Connecting to Digital Twin live stream: ${wsUrl}...`, 'info');

        let ws;
        try {
            ws = new WebSocket(wsUrl);
        } catch (e) {
            console.warn('Failed to initiate WebSocket, falling back to mock:', e);
            connectMockWebSocket();
            return;
        }

        ws.onopen = () => {
            wsStatusDisplay.classList.add('connected');
            statusText.textContent = 'Live Stream';
            logTelemetry('Connected to live Digital Twin WebSocket!', 'success');
            handleResize();
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                const objVal = data.objective_value !== undefined ? data.objective_value : 'N/A';
                logTelemetry(`Telemetry [Iter ${data.iteration}]: Obj=${objVal} | Acc=${data.operator_stats ? data.operator_stats.acceptance_ratio : 'N/A'}`);
            } catch (err) {
                console.error('Error parsing telemetry payload:', err);
            }
        };

        ws.onerror = (err) => {
            console.warn('WebSocket error, falling back to mock mode:', err);
        };

        ws.onclose = () => {
            logTelemetry('Live stream disconnected. Switching to mock mode...', 'warning');
            wsStatusDisplay.classList.remove('connected');
            statusText.textContent = 'Disconnected';
            connectMockWebSocket();
        };
    }

    function connectMockWebSocket() {
        logTelemetry(`Running in standalone simulated mode...`, 'info');
        
        setTimeout(() => {
            wsStatusDisplay.classList.add('connected');
            statusText.textContent = 'Connected (Sim)';
            logTelemetry('Digital twin simulated telemetry active.', 'success');
            
            handleResize(); // Initial setup and render

            // Simulate incoming telemetry data
            setInterval(() => {
                const randomObjective = (Math.random() * 50 + 900).toFixed(1);
                logTelemetry(`Opt Update: Objective=${randomObjective}`);
            }, 8000);
            
        }, 800);
    }

    connectLiveWebSocket();

    // --- Disruption Injector ---
    
    async function injectDisruption(type) {
        logTelemetry(`>>> INJECTING DISRUPTION: ${type} <<<`, 'warning');

        // Attempt live API post if connected to server
        if (window.location.host && window.location.protocol.startsWith('http')) {
            try {
                await fetch(`/api/v1/plans/${DEMO_PLAN_ID}/disruptions`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        event_id: DEMO_PLAN_ID,
                        event_type: type,
                        timestamp: Date.now() / 1000
                    })
                });
                logTelemetry(`Disruption event dispatched to REST API successfully.`, 'info');
            } catch (err) {
                console.warn('Could not POST disruption event:', err);
            }
        }
        
        // Update local canvas state to reflect disruption immediately
        setTimeout(() => {
            logTelemetry(`Solver reacting to ${type}...`, 'info');
            
            if (type === 'RESOURCE_OUTAGE') {
                MOCK_DATA.blocks.push({ 
                    id: "OUTAGE", bay_id: 1, x: 20, y: 200, w: 160, h: 40, 
                    entry: currentTime, exit: currentTime + 30, release: currentTime, due: currentTime + 30 
                });
            } else if (type === 'RUSH_BLOCK') {
                MOCK_DATA.blocks.push({ 
                    id: "RUSH", bay_id: 0, x: 50, y: 200, w: 80, h: 80, 
                    entry: currentTime, exit: currentTime + 20, release: currentTime, due: currentTime + 15 
                });
            }
            render();
            
        }, 1200);
    }

    btnResourceOutage.addEventListener('click', () => {
        injectDisruption('RESOURCE_OUTAGE');
    });

    btnRushBlock.addEventListener('click', () => {
        injectDisruption('RUSH_BLOCK');
    });
});
