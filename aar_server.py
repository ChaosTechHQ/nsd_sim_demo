from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import json
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

app = FastAPI(title="ChaosTech NSD AAR Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AARData(BaseModel):
    swarm_id: str
    formation: str
    threat_level: str
    detected: int
    threats: int
    mitigated: int
    bands: list
    hop_rate: str
    next_freq: str
    acoustic_sigs: int
    panic_level: int
    abort_prob: int
    interceptor_count: int
    captured_count: int
    capture_rate: int
    jam_efficacy: int
    hops_tracked: int
    lock_status: str
    score: int
    reliability: int

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "NSD AAR Server", "timestamp": datetime.now().isoformat()}

@app.post("/api/op1/export-aar")
async def export_aar(data: AARData):
    print(f"AAR Request received: Swarm {data.swarm_id}, Score {data.score}")
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    
    story = []
    
    # Title
    title = Paragraph(f"<b>CHAOSTECH NSD v17 - AFTER ACTION REPORT</b><br/><br/>Swarm ID: {data.swarm_id}<br/>Formation: {data.formation}<br/>Threat Level: {data.threat_level}", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Metrics Table
    table_data = [
        ["Metric", "Value"],
        ["Threats Detected", f"{data.detected}"],
        ["Threats Active", f"{data.threats}"],
        ["Mitigated", f"{data.mitigated} ({(data.mitigated/data.threats*100 if data.threats else 0):.1f}%)"],
        ["Score", f"{data.score}"],
        ["Reliability", f"{data.reliability}%"],
        ["RF Bands", ", ".join(data.bands)],
        ["Hop Rate", data.hop_rate],
        ["Jam Efficacy", f"{data.jam_efficacy}%"],
        ["Acoustic Sigs", f"{data.acoustic_sigs}"],
        ["Panic Level", f"{data.panic_level}%"],
        ["Capture Rate", f"{data.capture_rate}%"]
    ]
    
    table = Table(table_data)
    table.setStyle([
        ('BACKGROUND', (0, 0), (-1, 0), 0x00ff00),
        ('TEXTCOLOR', (0, 0), (-1, 0), 0x000000),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), 0x0a0e27),
        ('TEXTCOLOR', (0, 1), (-1, -1), 0x00ff00),
        ('GRID', (0, 0), (-1, -1), 1, 0x00ff00),
    ])
    story.append(table)
    
    # Footer
    footer = Paragraph(f"<i>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | ChaosTech Defense LLC | SIMULATION ONLY</i>", styles['Normal'])
    story.append(Spacer(1, 12))
    story.append(footer)
    
    doc.build(story)
    buffer.seek(0)
    
    return StreamingResponse(
        buffer, 
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=aar-{data.swarm_id}-{datetime.now().strftime('%Y%m%d-%H%M')}.pdf"}
    )

if __name__ == "__main__":
    print("🚀 ChaosTech NSD AAR Server starting on http://127.0.0.1:8788")
    print("📊 Health: http://127.0.0.1:8788/health")
    print("📄 AAR Endpoint: POST http://127.0.0.1:8788/api/op1/export-aar")
    uvicorn.run(app, host="127.0.0.1", port=8788)
