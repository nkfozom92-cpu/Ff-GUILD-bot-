ZEXISTEY - partial repair / local diagnostics
Original source attribution retained in BRANDING.txt.

Install from Termux (ZIP in Download):
  pkg update -y
  pkg install -y python unzip clang make rust libffi openssl pkg-config
  termux-setup-storage
  mkdir -p ~/ZEXISTEY_fixed
  unzip -o /sdcard/Download/ZEXISTEY_fixed.zip -d ~/ZEXISTEY_fixed
  cd ~/ZEXISTEY_fixed

Local read-only diagnostic dashboard (no pip dependencies):
  python main.py --dashboard
  Open http://127.0.0.1:20000 in the phone browser.
  Stop with Ctrl+C.

For the original terminal mode, dependencies must be installed separately:
  python -m pip install -r requirements.txt
  python -m compileall -q .
  python main.py

Changes:
- New nickname generators use ZEXISTEY followed by four digits (12 characters).
  Existing saved names are untouched. Game acceptance and uniqueness are unverified.
- Added explicit missing/broken dependency reporting instead of incomplete fallbacks.
- Added separate, read-only, loopback-only diagnostic dashboard. Original login,
  admin and bot-control templates were not included; they are not restored.
- Original engine, accounts and attribution retained; no live game calls were made.

Limitations: original game engine uses disabled TLS verification in several places;
its original web APIs lack consistent access controls. Do not expose these APIs.
Game automation may violate the game's terms. Termux execution and game-server
compatibility have not been verified.
