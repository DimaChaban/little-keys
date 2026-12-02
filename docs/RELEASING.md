# Release procedure

## Current bootstrap: 2.1.1 (v211)

Use the final 2.1.1 auto-update ZIP, containing LittleKeys.exe, LittleKeysLauncher.exe, publisher-key.bin, update-url.txt and README.txt. The launcher is compiled with baseline 211. The public key matches the existing repository key. Do not generate a replacement key or rerun the original 2.0 bootstrap script. Keep the existing private key backed up securely. The GitHub Actions secret LITTLE_KEYS_SIGNING_KEY must correspond to this public key.

Extract the ZIP into a fresh user-writable folder on the Windows 7 SP1 laptop. Always run LittleKeysLauncher.exe and replace any old startup shortcut with one pointing to the new launcher. Exit via Ctrl+Shift+Q or Ctrl+Shift+F5. No administrator rights needed.

## Publish the first current release

Run the manually triggered **Publish signed Little Keys update** workflow from main with version 211, unless v211 already exists. On a Mac with GitHub CLI:

```sh
gh workflow run release.yml --repo DimaChaban/little-keys --ref main -f version=211
gh run list --repo DimaChaban/little-keys --workflow release.yml --limit 3
gh release view v211 --repo DimaChaban/little-keys
```

The workflow builds the game from source, signs the manifest with the existing key and publishes the release after uploading both assets. Do not use v201 for new installations; it is the legacy 2.0 smoke test.

For subsequent releases, commit the source changes, run the preview workflow and inspect the results, then publish with a strictly increasing version (212, 213, etc.). No manual game ZIP replacement is needed for versions above 201. The laptop checks at startup, downloads a verified update while the game runs, and stages it for the next launch. See update-status.txt in the game folder for diagnostic status. A full update downloads the raw EXE (about 54 MB in 2.1.1). Windows 7 SP1 must have functional TLS 1.2 and trusted roots; do not disable certificate validation. Real Windows 7 execution and live update installation remain unverified.
