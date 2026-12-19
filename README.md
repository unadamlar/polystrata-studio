# PolyStudio

Run and benchmark local GGUF models with [llama.cpp](https://github.com/ggml-org/llama.cpp) and [PolyStrata](https://github.com/simplexai-labs/PolyStrata).

- Search Hugging Face or import a GGUF you already have.
- Choose a runtime under **My models**. Both runtimes can use the same files and keep separate settings.
- Start, stop and switch models, open the server's chat page and watch memory use.
- Compare prompt processing and generation speed across configurations.

## Choose a runtime

Open **Runtimes & updates** in the sidebar. You can use either runtime on its own.

- **llama.cpp** — Extract a [recent build](https://github.com/ggml-org/llama.cpp/releases) for your hardware and choose its `llama-server` executable. Studio also looks on your PATH. For Muse Glimmer 1.5 and Mistral 5 (NemoChonk), use a build with support for those models.
- **PolyStrata** — Choose an existing installation or let Studio install and update a copy. Its catalog includes machine-specific recommendations.

Open **Download models** to search Hugging Face or use **Import GGUF**. The optional PolyStrata catalog lists its own setup choices. For a split model, select the first shard. After adding it, select **Start**, then **Open chat**.

## Install

Choose the download for your computer under [Releases](https://github.com/unadamlar/polystrata-studio/releases). The Mac and Windows downloads include Python and the desktop app's dependencies.

- **macOS** — Unzip the Apple Silicon or Intel download and drag `PolyStudio.app` to Applications.
- **Windows x64** — Run `PolyStudio-Windows-x64-Setup.exe`, then open PolyStudio from the Start menu.
- **Linux** — Extract `PolyStudio-Linux.tar.gz`, open the PolyStudio folder in a terminal and run `sh install.sh`. Keep that folder in place. The installer checks for PyQt6 and psutil.

To update, quit PolyStudio and install the new release. Manage each runtime separately under **Runtimes & updates**. See the [reference](docs/reference.md) for runtime setup, downloads, settings and benchmarks.

### Run from source

With Python 3.10 or later, PyQt6 and psutil installed, run `python3 manager.py` (`pythonw manager.py` on Windows). Git checkouts can also update directly from GitHub.

PolyStudio is an independent project. Please report app issues here.
