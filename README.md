# PolyStudio

PolyStudio is a desktop app for running and benchmarking local GGUF models. Use [llama.cpp](https://github.com/ggml-org/llama.cpp), [PolyStrata](https://github.com/simplexai-labs/PolyStrata) or both. You can compare the two runtimes on one model file and keep separate settings for each.

![Qwen3 running in PolyStudio with model details and llama.cpp settings](screenshots/main.png)

## Install

[Download the latest release](https://github.com/unadamlar/polystudio/releases/latest) for your computer.

| Platform | What to do |
| --- | --- |
| Windows x64 | Run `PolyStudio-Windows-x64-Setup.exe`, then open PolyStudio from the Start menu. |
| macOS | Unzip the Apple Silicon or Intel build and drag `PolyStudio.app` to Applications. |
| Linux | Extract `PolyStudio-Linux.tar.gz` where you want to keep it. Open the `PolyStudio` folder in a terminal and run `sh install.sh` to add it to your app menu. |

Windows and macOS builds include Python and the app dependencies. Both are unsigned. The Mac app is also not notarized. On Linux, the installer checks for PyQt6 and psutil and shows how to install anything missing.

## Run your first model

1. Open **Runtimes & updates** and set up one runtime.
   - **llama.cpp** — Extract a [build for your hardware](https://github.com/ggml-org/llama.cpp/releases) and use **Choose llama-server…** to select the executable. PolyStudio also looks on your `PATH`.
   - **PolyStrata** — Choose **Install PolyStrata…** or select an existing installation. Its catalog recommends model sizes based on your hardware.
2. Open **Download models** to search Hugging Face and choose a size. Already have a model? Use **Import GGUF…** and select the first file if the model is split into parts.
3. In **My models**, select the model and click **Start**. Once the server is ready, click **Open chat** to chat in your browser.

Use **Stop** when you’re done. Closing the window can leave the model running.

## Compare performance

In **Benchmarks**, choose a model and runtime, then run **Short**, **Long** or **Both**. PolyStudio warms up the model and reports median prompt processing and generation speeds across three runs by default.

To compare runtimes, add settings for the second runtime under **My models**. Run the same benchmark with the same context length and compare the results in your local history.

![Benchmark results for short and long prompts with three runs each](screenshots/benchmarks.png)

## Updates

To update PolyStudio, quit the app and install the latest release. Manage your runtimes under **Runtimes & updates**.

## Run from source

With Python 3.10 or later, run these commands from the repository folder in a virtual environment. On Windows, use `python` in place of `python3`.

```sh
python3 -m pip install PyQt6 psutil
python3 manager.py
```

PolyStudio is an independent project.

[Settings and updates](docs/reference.md) · [Benchmark guide](docs/reference.md#benchmark-a-model) · [Report a PolyStudio issue](https://github.com/unadamlar/polystudio/issues)
