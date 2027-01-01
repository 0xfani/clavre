# Optional private pilot with Box and Fly Sprites

[Start with the local setup](../README.md#connect-hermes-locally). Only continue if you want your own cloud deployment. Commands below assume PowerShell 7.4+, a local Hermes installation, an authenticated [Fly CLI](https://docs.fly.io/flyctl/install/) and a new private persistent Linux Sprite named `clavre-agent` with Python 3.14 and venv. Check your usage limits before starting. Fly usage and model requests may incur charges.

## 1. Restrict the connector

1. Use an isolated Box test account. Upload only [demo-xlnet.md](fixtures/demo-xlnet.md) from the clone, unchanged. A shared folder alone does not restrict the OAuth grant.
2. In Fly, create or select your private Sprite. Keep its URL private and give it a unique label such as `purpose:research-demo`.
3. In Sprites → Connectors, connect Box. Require both the name prefix `clavre-agent` and that label. Leave **Allow all sprites** off. Check that only your intended Sprite is authorized. Review the broad read/write grant before accepting it.
4. In the local `backend` folder replace `your-fly-org` in `check_private_box.py` with your organization slug. Use the same name and organization in all commands. Keep account-specific changes out of public commits.

## 2. Install on a fresh Sprite

Run from the local backend directory. Only the server, probe and public fixtures are copied. The web app stays separate.

~~~powershell
$org = 'your-fly-org'
$sprite = 'clavre-agent'
$target = @('-o', $org, '-s', $sprite)
fly sprites info @target
fly sprites exec @target --no-port-forward -- python3 --version
tar -cf - clavre_mcp box_probe.py fixtures requirements.txt | fly sprites exec @target --stdin --no-port-forward --timeout 300s -- sh -ec 'umask 077; mkdir -p /home/sprite/clavre/box-v2; cd /home/sprite/clavre/box-v2; tar xf -; python3 -m venv ../.venv; ../.venv/bin/python -m pip install -r requirements.txt'
~~~

Stop if any step fails. Open the uploaded file in Box. Enter only the digits after /file/ when prompted. The binding stays in the private home directory.

~~~powershell
$id = Read-Host 'Numeric Box file ID'
if ($id -notmatch '^[1-9][0-9]{0,24}$') { throw 'Expected digits only' }
$id | fly sprites exec @target --stdin --no-port-forward -- sh -ec 'umask 077; mkdir -p ~/.clavre; set -C; tr -cd 0-9 > ~/.clavre/file-id'
pwsh -File ./Test-Clavre.ps1 -PrivateBox verify
~~~

Expect a pinned version and a matching 220-byte digest. A mismatch blocks analysis. The client scripts use Hermes Desktop’s Windows Python runtime. If discovery fails, confirm Hermes Desktop is installed and `hermes.exe` is on PATH.

## 3. Connect Hermes Desktop

Keep your local replay under `clavre`. Register the remote backend under a separate name from the same PowerShell shell. Select only **clavre_status**, **clavre_changes** and **clavre_verify** for everyday chat. Never send private documents to a model without reviewing the provider’s data handling.

~~~powershell
$fly = (Get-Command fly.exe).Source
hermes mcp add clavre-box --command "$fly" --args sprites exec -o "$org" -s "$sprite" --no-port-forward --stdin --timeout 180s --dir /home/sprite/clavre/box-v2 -- /home/sprite/clavre/.venv/bin/python -B -m clavre_mcp --box
hermes mcp test clavre-box
~~~

Restart Desktop and open a new chat. Ask “Use the clavre-box server to call clavre_verify with example xlnet-mnli-m and note_id demo-xlnet.md.” Look for `source=sprites_box` and `version_pinned=true`. If the session times out, reconnect and try a new chat.

## 4. Approve a watch and schedule it

Approve only after checking the displayed baseline. Use a unique automation name. Run these commands once.

~~~powershell
pwsh -File ./Test-Clavre.ps1 -PrivateBox watch
fly sprites automations create @target box-daily --cron '0 8 * * *' --timezone Asia/Jakarta --exec --after sleep_if_woken --timeout 60s -- /bin/sh -ec 'cd /home/sprite/clavre/box-v2 && exec /home/sprite/clavre/.venv/bin/python -B -m clavre_mcp.box'
fly sprites automations get @target box-daily
~~~

The worker runs at 08:00 Jakarta time. For an optional immediate check run `fly sprites automations run @target box-daily` once. Check the last run exit code with the get command, then open a new session. The worker compares the same pinned note to historical evidence. It cannot discover new papers or upload files.

## 5. Review, export or stop

~~~powershell
pwsh -File ./Test-Clavre.ps1 -PrivateBox status
~~~

Check the last success time and any errors. If you want a separate companion, run `pwsh -File ./Test-Clavre.ps1 -PrivateBox export` and review the confirmation. Only this flow enables the creation of Clavre-XLNet-review.md. Inspect Box manually after an ambiguous upload failure.

Pause wakeups with `fly sprites automations pause @target box-daily`. To stop the watch itself, enable clavre_unwatch for a trusted session and confirm your watch ID. Revoke the connector in Fly to remove Box access. Never commit the binding, SQLite database or reports.
