---
name: ayn-thor-setup
description: Set up or troubleshoot an Ayn Thor dual-screen Android handheld over adb with Cocoon and RetroArch. Use for copying games, installing RetroArch cores, black screens on launch, Cocoon platform and rescan problems, controlling both screens, checking PS1 disc images, and safe duplicate cleanup.
---

# Ayn Thor setup

Read `README.md` in this folder for commands, tables and background. This file is the procedure.

## Rules

- Treat the user's game archive as read-only unless they say otherwise.
- Get approval before deleting. Check each file against the archive first.
- Get apps from their official sources. Apply firmware only through the device's own updater.
- Tell the user before you drive the screen, and when it's safe to unplug.
- Don't use the Thor's built-in root service (`PServerBinder`) unless the user agrees. Prefer each app's own setup.
- Keep API keys, serial numbers and network paths out of anything you publish.

## Procedure

For a new device, check whether a released version of [tShop](https://github.com/tshop-app/tshop) can set up the emulators, and offer it to the user. Don't reinstall emulators that are already configured.

1. **Connect.** Confirm `adb devices` shows `device`. Record the screen timeout and stay-awake values, then extend them.
2. **Find the displays.** Get logical IDs from `dumpsys activity activities` for `input`, and physical IDs from `dumpsys SurfaceFlinger --display-id` for `screencap`. Take a screenshot of each screen to confirm.
3. **Copy games** into Cocoon's folder names before Cocoon's first run. Check for accidental nesting, and compare counts and sizes.
4. **Install cores** in RetroArch with Online Updater > Core Downloader. Submit searches with Enter. Never sideload cores to shared storage.
5. **Add platforms** in Cocoon and confirm each folder and player. Then rescan and check the counts.
6. **Finish each standalone emulator's own setup:** BIOS, games folder, controls, and touch buttons hidden. NetherSX2 and Azahar both start with no controls mapped.
7. **Test.** Launch one game per system from Cocoon. For each emulator, also make a save, force-stop, reopen and confirm it loads, then note where the file is. Take several screenshots and confirm which display it opened on.
8. **Clean up and scrape.** Remove approved duplicates, rescan, then scrape.
9. **Finish.** Back up, turn off debug logging, restore the screen settings, and report what you did and didn't test.

## Black screen

1. Confirm the game file exists.
2. Turn on RetroArch file logging with `frontend_log_level = "0"`.
3. Launch directly with `am start`.
4. Read the log:
   - `is not a file, core name or directory`: the core is missing. Install it with Core Downloader.
   - `not found in the app's own folders`: the location was refused. See RetroArch issue #20131.
   - `Loading dynamic libretro core from`: the path was accepted. Check the game file and BIOS next.
5. Fix it, retest directly, then retest from Cocoon.
6. Restore the logging settings.

Don't pick a cause from the symptom alone. A missing core and issue #20131 look the same on screen.

## Driving the screen

- Always pass `-d` to `input`.
- Take a new screenshot after every tap that could move something.
- Read screenshots as images. Avoid OCR for icon grids.
- Check that a game is in front before sending gamepad keys.

## PS1 images

Run `python scripts/check_ps1_images.py <folder>`. It only reads files. Treat its output as things to check, then boot the game to confirm.

Count the discs of every multi-disc game against its source, and write one `.m3u` per game before the user starts playing. Set SwanStation to the software renderer for all games. See "PlayStation discs" in the README.

## Handoff

If the job runs long, keep a file with the current state and next step. Mark each finding as **verified** or **suspected**, with the evidence.
