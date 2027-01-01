# Box connector · private pilot

Use a dedicated test account. The Box OAuth grant may cover all accessible files. Restrict the Fly connector to a private Sprite using both a name prefix and a required label. Never authorize the public web Sprite. Keep Fly credentials outside the repository.

1. Set up the [private backend](../README.md#private-pilot). Replace the placeholder your-fly-org in the relevant client scripts. Upload only fixtures/demo-xlnet.md to your test account. Preserve the exact bytes and LF line endings.
2. Bind the numeric Box ID outside the source tree in ~/.clavre/file-id on the private Sprite. Use PowerShell 7 from the backend directory with Hermes installed and Fly authenticated.
3. Run ./Test-Clavre.ps1 -PrivateBox verify to check the pinned note. The watch action requires explicit approval. Schedule the worker separately and check the status action in a fresh session.
4. Use ./Test-Clavre.ps1 -PrivateBox export only to create Clavre-XLNet-review.md after reviewing the Hermes prompt. If an upload result is uncertain, inspect the destination before taking further action. The worker never uploads.
5. Pause the Fly Automation to stop scheduled wakeups. The MCP tool clavre_unwatch stops monitoring. To revoke access entirely, remove the Sprite from the connector policy.

The older -BoxFileId smoke test uses an isolated test Sprite and does not start a watch. Use only a test file and keep the ID out of reports.
