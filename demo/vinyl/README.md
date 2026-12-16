# The Sound of Vinyl

**[Download the 30-second film with sound](vinyl.mp4?raw=true)** · 1080p · 24 fps · stereo · optional English subtitles · 31 MB

The preview below plays silently on GitHub. Open the MP4 to hear the opening click, narration and jazz score.

[![A camera moves from a spinning record to the stylus. An animated diagram follows the signal to a loudspeaker before the camera pulls back from the record.](preview.gif)](vinyl.mp4?raw=true)

## How this cut was made

The studio rendered five shots at 1920 × 1080. The [Three.js turntable](../../tools/designs/turntable.mjs) opens and closes the film. At 10 seconds a [2D diagram](../../studio/cinema/playback.py) follows the vibration from stylus to speaker. A single generated record label was edited to replace three dots with one dark index mark. Both renderers use that same image.

Astra wrote the script, planned the shots and reviewed the results. Terra executed the shot plans and sound edits. Review caught a record crossing the headline and a second mechanical knock without a matching action. The record now shrinks earlier and the opening effect fades out at 0.80 seconds.

This is a **review cut**. The studio rendered all five shots through its production CLI. A separate preview script used its mixer and exporter to assemble them. Reviewers inspected decoded frames and listened to the audio separately. Full synchronized playback and final studio approval remain pending.

## Sound and sources

- Narration uses the Gemini Charon voice.
- Music by [Matthew Pablo](https://www.matthewpablo.com/). [A Cloudy Morning (Jazz)](https://opengameart.org/content/a-cloudy-morning-jazz) is used under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The excerpt was faded and mixed under narration.
- [Vinyl](https://opengameart.org/content/vinyl) by Aidan_Walker and [Air whoosh](https://opengameart.org/content/air-whoosh) by pyranostudios are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Both effects were trimmed and mixed to picture.
- The explanation draws on Britannica’s [Phonograph](https://www.britannica.com/technology/phonograph) and [Loudspeaker](https://www.britannica.com/technology/loudspeaker). The animated wave illustrates the path of the signal.
