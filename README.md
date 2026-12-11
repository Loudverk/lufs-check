# lufs-check

A small command-line tool that measures the loudness of a finished song and shows what each streaming platform will do with it.

- **Integrated loudness** in LUFS (ITU-R BS.1770, via [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm))
- **True peak** in dBTP (4x oversampling)
- **Loudness range** in LU
- **Per-platform change**: how many dB Spotify, Apple Music, YouTube, TIDAL, Amazon Music and Deezer will turn your track up or down

**Try it in your browser, no install:** [LUFS meter for streaming on Hugging Face](https://huggingface.co/spaces/Loudverk/lufs-meter)

## Install

```bash
pip install pyloudnorm soundfile scipy numpy
```

## Use

```bash
python lufs_check.py my-song.wav
python lufs_check.py my-song.wav --json
```

Example output:

```
my-song.wav
  Integrated loudness: -9.8 LUFS
  True peak:           -0.4 dBTP (above -1 dBTP, risk of distortion after encoding)
  Loudness range:      5.2 LU

  Platform                    Target   Change
  Spotify (Normal (default))   -14.0   -4.2 dB  turned down
  Apple Music (Sound Check)    -16.0   -6.2 dB  turned down
  ...
```

## What the numbers mean

- Streaming platforms do not change your file. They change the **playback volume** so songs sit at a similar level.
- A master louder than the target is simply turned down. Pushing a master much louder than about -14 LUFS usually costs dynamics without making it louder for listeners.
- Keep the true peak at or below -1 dBTP. Spotify asks for -2 dBTP if the master is louder than -14 LUFS, because lossy encoding can create new peaks.
- Whether quiet songs are turned **up** differs per platform. Spotify turns softer masters up but keeps headroom; for other platforms sources disagree, so the tool says "may be turned up".

## Platform targets

The targets live in [`platforms.csv`](platforms.csv), with a source and a source type for every row. Only Spotify publishes official numbers. The other rows are values reported or observed by the industry, and are marked as such. Corrections with a source are welcome.

## Limits

- The loudness range here is a simplified estimate from 3-second blocks, not a certified EBU R128 LRA meter.
- True peak uses 4x oversampling, which is the usual BS.1770 method but not a certified meter.

## Want the master itself?

This tool only measures. If you want a finished master for streaming, [Loudverk](https://loudverk.com/) is the online mastering service this tool was made by. You can hear your whole song mastered free.

## License

MIT
