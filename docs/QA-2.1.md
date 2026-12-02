# Little Keys 2.1 QA

## Completed
- Local Clang/LLD cross-build: PE32 x86, Windows GUI subsystem 6.1, under the 96 MiB updater limit.
- Native C game logic compiled on Linux with mocked Win32 API, simulated clock, AddressSanitizer and UndefinedBehaviorSanitizer: 49,352 assertions, zero failures after fixes. Includes 10,000 random key inputs, 200 held-key repeats, mode switching, all 18 transport frames, key labels (English and simulated Ukrainian), F5 exit, mute, pause, timer, counting, piano, matching, bubbles, drawing storage bounds and lazy asset loading. Assertions include individual waveform samples and range checks; these are not 49,352 independent test cases.
- Final PE resources: 141 unique valid 800x480 indexed bitmap resources, IDs 1000–1140; ZIP integrity passed.
- Publisher format and signature checked with a temporary RSA key; version, signature and hash tampering rejected by independent cryptographic verification. This does not test the actual Windows launcher/network end to end.

## Fixed
- Modifier released before intercepted key could leave that key stuck (commit dec3141).
- Incorrect matching answer for star; unrelated key could count as a successful answer; corrected mouse hit areas and bubble artwork indexing (commit f2ed5b8).

## Release gate / outstanding
- No real Windows 7 or Wine runtime available in the local test environment. Actual UI rendering, audio playback, system hotkeys, real hardware performance, GitHub HTTPS/TLS and update installation are NOT verified.
- No automatic release published. Windows smoke workflow can be run on a modern hosted Windows runner; that still does not establish Windows 7 compatibility.
- Local rebuilt QA executable SHA-256: 552a3cc1c71837e2654c6540cda2c9048ff42274de6c19ee9a2b8665063e5f5b.

## 2.1.1 final bootstrap QA
- Re-ran the mocked native game test suite with ASan/UBSan: 49,358 checks, zero failures. New checks confirm Q alone, Ctrl+Q and Shift+Q do not exit; both Ctrl+Shift+Q and Ctrl+Shift+F5 exit, including when paused.
- Recompiled game and launcher for PE32 x86 GUI subsystem 6.1. Verified ZIP integrity and the embedded public key's Git blob SHA matches the repository. Baseline 211 guards against installing earlier releases; this is a code-level check, not an end-to-end network test.
- Final standalone game executable SHA-256: 67db969aea8423e42bbd3bff56ff520e57e27c6a71b14ada933862a2fd2e1791.
- The 2.1.1 package is ready for installation; v211 publishing workflow and real Windows 7 networking still require execution.
