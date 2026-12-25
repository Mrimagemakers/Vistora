# SpherForge 360

Capture reality. Forge new worlds.

Three.js/WebXR browser prototype. Enable GitHub Pages in Settings > Pages > Deploy from a branch > main > / (root). Serve over HTTPS for camera and XR permissions.

## Test
- Import a stitched 2:1 JPEG or MP4, drag to look, adjust FOV.
- Import two scenes and add a portal using destination scene number.
- Add info hotspots, hologram or GLB.
- On phone, allow camera and motion permissions; capture individual JPEG frames.
- On Quest Browser, open HTTPS site and select Enter VR; use controller trigger to select hotspots. Exit using headset system controls or session exit.
- AR requires browser support for immersive-ar; overlays are not surface anchored yet.

## Limitations
No automatic stitching, native camera pairing, cloud hosting of user tours, video encoding, project restore or bundled media export yet. Export is metadata only. Three.js is loaded from jsDelivr. Device testing is pending. The sample panorama is a procedural grid. Do not treat ordinary phone frames as spherical panoramas.
