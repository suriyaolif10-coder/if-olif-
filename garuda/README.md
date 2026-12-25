# พญาครุฑ ผู้ไม่เคยแพ้ (1:1, Isan narration, 2.5D motion)
- Images: FuzionHub Nano Banana 2.1 (`jobs.txt`, `get.sh`). Narration: Gemini TTS (voice Algenib) from `script_isan.txt`; line starts in `audio/isan.json`. Music: user's own instrumental (`audio/music.mp3`). Media is not committed.
- `tools/`: `ana.py` masks, `cut.py`/`prep*.py`/`p16.py` layers + LaMa background fill (torch 2.7), `tts.py`/`gen.py` narration.
- `python3 audio.py` -> audio/mix.wav; `python3 motion.py seg T0 T1 part_K.mp4` (8 equal parts); `python3 outro.py`; `./join.sh` -> garuda_isan_1x1.mp4; `python3 motion.py still T...` -> test.jpg
- The earlier 9:16 central-Thai version is in git history.
