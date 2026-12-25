# พญาครุฑ ผู้ไม่เคยแพ้ (9:16, 2:31)
- Images: FuzionHub Nano Banana 2.1 (jobs in `jobs.txt`); narration: ElevenLabs v4, voice "Ham - Thai Deep voice Storyteller". Media is not committed.
- `FUZION_UID=... ./get.sh NAME JOB` downloads an image; `audio/align.json` holds line times.
- `python3 audio.py` -> audio/mix.wav; `python3 render.py part K 4` (K=0..3) -> part_K.mp4; `./join.sh` -> garuda.mp4; `python3 render.py still T...` -> test.jpg
- `python3 outro.py` (needs img/host.jpg, img/logo.jpg) then `./final.sh` -> garuda_final.mp4 with the channel sign-off
