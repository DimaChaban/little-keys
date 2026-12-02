# Release procedure

## One-time bootstrap
Run the supplied local setup script on the publisher's Mac. It adds the compressed game 2.0 executable, native launcher source and public publisher key. The RSA private key stays in the publisher's secure local directory and as the encrypted GitHub Actions secret `LITTLE_KEYS_SIGNING_KEY`. Never commit the private key.

The laptop package contains only the public key, base game, launcher and URL configuration. Use the launcher for all future starts. Windows 7 SP1 must have functional TLS 1.2 and trusted roots; do not disable certificate validation.

## Subsequent release
1. Replace `game/LittleKeys.zip` with a ZIP containing a compatible 32-bit Windows 7 executable named `LittleKeys.exe` at its root. Verify it before committing.
2. Run the **Publish signed Little Keys update** workflow from main with an increasing integer version (201, 202, etc.).
3. Verify that the published release contains `latest.txt` and the matching `game-000000NNN.exe`. The workflow signs the manifest, verifies the publisher key, and publishes the release only after both assets are uploaded.
4. The laptop launcher checks at start, stages a valid signed download while the game is open, and applies it on the next launch. If the network fails, it keeps playing the installed game.

The first release v201 is an update-path smoke test of the existing game 2.0 binary, not a feature update. No live Windows 7 verification has been completed. The old game source is not available, so this pipeline packages and signs prebuilt binaries; it does not yet build the full game from source.
