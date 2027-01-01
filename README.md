# Clavre

[Try the historical replay](https://clavre.xyz/#demo) · [49-second walkthrough](Clavre-demo.mp4) · [Test evidence](evidence/)

A citation can still be accurate even after a revised paper reverses a ranking. Clavre checks the versions named in a research note, retains a finding across sessions and asks before saving a separate review.

## What runs where

The private Fly Sprite runs the Python MCP service, the Box reader, a Fly Automation and SQLite. The public website serves a static replay. It does not expose the owner's MCP or Box connection. Hermes connects via authenticated Fly stdio. The optional Fortytwo Laser Blue integration uses a fixed public example. Its adapter checks the private response against a local public fixture and constructs model inputs from public fields.

The Box pilot supports demo-xlnet.md only. It pins the file version and checks the entire content digest. Changes require reconfirmation. The daily job compares the note with cached historical evidence. It does not discover new arXiv revisions. An owner can approve one new companion via Hermes. Check the destination manually after an ambiguous upload failure. Clavre never overwrites the note.

## Reproduce locally

Use Python 3.14 and Node 22.12 or later. From the project root, install dependencies in a fresh Python environment and run the offline checks.

~~~sh
cd backend
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m clavre_mcp
~~~

The last command starts the local stdio demo. Connect an MCP client and call clavre_verify with example xlnet-mnli-m. Use note_id demo-xlnet.md to include the local synthetic claim. No credentials are needed for this mode.

For the public interface, use npm ci, npm run build and npm test from the root with Chrome installed. The included Playwright live configuration targets the deployed site. The website presents a setup preview. Public OAuth onboarding is not enabled.

## Private pilot

Replace the your-fly-org placeholder and point the Sprite settings in backend/check_private_box.py and backend/chat_hermes.py at your own deployment before running cloud tests. Set up an isolated Box demo account with only the exact fixture, a persistent private Sprite, and a restricted Box connector. Keep the website outside the connector policy. Copy the backend to /home/sprite/clavre/box-v2 and install requirements into /home/sprite/clavre/.venv. Store the numeric Box file ID in ~/.clavre/file-id with mode 0600 in a private 0700 directory. Never commit that file or the SQLite database.

Use the installed Hermes environment and PowerShell 7 from backend. Test-Clavre.ps1 -PrivateBox verify checks the note. The watch action requires interactive approval. Schedule python -B -m clavre_mcp.box in the backend directory with the Sprite virtual environment. The status action retrieves the saved review. Only export enables the companion confirmation flow. See [operations](backend/BOX-PRIVATE.md). In the Hermes Python environment, chat_hermes.py --box --report new.txt runs the conversation with a simulated model. Add --live --prompt-key for one paid call sequence.

## Historical controls

[Transformer v1](https://arxiv.org/pdf/1706.03762v1), [v5](https://arxiv.org/pdf/1706.03762v5) and [v7](https://arxiv.org/pdf/1706.03762v7) illustrate an internal inconsistency. To regenerate the cached scores, install pdfplumber 0.11.9 separately and run python -m clavre_mcp.transformer PATH from backend with the PDFs named v1.pdf, v5.pdf, v7.pdf. Digests must match before parsing. Both v5 and v7 give EN–FR 41.8 in the abstract and Table 2 versus 41.0 in section 6.1. The unchanged EN–DE result is 28.4. The private server supports transformer-v1-v7 and transformer-v5-v7.

January 1 evidence documents an on-demand Fly Automation run while Hermes was closed. The first clock-triggered check was scheduled for January 2 at 08.00 Asia/Jakarta. The public walkthrough uses actual screens and condensed test results. The domain folder contains deployment templates. Set the Fly app name and web Sprite hostname before deployment. Set NEXT_PUBLIC_CLAVRE_REPO=https://github.com/0xfani/clavre at build time to display the repository link.
