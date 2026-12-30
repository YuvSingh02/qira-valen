#!/usr/bin/env python3
"""Pilot 01 checkpoint test: 6 stills and 2 videos for steps 750 and 1000, same prompts, seeds and settings; only the LoRA pair changes. Talks to a second ComfyUI (port 8399) with its own output and user folders, so the Krea server is not used. run_eval.py stills|videos"""
import json, subprocess, sys, time, urllib.request as U
from pathlib import Path
W = Path("/workspace/wan_eval"); N = "qira_v2_wan22_pilot01"; URL = "http://127.0.0.1:8399"
ID = "Q1r4V4l3n, a 25-year-old woman with hazel-green eyes and long dark brown wavy hair with parted curtain bangs"
STILL = dict(
 S1_frontal=(750101, f"{ID}, frontal head-and-shoulders photo, looking straight into the camera, relaxed closed lips, plain grey t-shirt, soft daylight from a window, light grey wall, natural skin texture."),
 S2_profile=(750102, f"{ID}, exact side profile head-and-shoulders photo facing left, looking ahead, closed lips, plain grey t-shirt, soft daylight, light grey wall, natural skin texture."),
 S3_three_quarter=(750103, f"{ID}, three-quarter view head-and-shoulders photo, face turned halfway to the right, eyes to the camera, slight smile, beige knit sweater, cafe window light, natural skin texture."),
 S4_laughing=(750104, f"{ID}, candid waist-up photo, laughing openly with teeth showing, blue denim jacket over a white t-shirt, sunny city street, natural skin texture."),
 S5_serious=(750105, f"{ID}, waist-up fashion photo, serious direct stare, closed lips, black blazer, dark grey studio background, soft side light, natural skin texture."),
 S6_full_body=(750106, f"{ID}, full-body photo from head to shoes, standing on a quiet city pavement, white t-shirt, blue jeans, white sneakers, neutral face looking at the camera, daylight."))
VIDEO = dict(
 V1_head_turn=(750201, f"{ID}, head-and-shoulders video, plain grey t-shirt, light grey wall, soft daylight. She looks into the camera, slowly turns her head to the left until her profile is visible, then slowly turns back to face the camera. Static camera, natural blinking, realistic skin."),
 V2_walking=(750202, f"{ID}, full-body video, white t-shirt, blue jeans, white sneakers. She walks towards the camera along a quiet city pavement at a relaxed pace, arms swinging naturally, neutral face. The camera moves back slowly at the same speed, daylight, realistic motion."))
NEG = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"      # WAN's own default
STEPS, SWITCH, CFG, SHIFT = 30, 16, 3.5, 8.0      # with shift 8 the switch at 16 of 30 is noise level 0.875, the boundary used in training
LORA = {"0750": f"{N}_000000750", "1000": N}
def graph(ck, prompt, seed, w, h, f, name):
    n = {"te": ("CLIPLoader", dict(clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan", device="default")), "vae": ("VAELoader", dict(vae_name="wan_2.1_vae.safetensors")), "pos": ("CLIPTextEncode", dict(clip=["te", 0], text=prompt)), "neg": ("CLIPTextEncode", dict(clip=["te", 0], text=NEG)), "lat": ("EmptyHunyuanLatentVideo", dict(width=w, height=h, length=f, batch_size=1))}
    for e in ("high", "low"):
        n[f"m_{e}"] = ("UNETLoader", dict(unet_name=f"wan2.2_t2v_{e}_noise_14B_fp8_scaled.safetensors", weight_dtype="default")); n[f"l_{e}"] = ("LoraLoaderModelOnly", dict(model=[f"m_{e}", 0], lora_name=f"{LORA[ck]}_{e}_noise.safetensors", strength_model=1.0)); n[f"s_{e}"] = ("ModelSamplingSD3", dict(model=[f"l_{e}", 0], shift=SHIFT))
    k = dict(steps=STEPS, cfg=CFG, sampler_name="euler", scheduler="simple", positive=["pos", 0], negative=["neg", 0], noise_seed=seed)
    n["k1"] = ("KSamplerAdvanced", dict(k, model=["s_high", 0], add_noise="enable", latent_image=["lat", 0], start_at_step=0, end_at_step=SWITCH, return_with_leftover_noise="enable")); n["k2"] = ("KSamplerAdvanced", dict(k, model=["s_low", 0], add_noise="disable", latent_image=["k1", 0], start_at_step=SWITCH, end_at_step=10000, return_with_leftover_noise="disable"))
    n["dec"] = ("VAEDecode", dict(samples=["k2", 0], vae=["vae", 0])); n["out"] = ("SaveImage", dict(images=["dec", 0], filename_prefix=name)); return {a: dict(class_type=c, inputs=i) for a, (c, i) in n.items()}
def call(p, d=None): return json.load(U.urlopen(U.Request(URL + p, None if d is None else json.dumps(d).encode(), {"Content-Type": "application/json"})))
if __name__ == "__main__":
    kind = sys.argv[1]; jobs, (w, h, f) = (STILL, (768, 960, 1)) if kind == "stills" else (VIDEO, (640, 800, 81)); (W / "sent").mkdir(parents=True, exist_ok=True)
    for name, (seed, prompt) in jobs.items():
        for ck in LORA:
            i = f"{name}_step{ck}"; g = graph(ck, prompt, seed, w, h, f, f"{i}/{i}"); json.dump(g, open(W / "sent" / f"{i}.json", "w"), indent=1, ensure_ascii=False); t = time.time(); p = call("/prompt", dict(prompt=g))["prompt_id"]
            while not (r := call(f"/history/{p}")): time.sleep(2)
            r = r[p]; assert r["status"]["status_str"] == "success", r["status"]; s = round(time.time() - t, 1); fr = sorted((W / "out" / i).glob("*.png")); assert len(fr) == f, len(fr)
            if f > 1: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "16", "-pattern_type", "glob", "-i", str(W / "out" / i / "*.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(W / f"{i}.mp4")], check=True)
            open(W / "times.jsonl", "a").write(json.dumps(dict(id=i, seconds=s, seed=seed, size=[w, h, f])) + "\n"); print("OK", i, s, "s", time.strftime("%T", time.gmtime()), flush=True)
    print("DONE", kind, flush=True)
