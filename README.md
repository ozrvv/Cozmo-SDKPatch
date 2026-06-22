# ozrvv Cozmo SDK Patch

An updated, shareable setup for running Cozmo from the terminal.

## Setup

Run this once from this folder:

```bash
./install.sh
```

After setup, use the short `ozcozmo` command for everything.

If your terminal cannot find `ozcozmo`, add this to your shell profile:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

## App Connection

This mode uses the patched Anki SDK through the Cozmo mobile app.

Use this when you want normal Anki SDK features, including `say_text`.

```bash
ozcozmo doctor
ozcozmo say "hello from ozrvv"
ozcozmo drive --distance 100 --speed 50
ozcozmo turn --degrees 90
ozcozmo lift --height 1
ozcozmo head --degrees 20
ozcozmo lights blue
ozcozmo run examples/say.py --text "custom script"
```

## Direct Connection

This mode uses PyCozmo over Cozmo's WiFi and does not need the Cozmo phone app.
Your computer still needs to join Cozmo's WiFi network.

```bash
ozcozmo direct doctor
ozcozmo direct wifi --ssid "ssid" --password "password"
ozcozmo direct forward --speed 50 --duration 1
ozcozmo direct turn --degrees 90
ozcozmo direct head --degrees 20
ozcozmo direct lift --height 1
ozcozmo direct lights blue
ozcozmo direct stop
```

The `direct wifi` helper is for macOS. On other systems, join Cozmo's WiFi
manually and then run the direct commands.

## What Changed

The bundled SDK is Anki's Cozmo Python SDK with a small compatibility patch in
the connection handshake. Current Cozmo app builds can report a newer CLAD/build
version than the public SDK expects. The app connection patch allows that SDK
handshake to continue.

Direct mode is separate. It uses PyCozmo as an alternate direct WiFi backend.

## Project Layout

- `install.sh` - one time installer that adds the short `ozcozmo` command.
- `OzCozmoSDKPatch` - internal bootstrap used by `install.sh`.
- `ozcozmo/` - terminal command package.
- `examples/` - small scripts you can run through `ozcozmo run`.
- `sdk-patches/` - notes and requirements for both connection modes.
- `vendor/cozmo-python-sdk/` - patched SDK source.

## Notes For Sharing

The setup creates `.ozcozmo-venv/` locally and installs dependencies there.
That folder is ignored on purpose, so you can share this project without sending
machine specific environment files.
