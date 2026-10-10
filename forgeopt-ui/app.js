document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const canvas = document.getElementById('shipyard-canvas');
    const ctx = canvas.getContext('2d');
    const timeScrubber = document.getElementById('time-scrubber');
    const currentTimeDisplay = document.getElementById('current-time');
    const wsStatusDisplay = document.getElementById('ws-status');
    const telemetryLog = document.getElementById('telemetry-log');
    const btnResourceOutage = document.getElementById('btn-resource-outage');
    const btnRushBlock = document.getElementById('btn-rush-block');

    // State
    const planId = '123e4567-e89b-12d3-a456-426614174000'; // Dummy UUID
    let blocks = [];
    let currentTime = 0;
    
    // Canvas dimensions
    const CANVAS_WIDTH = canvas.width;
    const CANVAS_HEIGHT = canvas.height;

    // --- Visualization & Time Scrubber ---
    
    function renderCanvas() {
        // Clear canvas
        ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
        
        // Draw grid
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1;
        for(let i=0; i<CANVAS_WIDTH; i+=50) {
            ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, CANVAS_HEIGHT); ctx.stroke();
        }
        for(let i=0; i<CANVAS_HEIGHT; i+=50) {
            ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(CANVAS_WIDTH, i); ctx.stroke();
        }

        // Draw blocks active at currentTime
        blocks.forEach(block => {
            if (currentTime >= block.t_start && currentTime <= block.t_end) {
                // Simple representation
                ctx.fillStyle = block.color || '#3498db';
                ctx.strokeStyle = '#2980b9';
                ctx.lineWidth = 2;
                
                // Assuming block x, y are scaled appropriately. Let's use basic coordinates
                const x = block.x * 50;
                const y = block.y * 50;
                const w = 40; // mock width
                const h = 40; // mock height

                ctx.fillRect(x, y, w, h);
                ctx.strokeRect(x, y, w, h);
                
                ctx.fillStyle = '#fff';
                ctx.font = '10px Arial';
                ctx.fillText(block.block_id, x + 5, y + 20);
            }
        });
    }

    timeScrubber.addEventListener('input', (e) => {
        currentTime = parseInt(e.target.value, 10);
        currentTimeDisplay.textContent = currentTime;
        renderCanvas();
    });

    // --- Telemetry Logging ---
    
    function logTelemetry(message) {
        const entry = document.createElement('div');
        entry.className = 'log-entry';
        const timestamp = new Date().toLocaleTimeString();
        entry.textContent = `[${timestamp}] ${message}`;
        telemetryLog.prepend(entry);
    }

    // --- Mock WebSocket Handlers ---
    
    let mockWsInterval;

    function connectMockWebSocket() {
        logTelemetry(`Connecting to ws://localhost:8000/api/v1/ws/plans/${planId}/stream...`);
        
        setTimeout(() => {
            wsStatusDisplay.textContent = 'Connected';
            wsStatusDisplay.classList.add('connected');
            logTelemetry('WebSocket connected. Receiving telemetry...');
            
            // Initial mock blocks
            blocks = [
                { block_id: 'BLK-01', x: 2, y: 3, t_start: 0, t_end: 50, bay_id: 'BAY-A' },
                { block_id: 'BLK-02', x: 5, y: 6, t_start: 20, t_end: 80, bay_id: 'BAY-B' },
                { block_id: 'BLK-03', x: 8, y: 2, t_start: 10, t_end: 100, bay_id: 'BAY-A', color: '#9b59b6' }
            ];
            renderCanvas();

            // Simulate incoming telemetry data
            mockWsInterval = setInterval(() => {
                const randomObjective = (Math.random() * 1000 + 5000).toFixed(2);
                logTelemetry(`Opt Update: Objective=${randomObjective}`);
            }, 5000);
            
        }, 1000);
    }

    // Initialize mock WS
    connectMockWebSocket();

    // --- Disruption Injector ---
    
    function injectDisruption(type) {
        logTelemetry(`>>> INJECTING DISRUPTION: ${type} <<<`);
        
        // Mock API Call to POST /api/v1/plans/{plan_id}/disruptions
        const payload = {
            event_id: crypto.randomUUID ? crypto.randomUUID() : 'mock-uuid',
            event_type: type,
            timestamp: Date.now()
        };

        logTelemetry(`POST /api/v1/plans/${planId}/disruptions`);
        logTelemetry(`Payload: ${JSON.stringify(payload)}`);

        // Simulate reactive solver response
        setTimeout(() => {
            logTelemetry(`Solver reacting to ${type}...`);
            
            // Alter blocks as a mock reaction
            if (type === 'RESOURCE_OUTAGE') {
                blocks.push({ block_id: 'OUTAGE-AREA', x: 4, y: 5, t_start: currentTime, t_end: 100, color: '#e74c3c' });
            } else if (type === 'DYNAMIC_INJECTION') {
                blocks.push({ block_id: 'RUSH-01', x: 1, y: 1, t_start: currentTime, t_end: 90, color: '#f39c12' });
            }
            renderCanvas();
            
        }, 1500);
    }

    btnResourceOutage.addEventListener('click', () => {
        injectDisruption('RESOURCE_OUTAGE');
    });

    btnRushBlock.addEventListener('click', () => {
        injectDisruption('DYNAMIC_INJECTION'); // Rush Block maps to DYNAMIC_INJECTION
    });

    // Initial render
    renderCanvas();
});
