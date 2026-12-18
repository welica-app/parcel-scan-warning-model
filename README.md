# Build a warning model for late parcels

A dispatch desk wants a warning for parcels that may miss loading. You will check the data, guard against late input, fit a threshold and compare it with the desk rule.

## 1. Get the files

On this repository page, choose **Code**, then **Download ZIP**. You do not need an account. Extract the ZIP into a folder you can write to. Open folders until you see `parcel.py` and the `data` and `tests` folders together. This is the starter folder.

## 2. Open a terminal there

- **Windows:** open the folder in File Explorer, click the address bar, type `powershell` and press Enter.
- **macOS:** open Terminal, type `cd ` with the space, drag the folder in, then press Enter.
- **Linux:** choose **Open in Terminal** in your file manager, or run `cd "/full/path/to/the/folder"`.

List the files with `dir` on Windows or `ls` on macOS and Linux. If you do not see `parcel.py`, you are in the wrong folder.

## 3. Check Python

You need Python 3.10 or later. On Windows run `py -3 --version`. On macOS and Linux run `python3 --version`. If it is missing or older, install it from [the official Python downloads page](https://www.python.org/downloads/). You install no packages.

The commands below use `python3`. On Windows, use `py -3` in its place.

## 4. Commands

| Command | What it does |
| --- | --- |
| `python3 parcel.py profile` | Prints a preview. It counts 16 training parcels and eight positive outcomes. T06 gives 0 and T13 gives 1. |
| `python3 -m unittest discover -s tests -v` | The starter passes four tests and skips a scaffold. Add your own late case and remove its skip before you ask for an AI draft. Your test then fails on the starter and passes on the fixed guard. Keep both logs. |
| `python3 parcel.py fit` | After you complete the selector, fits on the training files and writes `model.json` with the threshold and the SHA-256 hashes of both training CSVs. The unfinished selector gives a clear error. |
| `python3 parcel.py compare` | Reads the saved model and the 12 holdout parcels, prints counts and costs, and writes `comparison.json`. It needs `model.json`. |

## 5. Set up the AI assistant

Download the llama.cpp release for your system from [the b13435 releases](https://github.com/ggml-org/llama.cpp/releases/tag/b13435). Extract the whole archive and keep its libraries next to the program. Download [qwen2.5-coder-0.5b-instruct-q4_k_m.gguf](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/blob/main/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf). It is 491,400,064 bytes. No sign-in, key or payment is needed, and it runs on your computer without a graphics card. Read the [runtime licence](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE) and the [model licence](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF).

These are the ready-made llama.cpp files we suggest. They are not the only ones. For Windows, using the processor only, there are arm64 and x64 files. For Ubuntu, there are arm64 and x64 files. For macOS, there is only an Apple Silicon (arm64) file. We tested these steps only on an Apple Silicon Mac.

If none of these files matches your computer, use ChatGPT Free in a web browser instead. ChatGPT is an AI chat tool that runs on a website. In some places it works without signing in. If it asks you to sign in, use a free account, but only if you are allowed to have one. You must be at least 13 years old, and older if your local law sets a higher age. If you are under 18, you need permission from a parent or legal guardian. These rules apply whether you are signed in or not. Read the [terms of use](https://openai.com/policies/row-terms-of-use/) and the [list of supported countries and territories](https://help.openai.com/en/articles/7947663-chatgpt-and-openai-api-supported-countries-and-territories). Do not add a card or use any paid feature. Use text chat only. Paste exactly the same prompt.txt as the local way. It holds only validate_input, the input rules and their made-up example values. Do not paste the CSV file, your test, the threshold or the holdout. Do not give ChatGPT access to your files or commands. You then check its reply in the same way as before. If you are not signed in, save your prompt and the reply before you leave the chat, because they may be lost. We have not tested this browser way ourselves.

Put your request in `prompt.txt`. Include only `validate_input`, the input rules and the made-up case values. Do not include a CSV, your test, threshold work or holdout data. With the program, model and prompt in one folder, run:

macOS and Linux:

```text
./llama-completion -m qwen2.5-coder-0.5b-instruct-q4_k_m.gguf --offline --device none --fit off -c 2048 --single-turn --simple-io --no-display-prompt -n 300 --temp 0.2 -f prompt.txt
```

Windows PowerShell:

```text
.\llama-completion.exe -m qwen2.5-coder-0.5b-instruct-q4_k_m.gguf --offline --device none --fit off -c 2048 --single-turn --simple-io --no-display-prompt -n 300 --temp 0.2 -f prompt.txt
```

Put quotes around any path with spaces. This was tested on macOS. The Windows and Linux commands were not run by the builder. The reply may be wrong, so check it yourself and save it exactly.

## About this data

All parcels are made up. They let you check code and method, but say nothing about real parcels.
