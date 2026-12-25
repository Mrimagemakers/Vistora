# WorldForge GPU prototype

Requires a CUDA GPU and NVIDIA container runtime. Review the model license before commercial deployment.

```sh
cd worldforge
docker build -t vistora-worldforge .
read -rs WORLDFORGE_TOKEN
export WORLDFORGE_TOKEN
docker run --gpus all --rm -p 127.0.0.1:8000:8000 -e WORLDFORGE_TOKEN -v worldforge-models:/root/.cache/huggingface vistora-worldforge
```

Use a long random token. For remote access configure HTTPS reverse proxy and restricted access. Enter endpoint and token in WorldForge; token is not persisted by the page. Do not distribute a shared administrator token to customers. Production requires individual authentication, rate limits, job queue, moderation, quotas and monitoring.

SDXL generates panorama candidates, not guaranteed spherical images. Edge blending is heuristic; enlargement is Lanczos with sharpening, not AI super-resolution. No GPU execution or visual validation has been performed. Maximum output is 8192 x 4096 from a 2048 x 1024 candidate at 4x.
