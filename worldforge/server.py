import io, os, threading
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from diffusers import StableDiffusionXLPipeline

app = FastAPI(title="WorldForge experimental generation")
app.add_middleware(CORSMiddleware, allow_origins=["https://mrimagemakers.github.io"], allow_methods=["POST"], allow_headers=["Content-Type"])
lock = threading.Lock()
pipe = None
class Request(BaseModel):
    prompt: str = Field(min_length=1,max_length=2000)
    width: int = 1024
    height: int = 512

@app.post("/generate")
def generate(req: Request):
    global pipe
    if (req.width, req.height) not in [(1024,512),(2048,1024)]:
        raise HTTPException(400,"Unsupported dimensions")
    if not torch.cuda.is_available():
        raise HTTPException(503,"CUDA GPU required")
    with lock:
        if pipe is None:
            pipe = StableDiffusionXLPipeline.from_pretrained(os.getenv("MODEL_ID","stabilityai/stable-diffusion-xl-base-1.0"),torch_dtype=torch.float16).to("cuda")
        image = pipe(req.prompt, width=req.width,height=req.height,num_inference_steps=30,negative_prompt="watermark, text, blurry, low resolution").images[0]
        out = io.BytesIO()
        image.save(out,format="PNG")
        return Response(out.getvalue(),media_type="image/png")
