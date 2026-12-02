# Little Keys

A calm offline keyboard-and-mouse game for toddlers. Target: Windows 7 SP1, x86, 2 GB RAM. No telemetry or administrator rights.

## Updates

The launcher uses `https://github.com/DimaChaban/little-keys/releases/latest/download/`. A release contains a signed `latest.txt` manifest and a versioned `game-000000NNN.exe`. The launcher verifies RSA-2048/SHA-256 before staging an update for the next launch. Keep the signing private key outside this repository; only its public key goes on the laptop.

The initial game 2.0 is a prebuilt executable (its original source is currently unavailable). The launcher source and publishing tools are maintained separately. Never commit signing keys or credentials. See `publisher/` and the release workflow once configured.

No release has been verified on Windows 7 yet. HTTPS/TLS 1.2 and current trusted root certificates are required for updates; offline play remains available.
