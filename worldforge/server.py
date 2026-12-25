import io, os, threading, secrets
from PIL import Image, ImageFilter, ImageChops
from fastapi import Header
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from diffusers import StableDiffusionXLPipeline

app = FastAPI(title="WorldForge experimental generation")
app.add_middleware(CORSMiddleware, allow_origins=["https://mrimagemakers.github.io"], allow_methods=["POST"], allow_headers=["Content-Type","Authorization"])
lock = threading.Lock()
pipe = None
class Request(BaseModel):
    prompt: str = Field(min_length=1,max_length=2000)
    upscale: int = 1
    seam_blend: bool = True
    width: int = 1024
    height: int = 512

@app.post("/generate")
def generate(req: Request, authorization: str = Header(default="")):
    key = os.getenv("WORLDFORGE_TOKEN")
    if not key or not secrets.compare_digest(authorization, "Bearer " + key):
        raise HTTPException(401,"Valid backend token required")
    global pipe
    if (req.width, req.height) not in [(1024,512),(2048,1024)]:
        raise HTTPException(400,"Unsupported dimensions")
    if req.upscale not in (1,2,4) or req.width * req.upscale > 8192:
        raise HTTPException(400,"Unsupported output scale")
    if not torch.cuda.is_available():
        raise HTTPException(503,"CUDA GPU required")
    with lock:
        if pipe is None:
            pipe = StableDiffusionXLPipeline.from_pretrained(os.getenv("MODEL_ID","stabilityai/stable-diffusion-xl-base-1.0"),torch_dtype=torch.float16).to("cuda")
        image = pipe(req.prompt, width=req.width,height=req.height,num_inference_steps=30,negative_prompt="watermark, text, blurry, low resolution").images[0]
        if req.seam_blend:
            # Blend corresponding edge pixels; does not correct scene geometry.
            w,h = image.size
            band = max(2,w//64)
            left = image.crop((0,0,band,h))
            right = image.crop((w-band,0,w,h)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            mean = Image.blend(left,right,0.5)
            mask = Image.new("L",(band,1))
            mask.putdata([round(255*(1-i/(band-1))**2) for i in range(band)])
            mask = mask.resize((band,h))
            image.paste(mean,(0,0),mask)
            image.paste(mean.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(w-band,0),mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
        if req.upscale > 1:
            image = image.resize((req.width*req.upscale,req.height*req.upscale),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5,percent=80,threshold=3))
        out = io.BytesIO()
        image.save(out,format="PNG")
        return Response(out.getvalue(),media_type="image/png")
