# Little Keys

A calm offline keyboard-and-mouse game for toddlers. Target: Windows 7 SP1, x86, 2 GB RAM. No telemetry or administrator rights.

## Little Keys 2.1.1 (v211)

Dark design, 10 modes, 18 vehicle illustrations, and visible key labels. Parent exit: Ctrl+Shift+Q or Ctrl+Shift+F5. The initial laptop ZIP includes the game, launcher, public publisher key and update URL. Extract everything to one writable folder and always start LittleKeysLauncher.exe.

## Updates

The launcher uses `https://github.com/DimaChaban/little-keys/releases/latest/download/`. Each release contains a signed `latest.txt` manifest and a versioned `game-000000NNN.exe`. The current bootstrap baseline is 211; only newer versions can be installed. The launcher verifies RSA-2048/SHA-256 before staging an update for the next launch. Keep the signing private key outside this repository; only its public key goes on the laptop.

The 2.1.1 game source is in `src/`. The immutable legacy 2.0 binary supplies the original artwork for the asset generator. See [release instructions](docs/RELEASING.md). No live Windows 7 test has been completed. HTTPS/TLS 1.2 and trusted root certificates are required for updates; offline play remains available.
