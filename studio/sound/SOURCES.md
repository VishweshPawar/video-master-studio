# Sound sources and licences
Everything that can be heard in `mix.wav` (apart from the voice, which belongs to the voice worker):

| What | Where it comes from | Licence | Commercial / YouTube use |
|---|---|---|---|
| All effects and ambiences (`sfx.py`) | Synthesised here (noise, modal, stick-slip). Original. | own work | yes |
| Score (`music.py`) | Original composition written for this project | own work | yes |
| Instrument notes (`assets/*.flac`), used by the score and as layers in some effects | MuseScore_General.sf3 v0.2, https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/ (Frank Wen, Michael Cowgill, S. Christian Collins, Ethan Winer, Michael Schorsch) | MIT. Licence text: `assets/licences/MuseScore_General_LICENSE.md`; credits per instrument: `MuseScore_General_Sample_Sources.csv` (both re-read 27 Dec 2026: single samples in it are MIT, CC0 or public domain) | yes. Keep both files next to the note bank if the bank is passed on. |
| Crowd voices (`assets/crowdsrc/*.flac`): gasp, murmur, cheer | Generated with Kokoro-82M (`build_crowd.py`), own invented sentences | model: Apache-2.0 (model card on Hugging Face, re-checked 27 Dec 2026) | yes |

Tools that only measure (nothing of them is audible): NVIDIA Parakeet CTC 110M through sherpa-onnx (CC-BY-4.0 and Apache-2.0), PocketSphinx (BSD).

Not used: BigSoundBank (CC0, but its robots.txt asks AI tools not to download the audio) and OpenGameArt (robots.txt blocks AI agents). A person can download from them by hand.
