<h1 align="center">PolyStrata Studio</h1>

<p align="center">A desktop app for running local models with <a href="https://github.com/simplexai-labs/PolyStrata">PolyStrata</a>, in the spirit of LM Studio.</p>

![Models and settings](screenshots/main.png)

<table>
  <tr>
    <td><img src="screenshots/discover.png" alt="Download models"></td>
    <td><img src="screenshots/uncensored.png" alt="Uncensored models from Hugging Face"></td>
  </tr>
</table>

- Download the models that fit your machine, or import a `.gguf` you already have.
- Start, stop and switch models; see which one is loaded and whether it is busy.
- Every engine and server setting is explained, with its default and a recommendation.
- Benchmark short and long prompts, and keep the history.
- Use an existing PolyStrata installation or let Studio install and update its own copy.

> [!NOTE]
> Unofficial. Not made or supported by PolyStrata's authors: report problems with the app here, not to PolyStrata.

## Install

Needs Python 3 with PyQt6 and psutil, and NVIDIA or AMD graphics, as PolyStrata itself needs. Made for Linux; Windows support is new and untested.

```bash
git clone https://github.com/unadamlar/polystrata-studio.git
sh polystrata-studio/install.sh
```

`install.sh` adds "PolyStrata Studio" to the app menu (no root needed) and says what to install if PyQt6 or psutil is missing. You can also run `python3 manager.py`. On Windows: `pip install PyQt6 psutil`, then `pythonw manager.py`.

More detail on downloads, settings, benchmarks and how Studio finds PolyStrata is in [docs/reference.md](docs/reference.md).
