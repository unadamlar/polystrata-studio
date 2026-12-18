<p align="center">
  <img src="polystrata-studio.svg" width="72" alt="">
</p>

<h1 align="center">PolyStrata Studio</h1>

<p align="center">
  A desktop app for running local models with <a href="https://github.com/simplexai-labs/PolyStrata">PolyStrata</a>, in the spirit of LM Studio.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#models">Models</a> ·
  <a href="#settings">Settings</a> ·
  <a href="#benchmark-a-model">Benchmarks</a> ·
  <a href="#finding-polystrata">Finding PolyStrata</a> ·
  <a href="#reference">Reference</a>
</p>

<p align="center">
  <img src="screenshots/main.png" alt="Models and settings">
</p>

> [!NOTE]
> Unofficial. Studio is not made or supported by PolyStrata's authors: report problems with the app here, not to PolyStrata.

- Switch between an existing PolyStrata installation and a Studio-managed copy.
- Download the models that fit your machine.
- Start, stop and switch models.
- Benchmark short and long prompts on the running model.
- Edit engine and server settings.
- Keep PolyStrata up to date.

## Install

Needs Python 3 with PyQt6 and psutil, and NVIDIA or AMD graphics, as PolyStrata itself needs. Made for Linux; Windows support is new and not yet tested on a Windows machine.

```bash
git clone https://github.com/unadamlar/polystrata-studio.git
sh polystrata-studio/install.sh
```

`install.sh` adds "PolyStrata Studio" to the app menu (no root needed) and says which packages to install if PyQt6 or psutil is missing. You can also run the app directly with `python3 manager.py`.

On Windows, with [Python](https://www.python.org/downloads/) and [git](https://git-scm.com/download/win): `pip install PyQt6 psutil`, then run `pythonw manager.py` in the cloned folder.

## Models

### Download models

![Download models](screenshots/discover.png)

The page lists every model PolyStrata's setup offers, with its download size, the RAM it wants and whether it fits this machine. Setup's recommendation for this machine is marked; choose **Why this model?** to see how it was picked alongside the size table.

- **Search** filters the catalog immediately and, after a short pause, queries Hugging Face for up to 50 GGUF results. **Unsupported by PolyStrata** means the installed version doesn't recognize the architecture listed on Hugging Face. You can still read the model card and see file sizes. For results outside the catalog, use **Check with PolyStrata** on the file you want before downloading it.
- **Sizes** are ordered by download size. Switching pages keeps the selected model, size and context. If a search hides the selected model, pick a visible result to enable installation again.
- **Download options** also lists the other complete GGUF variants in the linked Hugging Face repositories. Split files appear as one download. Custom variants have estimated RAM needs and may not run with PolyStrata, so check them first.
- **The repository README** flows below the options on the same scrolling page. The repository link opens the original page, including its images.
- **Import GGUF** adds a local `.gguf` file without downloading it again.

Downloads run side by side: start another model while one is downloading. Each has its own progress row and Stop button at the bottom of the page (two rows show at a time, more scroll). While downloads run you can still start or stop models and change settings; updates, engine switches, picture setup and benchmarks wait for them to finish. Stopping a download is safe: starting it again continues where it stopped.

### Uncensored models

![Uncensored models from Hugging Face](screenshots/uncensored.png)

The same page lists uncensored versions of PolyStrata's models from Hugging Face (searches for uncensored, abliterated and heretic GGUFs), most downloaded first, each with a link to its Hugging Face page. These are community uploads that PolyStrata's authors haven't tested.

- **Check with PolyStrata** reads the files' headers (a few MB) with PolyStrata's own `strata_inspect.py` and says whether PolyStrata runs it.
- The download is checked against the checksums Hugging Face lists, and continues where it stopped if interrupted.
- Files go to `community/<owner>--<repo>/` in the model folder, and PolyStrata's setup installs them with `--custom-gguf`.

The screenshots show Studio running with copies of three local model configurations and live catalog data. The test checkout has no upstream branch for update checks.

### My models

- Click a family heading to collapse or expand it. Drag the heading to move the whole family, even when collapsed.
- Drag a model within its family to reorder it. Dragging it over another family moves the outlined group; the orange line marks the drop position. Studio remembers the order and collapsed families.
- Configurations that use the same model files share one row. Choose the configuration below the list to edit or start it. Removing one leaves the others intact.
- Right-click a model for start, stop, chat, folder, copying paths, choosing its configuration and removing it.

### Run models

Models run as a systemd user service (`systemctl --user status polystrata`), or as a background process where there is no systemd (and on Windows) that keeps running when the app closes. Studio also sees a server that was started outside it, and shows which model is loaded and whether it is busy. Click a log tab under the model details to open it; the arrow collapses the logs.

Other things on the model page:

- **Model info:** name, architecture, size, experts, layers, quantization, the file's suggested sampling settings and its licence, read from the GGUF file.
- **Reading pictures:** for models that can read pictures, the **Reads pictures** switch turns it on or off. The first time, it downloads the picture encoder and compiles the picture reader; after that it is instant for every model of that kind, fine-tunes such as uncensored versions included.
- **Moved model files:** if a model's files are no longer where its settings say, Studio searches the home folder and mounted drives and points the settings at the new place.

## Settings

Each setting is explained, with its default and a recommendation where there is one, and is highlighted when changed.

- **Finding things.** Ctrl+F finds settings even in collapsed sections; clearing the search restores the sections you had open. **Advanced** shows internal tuning, sub-settings and troubleshooting switches. **Changed** shows values that differ from defaults, including saved values.
- **Saving.** The sidebar marks unsaved edits. Ctrl+S saves only on My models. PolyStrata reads a model's settings when it starts, so while that model is running a bar above its settings says when the settings on screen, or saved since it started, aren't in use yet, with a button that saves and restarts it.
- **Machine-aware defaults.** CPU threads, VRAM left free and the context the model file allows are worked out for the machine and the selected model. Settings that only some models have show only for those models, and only the conversation memory formats the selected model and graphics card take are offered.
- **Presets.** The **Presets** button saves the settings you changed to a JSON file (in `~/.config/polystrata/presets/` by default), and loads one: it puts a preset's settings on screen for the selected model, every other setting back to its default, ready to save. Settings the model doesn't have, and values that don't fit, are left out, and the app says which. The API key and extra model names are never put in a preset. The files are plain JSON, so you can edit or share them.

### Recommendations

Studio labels its own suggestions separately from PolyStrata guidance and Qwen4 model-card values. It shows the last setup values for context length, conversation memory format and small-card settings when recorded. **Not recommended** lists differences from specific suggested values; setup history and conditional tips do not count as differences.

### What you can tune

| Area | What it covers |
| --- | --- |
| Drafting and caching | On supported engines, enable Leviathan to draft replies above temperature zero, or use automatic drafting for parallel requests. For long chats, Qwen4 can keep a block cache on the GPU. |
| Memory limits | A VRAM budget per model. The engine keeps fewer experts on the GPU, but required allocations can exceed the budget. With BasinKV on CUDA or Metal, parallel chats can share a RAM pool. |
| Prompt reuse | Radix saves checkpoints where prompts diverge. Keep conversation checkpoints above zero. The optional q8_0 format saves RAM at the cost of precision. |
| Structured replies | Supported engines can constrain JSON and tool calls while generating a reply. Advanced settings let you disable XGrammar, trace engine activity in the monitor or reserve room for the final answer. |
| Inkling 2 | Parallel replies require fp16 or supported fp8, with no external drafter or layer split. Studio shows the attention and loop settings that setup uses on smaller cards. The experimental GPU scheduling switch is under Advanced on supported NVIDIA and Apple Silicon installs; leave it off for normal use. |

### Save chat cache to disk

Choose a private background chat cache folder under **Reusing earlier prompts**, then save and restart. On supported engines, the sidebar button saves eligible completed chats for the running model and reports how many it skipped. It also works with a configured overflow folder.

> [!WARNING]
> The files contain conversation data and let the engine reuse earlier work. They are not readable chat transcripts. Use private folders.

## Benchmark a model

Open **Benchmarks** and pick an installed model from the dropdown. Choose **Short** (about 512 prompt tokens), **Long** (about 8,192), or **Both**. Adjust the visible prompt sizes, output limit and runs if needed. Optionally enter a benchmark name and a short note.

1. Click **Start and benchmark** to load the model and run the test. If a different model is running, **Switch and benchmark** stops it first. If your model is ready, click **Run benchmark**.
2. Studio warms up once, then runs each selected size three times by default. Each prompt asks for a report from field notes and starts with a fresh project ID so the previous prompt isn't reused. The model's context setting stays unchanged.
3. The model stays loaded after the test. Leave other chats idle for comparable results.

**Reading the numbers**

| Column | Meaning |
| --- | --- |
| Prefill | The engine's rate for reading the prompt, in tokens per second. |
| Generation | The engine's rate for writing the reply, in tokens per second. |
| Overall | Newly read prompt tokens plus output tokens, divided by the full request time. |
| Total | All prompt and output tokens, including any cached input. |

Expand a summary to see the individual runs behind each median.

**History**

- Studio saves each completed run and every name or note edit locally, even if you cancel the remaining runs. History reopens newest first.
- To change a name or note later, select the benchmark and click **Edit name and note…**. Expand a context and select a run to annotate just that repetition.
- **Copy results** copies the full history, including names and notes.
- Select any row and click **Delete benchmark…** to permanently remove that benchmark with all its runs and notes. Finish or cancel an active benchmark before deleting it.
- On Linux the files are in `$XDG_DATA_HOME/polystrata-studio/benchmarks/` (normally `~/.local/share/polystrata-studio/benchmarks/`).

## Finding PolyStrata

Studio can download its own copy of PolyStrata from GitHub on demand. It clones the repository into a folder you pick, then runs PolyStrata's own setup check, which also prepares its Python environment. If git or Python's venv module is missing, the app shows the command that installs it on your distro.

To switch installations, stop the server and open **Engine** in the sidebar: pick an installation, browse for an existing checkout or install a Studio-managed copy. Each has its own engine, Python environment and model settings.

Both use the same default model folder. Under **Download models → Reuse model**, pick a GGUF from the other installation to create local settings without copying or downloading the model. Studio shows this menu when it finds complete GGUFs you haven't added yet. Leave the files in place so both installations can use them.

At startup, Studio checks these locations in order:

1. `$POLYSTRATA_DIR`, if set
2. The last selected installation, then the last existing checkout
3. PolyStrata's own list of installs (`~/.config/polystrata/settings.json`, on Windows `%APPDATA%\PolyStrata\settings.json`)
4. `~/PolyStrata`, `~/polystrata`, `~/models/PolyStrata` and `~/.local/share/PolyStrata`
5. The Studio-managed copy

If none is found, it offers to install PolyStrata, or to choose the folder of an install that's somewhere else.

### Updates

Studio checks GitHub every hour. The update button updates the selected PolyStrata installation and Studio, then offers to restart Studio if it changed.

## Reference

<details>
<summary><b>How Studio talks to PolyStrata</b></summary>

<br>

The app keeps no model list or install logic of its own. It uses what PolyStrata provides:

- `setup.sh` (with `--output jsonl` for installs), on Windows `START-HERE.bat` and then `terminal\setup.py` with PolyStrata's own Python;
- the model catalog of PolyStrata's MCP server (`terminal/tools/strata_mcp.py`), and setup's own tables for each model's links;
- `terminal/tools/strata_inspect.py` to check a Hugging Face model;
- the run configs in `terminal/strata-*.json`;
- the server's `/health`, `/status` and `/metrics` endpoints, plus `POST /v1/cache/flush` when you save the cache;
- `POST /v1/messages/count_tokens` to size benchmark prompts and `POST /v1/chat/completions` for per-request usage and timings.

Studio reads engine flags and server settings from the model's run config. It checks `args` against `args_written` so edits made since setup take precedence over older `user_args`. Studio records engine overrides in `user_args` and keeps server settings in their own fields.

</details>

<details>
<summary><b>Files</b></summary>

<br>

| File | What it is |
| --- | --- |
| `manager.py` | the main window: models, run controls, settings, logs |
| `benchmark.py` | prompt sizing, speed measurements and benchmark results |
| `schema.py` | every setting: its flag, explanation, default and recommendation |
| `installer.py` | the install screen and the Download models page |
| `look.py` | the shared theme, icons, artwork and model lists |
| `install.sh` | adds the app to the app menu |

For testing, `POLYSTRATA_UNIT` changes the systemd unit name the app uses (default `polystrata`). Set it so that tests never stop a model you are using.

</details>

<details>
<summary><b>Recommendation sources</b></summary>

<br>

- The installed engine's `--help` gives flag defaults and recommends protecting two top experts when applying routing bias. The last setup choices come from `args_written` in the selected model's config.
- The [engine's block cache calculation](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/engine/src/poly/main.cpp#L7760-L7774) and [context check](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/engine/src/poly/engine.cpp#L8751-L8760) explain when Qwen4 leaves the cache off. With 4,096 blocks, the context must exceed 22,528 tokens.
- [PolyStrata's Qwen4 guide](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/docs/models/qwen4.md) covers Swift GSQ-RCO downloads, model-card sampling, when to switch from DFlash2 to embedded MTP and the choice between BasinKV and the block cache. [The Mac guide](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/docs/MAC.md#partial-cache-strata-poly-decode-controls) covers snapshot precision with a partial cache.
- [PolyStrata's Inkling 2 guide](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/docs/models/inkling.md) covers GPU scheduling and small cards. [The engine](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/engine/src/poly/inkling2.cpp#L140-L168) limits Inkling to 15 batch slots and falls back to one request at a time with q8_0 or q4_0.
- The [engine's memory budget](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/engine/src/poly/engine.cpp#L5667-L5685) explains what the VRAM limit can cover. The [checkpoint logic](https://github.com/simplexai-labs/PolyStrata/blob/bb3381bda362cfac82dd15ae5ff791f95672f9ce/engine/src/poly/conversations.hpp#L2860-L2867) shows when Radix saves a branch.
- Studio's own suggestions are in `schema.py` and `Manager.update_recommendations`. These include the general preference for q8_0 and the optional Qwen4 draft word list and 4-bit draft head.

</details>
