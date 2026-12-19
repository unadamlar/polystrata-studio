# PolyStudio

Run and benchmark local GGUF models with [llama.cpp](https://github.com/ggml-org/llama.cpp) and [PolyStrata](https://github.com/simplexai-labs/PolyStrata).

- Search Hugging Face or import a GGUF you already have.
- Choose a runtime under **My models**. Both runtimes can use the same files and keep separate settings.
- Start, stop and switch models, open the server's chat page and watch memory use.
- Compare prompt processing and generation speed across configurations.

## Choose a runtime

Open **Runtimes** in the sidebar. You can use either runtime on its own.

- **llama.cpp** — Extract a [recent build](https://github.com/ggml-org/llama.cpp/releases) for your hardware and choose its `llama-server` executable. Studio also looks on your PATH. For Muse Glimmer 1.5 and Mistral 5 (NemoChonk), use a build with support for those models.
- **PolyStrata** — Choose an existing installation or let Studio install and update a copy. Its catalog includes machine-specific recommendations.

Open **Download models** to search Hugging Face or use **Import GGUF**. The optional PolyStrata catalog lists its own setup choices. For a split model, select the first shard. After adding it, select **Start**, then **Open chat**.

## Install

Requires Python 3, PyQt6 and psutil. Hardware requirements depend on the runtime and model. Developed on Linux. Windows support is untested.

```bash
git clone https://github.com/unadamlar/polystrata-studio.git
sh polystrata-studio/install.sh
```

`install.sh` adds "PolyStudio" to the app menu (no root needed) and says what to install if PyQt6 or psutil is missing. You can also run `python3 manager.py`. On Windows: `pip install PyQt6 psutil`, then `pythonw manager.py`.

See the [reference](docs/reference.md) for runtime setup, downloads, settings and benchmarks. **Update PolyStudio** updates the app. Manage each runtime separately under **Runtimes**.

PolyStudio is an independent project. Please report app issues here.
