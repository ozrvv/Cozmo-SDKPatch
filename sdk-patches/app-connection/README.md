# ozrvv Cozmo SDK Patch: App Connection

This is the compatibility patched Anki SDK path.

## How It Connects

Computer Python script -> patched Anki SDK -> USB phone bridge -> Cozmo app -> Cozmo.

Use this version when you want the normal Anki SDK behavior, including
`say_text`, and you are okay using the Cozmo mobile app in SDK mode.

## Setup

Install the project first:

```bash
./install.sh
```

Then check the app-connection backend:

```bash
ozcozmo doctor
```

## Examples

```bash
ozcozmo say "hello from ozrvv"
ozcozmo drive --distance 100 --speed 50
ozcozmo turn --degrees 90
ozcozmo run examples/say.py --text "custom script"
```

## What Was Patched

The bundled Anki SDK is patched so newer Cozmo app builds that report a newer
CLAD/build version do not immediately fail the SDK handshake.
