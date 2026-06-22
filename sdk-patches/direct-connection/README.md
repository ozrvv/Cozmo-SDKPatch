# ozrvv Cozmo SDK Patch: Direct Connection

This is the no phone app path run by PyCozmo.

## How It Connects

Computer Python script -> PyCozmo direct Wi-Fi engine -> Cozmo.

Use this version when you do not want to use the Cozmo mobile app or a USB phone
bridge. Your computer still has to join Cozmo's Wi-Fi network.

## Setup

Install the project first:

```bash
./install.sh
```

Then check the direct backend:

```bash
ozcozmo direct doctor
```

Wake Cozmo on his charger, raise and lower the lift to show the Wi-Fi password,
then join Cozmo's network:

```bash
ozcozmo direct wifi --ssid "ssid" --password "password-from-cozmo"
```

The `direct wifi` helper is for macOS. On other systems, join Cozmo's Wi-Fi
manually.

## Examples

```bash
ozcozmo direct forward --speed 50 --duration 1
ozcozmo direct turn --degrees 90
ozcozmo direct head --degrees 20
ozcozmo direct lift --height 1
ozcozmo direct lights blue
ozcozmo direct stop
```

## Notes

Direct mode replaces the phone app engine instead of patching it. Movement,
head, lift, lights, and animations are the first-class direct commands. The
Anki SDK `say_text` path only works in the app connection version.
