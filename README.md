# Clavre

Clavre is an open-source, self-hosted research agent that helps AI assistants verify research claims, track changes, and preserve evidence through MCP.

**Does a revised paper make your old note wrong?** In this example RoBERTa led XLNet v1 by 0.4 percentage points. XLNet v2 pulled ahead by 0.6. A note that explicitly cites v1 is still accurate.

[Open the replay](https://clavre.xyz/#demo) · [Install guide](https://clavre.xyz/docs/) · [Watch the demo](Clavre-demo.mp4) · [Test results](evidence/)

| Choose a path | What you get | What you need |
| --- | --- | --- |
| Browser | Interactive historical comparison | A browser |
| Local Hermes | Six MCP tools, the XLNet fixture and temporary in-memory state | Git, Python 3.14, Hermes with MCP support |
| Private pilot | Pinned Box note, persistent SQLite findings, Fly Automation, optional approved export and Transformer replay | Your own private Fly Sprite and restricted Box connector |

## Connect Hermes locally

### 1. Check your setup

Install [Git](https://git-scm.com/downloads), [Python 3.14](https://www.python.org/downloads/) and [Hermes Agent](https://hermesagent.com/docs/). Check that `git --version` and `hermes mcp --help` work. Use the same local profile as Hermes Desktop. Run `hermes mcp list` first. If you already have a server named `clavre`, keep it and use a different name such as `clavre-local` in the commands below.

The local replay needs no Fly, Box, Node.js or Fortytwo credentials. Hermes chat uses your configured model and its normal pricing. The website has no public MCP endpoint.

### 2. Install and register

Open a terminal in a folder you want to keep. Choose one block and run it line by line. If you already cloned the project, start in its `backend` directory and skip the first two lines.

**Windows · PowerShell**

~~~powershell
git clone https://github.com/0xfani/clavre.git
cd clavre/backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
hermes mcp add clavre --command "$PWD\.venv\Scripts\python.exe" --args "$PWD\run_clavre.py"
~~~

**macOS or Linux · Bash or Zsh**

~~~sh
git clone https://github.com/0xfani/clavre.git
cd clavre/backend
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
hermes mcp add clavre --command "$PWD/.venv/bin/python" --args "$PWD/run_clavre.py"
~~~

Review the local server command when prompted. Enable at least `clavre_verify` and `clavre_status` and save. Hermes launches the server through stdio. Keep the folder and its virtual environment in place. You can close the terminal after setup.

### 3. Check the connection

~~~sh
hermes mcp list
hermes mcp test clavre
~~~

Look for a successful connection and the verification tool. The server advertises six tools. Your selection controls which ones Hermes can call. Restart Hermes Desktop completely, open a **new chat** in the same profile and use a model that supports tool calls.

### 4. Try your first claim

> Use clavre_verify with example xlnet-mnli-m and note_id demo-xlnet.md. Compare XLNet v1 and v2 with RoBERTa v1. Show both margins and source tables. Does the original claim still hold?

Check the tool call in Hermes. Expect historical evidence marked `context_changed`. The original v1 comparison holds. The training settings changed in v2.

| MNLI-m dev, single model | Accuracy | XLNet minus RoBERTa |
| --- | ---: | ---: |
| [RoBERTa v1 · Table 5](https://arxiv.org/pdf/1907.11692v1#page=8) | 90.2% | Reference |
| [XLNet v1 · Table 4](https://arxiv.org/pdf/1906.08237v1#page=10) | 89.8% | −0.4 pp |
| [XLNet v2 · Table 5](https://arxiv.org/pdf/1906.08237v2#page=8) | 90.8% | +0.6 pp |

### Troubleshooting

- **Command missing** — restart the terminal after installation. Confirm `py -3.14 --version` on Windows or `python3.14 --version` on macOS/Linux. Check the [Hermes MCP guide](https://hermesagent.com/docs/user-guide/features/mcp).
- **Tool missing** — run `hermes mcp configure clavre`, enable verification and open a new chat. Check that Desktop uses the same local profile as the CLI.
- **Moved the folder** — remove only the entry you created with `hermes mcp remove clavre`, recreate the virtual environment and register again from the new backend directory.
- **No saved watch** — the local demo resets when the server exits. It has no live Box access or automatic schedule. Arbitrary notes and new arXiv revisions are outside this demo.

## Private pilot

The Fly Sprite runs the agent backend and connects to Box. Hermes runs on your computer. Use [the private setup guide](backend/BOX-PRIVATE.md) for your own infrastructure. The pilot verifies the exact 220-byte synthetic note, checks its version, and saves a separate review only with owner approval. The daily job uses historical evidence. Deploying cloud resources can cost money.

Fortytwo Laser Blue is optional. For the scripted conversation in a configured Hermes Python environment, run `python chat_hermes.py --box --report new.txt` from backend for a simulated model and a real Box read. Add `--live --prompt-key` for a paid run. The adapter compares the Box result locally and sends only the fixed public example to the model. Never commit credentials or private reports.

## Development

Run `python -m unittest discover -s tests -v` from backend using the virtual environment interpreter. For the optional website, use Node 22.12+, Chrome, `npm ci`, `npm run build` and `npm test` from the project root. The live Playwright config targets the deployed site.



## Historical controls

[Transformer v1](https://arxiv.org/pdf/1706.03762v1), [v5](https://arxiv.org/pdf/1706.03762v5) and [v7](https://arxiv.org/pdf/1706.03762v7) illustrate an internal inconsistency. To regenerate the cached scores, install pdfplumber 0.11.9 separately and run python -m clavre_mcp.transformer PATH from backend with the PDFs named v1.pdf, v5.pdf, v7.pdf. Digests must match before parsing. Both v5 and v7 give EN–FR 41.8 in the abstract and Table 2 versus 41.0 in section 6.1. The unchanged EN–DE result is 28.4. The private server supports transformer-v1-v7 and transformer-v5-v7.

January 1 evidence documents an on-demand Fly Automation run while Hermes was closed. The first clock-triggered check was scheduled for January 2 at 08.00 Asia/Jakarta. The public walkthrough uses actual screens and condensed test results. The domain folder contains deployment templates. Set the Fly app name and web Sprite hostname before deployment. Set NEXT_PUBLIC_CLAVRE_REPO=https://github.com/0xfani/clavre at build time to display the repository link.

## License

Clavre source code is available under the [MIT License](LICENSE). The license covers the code only. Demo media and third-party materials are excluded.
