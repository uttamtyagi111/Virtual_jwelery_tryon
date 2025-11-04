from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import os, uuid
from utils.overlay import overlay_necklace

app = FastAPI(title="Virtual Necklace Try-On")

app.mount("/assets", StaticFiles(directory="assets"), name="assets")

@app.get("/", response_class=HTMLResponse)
def index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/tryon")
async def tryon(user_image: UploadFile = File(...)):
    user_path = f"temp_{uuid.uuid4().hex}_user.png"
    output_path = f"output/output_{uuid.uuid4().hex}.png"
    necklace_path = "assets/necklace.png"

    with open(user_path, "wb") as f:
        f.write(await user_image.read())

    result_path = overlay_necklace(user_path, necklace_path, output_path)

    os.remove(user_path)
    return FileResponse(result_path, media_type="image/png")
