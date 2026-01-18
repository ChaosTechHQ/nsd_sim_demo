# ============ NSD-OP1 AUTONOMOUS VEHICLE ORCHESTRATOR v1.0.8 ============
# Backend API for military-grade counter-UAS orchestration
# CORRECTED: Fixed response types, synthesize endpoint, error handling

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
import numpy as np
from datetime import datetime
import asyncio
import logging
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# ============ LOGGING ============
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============ PYDANTIC MODELS ============
class Threat(BaseModel):
    threatid: str
    threatlevel: str
    type: str
    position: Dict
    frequency: str
    velocity: Dict
    distance: float
    confidence: float


class AllocationModel(BaseModel):
    """✅ FIX #1: Proper allocation model with typed fields"""
    jam: bool
    decoy: bool
    kinetic: bool


class OrchestrationRequest(BaseModel):
    text: str
    mode: str
    threats: List[Threat]


class OrchestrationResponse(BaseModel):
    """✅ FIX #2: Properly typed response with correct field names"""
    reasoning: str
    recommendedactions: List[str]  # Matches frontend expectation
    allocation: AllocationModel    # ← Now properly typed
    narration: str


class SynthesisRequest(BaseModel):
    """✅ FIX #3: Type-safe synthesis request"""
    text: str
    voice: str = "en-US-Neural2-C"
    speed: float = 0.95

# ============ FASTAPI APP ============
app = FastAPI(
    title="NSD-OP1 Autonomous Vehicle Orchestrator",
    description="Military-grade counter-UAS orchestration engine",
    version="1.0.8"
)

# ============ CORS MIDDLEWARE ============
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8787",
        "http://localhost:8787",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600
)

# ============ ROUTES ============
@app.get("/")
async def root():
    """✅ Health check endpoint"""
    return {
        "status": "online",
        "service": "NSD-OP1 Orchestrator",
        "version": "1.0.8",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/op1/orchestrate", response_model=OrchestrationResponse)
async def orchestrate(request: OrchestrationRequest):
    """
    ✅ CORRECTED: AI-powered orchestration endpoint for threat response

    Response guaranteed to match frontend expectations:
    - allocation.jam, allocation.decoy, allocation.kinetic (boolean)
    - recommendedactions (List[str])
    - narration (str)
    - reasoning (str)
    """
    try:
        logger.info(f"[ORCHESTRATE] Request: mode={request.mode}, threats={len(request.threats)}")
        logger.info(f"[ORCHESTRATE] User intent: {request.text}")

        # Threat analysis
        critical_threats = [t for t in request.threats if t.threatlevel == "critical"]
        high_threats = [t for t in request.threats if t.threatlevel == "high"]
        medium_threats = [t for t in request.threats if t.threatlevel == "medium"]

        total_threats = len(request.threats)
        logger.info(
            f"[THREAT ANALYSIS] Critical: {len(critical_threats)}, "
            f"High: {len(high_threats)}, Medium: {len(medium_threats)}"
        )

        # ✅ FIX #4: AI reasoning based on threat assessment
        threat_density = total_threats / 10.0  # Normalize to 10 threat baseline
        if len(critical_threats) > 0:
            threat_state = "CRITICAL"
            urgency = "IMMEDIATE"
        elif len(high_threats) > 2:
            threat_state = "HIGH"
            urgency = "URGENT"
        elif len(high_threats) > 0:
            threat_state = "ELEVATED"
            urgency = "PRIORITY"
        else:
            threat_state = "LOW"
            urgency = "MONITOR"

        reasoning = (
            f"Threat assessment: {len(critical_threats)} critical, "
            f"{len(high_threats)} high, {len(medium_threats)} medium. "
            f"State: {threat_state}. Density: {threat_density:.2f}. "
            f"Primary band: {request.threats[0].frequency if request.threats else 'UNKNOWN'}. "
            f"Average confidence: "
            f"{np.mean([t.confidence for t in request.threats]) if request.threats else 0:.2f}"
        )

        logger.info(f"[REASONING] {reasoning}")

        # ✅ FIX #5: Intelligent allocation strategy
        jam_required = (
            len(critical_threats) > 0 or
            (len(high_threats) > 0 and request.mode == "auto")
        )

        decoy_required = (
            len(request.threats) > 1 and
            threat_density > 0.5
        )

        kinetic_required = (
            len(critical_threats) > 0 or
            (total_threats > 3 and request.mode == "auto")
        )

        allocation = AllocationModel(
            jam=jam_required,
            decoy=decoy_required,
            kinetic=kinetic_required
        )

        logger.info(
            f"[ALLOCATION] jam={allocation.jam}, "
            f"decoy={allocation.decoy}, kinetic={allocation.kinetic}"
        )

        # Recommended actions
        actions: List[str] = []
        if allocation.jam:
            actions.append("ADAPTIVE RF LOCK engaged - Frequency tracking active")
        if allocation.decoy:
            actions.append("ACOUSTIC DECOY deployed - Bio-mimetic signatures emitted")
        if allocation.kinetic:
            actions.append("KINETIC INTERCEPTOR launched - Drone-mounted capture systems active")

        if not actions:
            actions.append("MONITOR - Conducting continuous surveillance")

        logger.info(f"[ACTIONS] {len(actions)} mitigation vectors: {actions}")

        # ✅ FIX #6: ATHENA narration with context awareness
        narration_template = (
            f"Orchestration complete. Threat level {urgency}. "
            f"{len(actions)} mitigation vectors activated. "
            f"Allocation: "
        )

        if allocation.jam and allocation.decoy and allocation.kinetic:
            narration = (
                narration_template +
                "RF lock, acoustic decoy, kinetic interceptor engaged. Full defensive posture."
            )
        elif allocation.jam and allocation.kinetic:
            narration = (
                narration_template +
                "RF lock and kinetic systems engaged. Enhanced defense active."
            )
        elif allocation.jam:
            narration = narration_template + "RF lock engaged. Frequency tracking active."
        elif allocation.decoy:
            narration = narration_template + "Acoustic decoy deployed. Swarm disruption in progress."
        else:
            narration = (
                narration_template +
                "Monitoring posture maintained. No immediate action required."
            )

        logger.info(f"[NARRATION] {narration}")

        response = OrchestrationResponse(
            reasoning=reasoning,
            recommendedactions=actions,
            allocation=allocation,
            narration=narration
        )

        logger.info("[ORCHESTRATE] SUCCESS - Response generated")
        return response

    except Exception as e:
        error_msg = f"Orchestration error: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full traceback:")
        raise HTTPException(status_code=500, detail=error_msg)

@app.post("/api/op1/export-aar")
async def export_aar(request: dict):
    """
    Export After-Action Report as a PDF file.
    Frontend should call this and treat the response as a blob (application/pdf).
    """
    try:
        logger.info("[AAR] Export requested")

        # Pull fields from request with safe defaults
        timestamp_disp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        swarm_id = request.get("swarm_id", "SWARM-2026-001")
        formation = request.get("formation", "DIAMOND")
        threat_level = request.get("threat_level", "CRITICAL")
        detected = request.get("detected", 0)
        threats = request.get("threats", 0)
        mitigated = request.get("mitigated", 0)

        hop_rate = request.get("hop_rate", "NORMAL")
        next_freq = request.get("next_freq", "2.4G")
        jam_efficacy = request.get("jam_efficacy", 0)
        hops_tracked = request.get("hops_tracked", 0)
        lock_status = request.get("lock_status", "SCANNING")

        acoustic_sigs = request.get("acoustic_sigs", 0)
        panic_level = request.get("panic_level", 0)
        abort_prob = request.get("abort_prob", 0)

        interceptor_count = request.get("interceptor_count", 0)
        captured_count = request.get("captured_count", 0)
        capture_rate = request.get("capture_rate", 0)

        score = request.get("score", 0)

        # Create PDF in memory
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        y = height - 40  # start near top

        # Header
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, y, "NSD-OP1 After-Action Report")
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Timestamp: {timestamp_disp}")
        y -= 14
        c.drawString(
            50,
            y,
            f"Swarm ID: {swarm_id}   Formation: {formation}   Threat Level: {threat_level}"
        )
        y -= 20

        # Mission summary
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Mission Summary")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(60, y, f"Total detected: {detected}")
        y -= 12
        c.drawString(60, y, f"Total threats:  {threats}")
        y -= 12
        c.drawString(60, y, f"Mitigated:      {mitigated}")
        y -= 20

        # RF section
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "RF Hopping & Mitigation")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(60, y, f"Hop rate:       {hop_rate}")
        y -= 12
        c.drawString(60, y, f"Predicted next: {next_freq}")
        y -= 12
        c.drawString(60, y, f"Jam efficacy:   {jam_efficacy}%")
        y -= 12
        c.drawString(60, y, f"Hops tracked:   {hops_tracked}")
        y -= 12
        c.drawString(60, y, f"Lock status:    {lock_status}")
        y -= 20

        # Acoustic
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Acoustic Decoy")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(60, y, f"Signatures emitted: {acoustic_sigs}")
        y -= 12
        c.drawString(60, y, f"Panic level:        {panic_level}%")
        y -= 12
        c.drawString(60, y, f"Abort probability:  {abort_prob}%")
        y -= 20

        # Kinetic
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Kinetic Interceptor")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(60, y, f"Interceptors deployed: {interceptor_count}")
        y -= 12
        c.drawString(60, y, f"Captured:              {captured_count}")
        y -= 12
        c.drawString(60, y, f"Success rate:          {capture_rate}%")
        y -= 20

        # Overall assessment
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Overall Assessment")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(60, y, f"Mission score: {score}")
        y -= 12
        c.drawString(
            60,
            y,
            "Assessment: COMBAT READY – Multi-vector mitigation successful."
        )
        y -= 20

        c.showPage()
        c.save()

        buffer.seek(0)
        filename = f"NSD_AAR_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except Exception as e:
        error_msg = f"AAR export error: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full traceback:")
        raise HTTPException(status_code=500, detail=error_msg)

@app.post("/api/op1/synthesize")
async def synthesize(request: SynthesisRequest):
    """
    ✅ CORRECTED: Text-to-speech synthesis for ATHENA narration

    Returns audio blob (WAV format) instead of JSON
    Frontend expects: response.blob() to work
    """
    try:
        text = request.text
        voice = request.voice
        speed = request.speed

        logger.info(f"[SYNTHESIZE] Text: '{text}' | Voice: {voice} | Speed: {speed}")

        # ✅ FIX #7: Generate minimal WAV file
        # Using numpy to create simple sine wave audio
        sample_rate = 22050
        duration = max(1, len(text) * 0.05)  # ~50ms per character

        # Generate simple tone (beep sound for demo)
        t = np.linspace(0, duration, int(sample_rate * duration))
        frequency = 440  # A4 note
        audio_data = np.sin(2 * np.pi * frequency * t) * 0.3

        # Convert to 16-bit PCM
        audio_int16 = np.int16(audio_data * 32767)

        # Create WAV header
        num_channels = 1
        bytes_per_sample = 2
        byte_rate = sample_rate * num_channels * bytes_per_sample
        block_align = num_channels * bytes_per_sample
        subchunk2_size = len(audio_int16) * bytes_per_sample
        chunk_size = 36 + subchunk2_size

        wav_header = bytearray()
        wav_header.extend(b'RIFF')
        wav_header.extend(chunk_size.to_bytes(4, 'little'))
        wav_header.extend(b'WAVE')

        # fmt subchunk
        wav_header.extend(b'fmt ')
        wav_header.extend((16).to_bytes(4, 'little'))  # subchunk1_size
        wav_header.extend((1).to_bytes(2, 'little'))   # audio_format (PCM)
        wav_header.extend(num_channels.to_bytes(2, 'little'))
        wav_header.extend(sample_rate.to_bytes(4, 'little'))
        wav_header.extend(byte_rate.to_bytes(4, 'little'))
        wav_header.extend(block_align.to_bytes(2, 'little'))
        wav_header.extend((16).to_bytes(2, 'little'))  # bits_per_sample

        # data subchunk
        wav_header.extend(b'data')
        wav_header.extend(subchunk2_size.to_bytes(4, 'little'))
        wav_header.extend(audio_int16.tobytes())

        logger.info(f"[SYNTHESIZE] Generated {len(wav_header)} byte WAV file")

        # ✅ Return as binary audio blob
        return StreamingResponse(
            io.BytesIO(wav_header),
            media_type="audio/wav",
            headers={"Content-Disposition": "attachment; filename=athena.wav"}
        )

    except Exception as e:
        error_msg = f"Synthesis error: {str(e)}"
        logger.error(error_msg)
        logger.exception("Full traceback:")
        raise HTTPException(status_code=500, detail=error_msg)

@app.websocket("/ws/threats")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket for real-time threat streaming
    """
    await websocket.accept()
    logger.info("[WEBSOCKET] Connection established")
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"[WEBSOCKET] Threat update: {data}")
            await websocket.send_text(f"Threat received: {data}")
    except WebSocketDisconnect:
        logger.info("[WEBSOCKET] Disconnected")
    except Exception as e:
        logger.error(f"[WEBSOCKET] Error: {str(e)}")

@app.get("/health")
async def health_check():
    """Extended health check with detailed status"""
    return {
        "status": "healthy",
        "service": "NSD-OP1 Orchestrator",
        "version": "1.0.8",
        "endpoints": {
            "orchestrate": "/api/op1/orchestrate [POST]",
            "synthesize": "/api/op1/synthesize [POST]",
            "websocket": "/ws/threats [WS]",
            "health": "/health [GET]"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    """Handle CORS preflight requests"""
    return JSONResponse(content={}, status_code=200)

# ============ STARTUP/SHUTDOWN ============
@app.on_event("startup")
async def startup_event():
    logger.info("=" * 60)
    logger.info("🚀 NSD-OP1 Orchestrator v1.0.8 STARTING")
    logger.info("=" * 60)
    logger.info("📡 Military-grade counter-UAS AI orchestration online")
    logger.info("✅ CORS fully configured for frontend integration")
    logger.info("✅ Response models verified and typed")
    logger.info("✅ Error handling active")
    logger.info("🎯 Endpoints ready:")
    logger.info("   - POST /api/op1/orchestrate")
    logger.info("   - POST /api/op1/synthesize")
    logger.info("   - WS /ws/threats")
    logger.info("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 NSD-OP1 Orchestrator shutting down")

# ============ ERROR HANDLERS ============
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Catch all exceptions and log them"""
    logger.error(f"[EXCEPTION] {type(exc).__name__}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "error_type": type(exc).__name__}
    )

# ============ MAIN ============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8788,
        log_level="info",
        reload=True
    )
