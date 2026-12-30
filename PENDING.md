# Pending: how to make this even better

Claude: when he asks "what is pending?", or after a finished video, remind him in one line. Tick a point only when it is tested, and write the lesson with `learn.py`.

## 0. Compare fast and normal mode
- [ ] He tries both once, when he has time, with the same piece of 30 seconds or less. Claude: remind him before each video on his own computer until this is done.
- [ ] Write down which one he likes with `learn.py`. On his own computer Claude still asks before every video, unless he says otherwise.

What is known: fast is about four times quicker on an ordinary computer. Its pictures are a little under the approved likeness (0.975 to 0.982, limit 0.985); no difference was seen in 6 test pictures. So the tests keep comparing in normal mode. In the cloud fast is his standard, although a short test showed no time saved there.

## 1. A better AI voice, close to ElevenLabs
- [ ] Write lines the way people talk
- [ ] Give each line a feeling: whisper, angry, excited
- [ ] Make several versions of each line and keep the best
- [ ] Fix pauses and speed
- [ ] Balance the volume and clean the sound

Then a blind test: the same five lines from Qwen3-TTS, Chatterbox, VoxCPM2 and ElevenLabs, without names. **He picks.** Look at the licences first: some free voices may not be used in videos that earn money, and Chatterbox puts a hidden AI mark into the sound.

## 2. Long Roblox videos, 5 to 15 minutes (next)
- [ ] He sends 2 or 3 long videos he likes: that is the target
- [ ] A test of 30 seconds or less, then one whole video, chapter by chapter
- [ ] Correct the starting rules in `formats/long-form.md` with what was learned

## 3. Story explainers, short and long
- [ ] Add HyperFrames (Apache 2.0): titles, maps, diagrams, moving text
- [ ] A test of 30 seconds or less

## 4. Documentaries, 10 to 15 minutes
- [ ] Choose ready-made tools from GitHub (first look: OpenMontage; its AGPL licence has conditions)
- [ ] Footage he may use, and a fact check with sources for every claim
- [ ] A test of 30 seconds or less

## 5. Learning from real viewers
- [ ] After each upload: views, how many chose to watch, average part watched, where people leave
- [ ] After five videos: which rules hold for this channel?

## 6. Computers and apps
- [ ] Try the setup on his own Windows computer
- [ ] Try one Short with Antigravity, OpenCode or Hermes and compare the quality

## 7. Rights before a paid upload
- [ ] Which ElevenLabs plan made the voice of "I Trained at Noon"? On a free plan: no earning money, and a credit is required (this goes against the rule of no voice credit, so he decides)
- [ ] The voices of "Nine Mountains" and "Forty Jars" were probably made on a free ElevenLabs plan: record them again on a paid plan, or do not earn money with them
