# Setting up an Ayn Thor with a coding agent

What we learned having an AI agent set up an [Ayn Thor](https://www.ayntec.com/), a dual-screen Android handheld, from a Windows PC over `adb`. It covers the parts that went wrong, how to recognize them, and what fixed them.

It doesn't replace the community guides. For choosing emulators and general setup, start with these:

- [Cocoon documentation](https://cocoon-shell.com/wiki/getting-started) for the launcher used here
- [handholder](https://github.com/viticci/handholder), an agent skill for Android handhelds that we relied on for Cocoon
- Retro Game Corps and RetroHandheldHQ for Thor and dual-screen guides
- [tShop](https://github.com/tshop-app/tshop), an app store for the Thor and other Android handhelds; see [Consider tShop](#consider-tshop)

**Using an agent?** Point it at [SKILL.md](SKILL.md).

**Tested on:** one Ayn Thor (Android 13, not rooted), Cocoon beta 3.13, and RetroArch 1.22.2 nightly built December 23, 2026. Menus, display IDs and app behavior may differ on other versions.

## Contents

- [The short version](#the-short-version)
- [Connect and stay connected](#connect-and-stay-connected)
- [Install the apps](#install-the-apps)
- [Consider tShop](#consider-tshop)
- [Copy the games](#copy-the-games)
- [Install RetroArch cores](#install-retroarch-cores)
- [Set up Cocoon](#set-up-cocoon)
- [Set up DS and 3DS](#set-up-ds-and-3ds)
- [Set up PS2](#set-up-ps2)
- [Dreamcast and PSP](#dreamcast-and-psp)
- [Control both screens](#control-both-screens)
- [Fix a black screen](#fix-a-black-screen)
- [PlayStation discs](#playstation-discs)
- [Remove duplicates safely](#remove-duplicates-safely)
- [Back up](#back-up)
- [Before you unplug](#before-you-unplug)
- [Lessons for agents](#lessons-for-agents)
- [What we didn't test](#what-we-didnt-test)

## The short version

1. Install the emulators and Cocoon from their official sources.
2. Copy games into folders named the way Cocoon expects, such as `snes` and `psx`.
3. Install RetroArch cores **from inside RetroArch**. A plain `adb push` can't put them where they need to go.
4. Add each platform in Cocoon, then rescan. A rescan alone can skip platforms you haven't added.
5. Launch one game per system **from Cocoon** before you scrape artwork or delete anything.

## Connect and stay connected

Turn on USB debugging, plug in, and approve the prompt on the Thor. `adb devices` should show `device`.

**If it shows `offline`:** ours dropped partway through setup. Restarting the `adb` server and reconnecting didn't help, even though Windows still saw the device. It came back once someone was at the Thor. Wake it, unlock it, replug it, and look for a debugging prompt. An agent may not be able to fix this remotely, so save progress as you go.

**Keep the screen awake during setup.** When the screen slept, our screenshots came back blank and the agent thought menu items were missing. Record the current values first so you can put them back:

```sh
adb shell settings get system screen_off_timeout
adb shell settings get global stay_on_while_plugged_in

adb shell settings put system screen_off_timeout 1800000
adb shell settings put global stay_on_while_plugged_in 3
```

## Install the apps

| App | Used for | Where we got it |
|---|---|---|
| Cocoon | Launcher | [CocoonFE releases](https://github.com/KansoMirai/CocoonFE) |
| RetroArch (64-bit) | Most systems | [libretro buildbot](https://buildbot.libretro.com/) |
| Flycast | Dreamcast | [Flycast releases](https://github.com/flyinghead/flycast) |
| PPSSPP | PSP | [ppsspp.org](https://www.ppsspp.org/) |
| NetherSX2 | PS2 | [NetherSX2-classic releases](https://github.com/Trixarian/NetherSX2-classic) |
| WatermelonDS | Nintendo DS | [WatermelonDS releases](https://github.com/SapphireRhodonite/WatermelonDS) |
| Azahar | Nintendo 3DS | [Azahar releases](https://github.com/azahar-emu/azahar) |

NetherSX2 uses AetherSX2's package name, `xyz.aethersx2.android`, so Cocoon calls it AetherSX2. Open each app once before configuring it.

Apply firmware only through the Thor's own updater.

## Consider tShop

[tShop](https://github.com/tshop-app/tshop) installs and updates handheld apps, including Cocoon, RetroArch, PPSSPP and many dual-screen apps. It doesn't provide games.

Its `main` branch can also set up emulators as it installs them: game folders, BIOS files, controls, and a starter set of RetroArch cores. That covers much of this guide. As of January 1, 2027, it wasn't in a release yet (the latest was v0.6.1), and [its testing was still in progress](https://github.com/tshop-app/tshop/issues/151). Check the release notes for auto-configuration before relying on it.

We read the code but haven't run it. From the code:

- **It's meant for new installs.** Updating an app leaves its settings alone.
- **Don't reinstall a RetroArch you've already set up** just to get this. It writes a new `retroarch.cfg`. Back up first if you do.
- **Cocoon's TurboGrafx-16 core and folder names are covered** on `main` since December 31, 2026. Releases up to v0.6.1 don't have this.
- **It doesn't set a PS1 renderer** ([reported](https://github.com/tshop-app/tshop/issues/170)). See [Black boxes, missing textures or lines](#black-boxes-missing-textures-or-lines).
- **You still need to set up Cocoon** and add your platforms.

## Copy the games

### Use Cocoon's folder names

Cocoon identifies a system by its folder name. These are from the [official list](https://cocoon-shell.com/wiki/compatibility):

| System | Folder | System | Folder |
|---|---|---|---|
| NES | `nes` | Genesis | `genesis` |
| SNES | `snes` | Master System | `mastersystem` |
| Nintendo 64 | `n64` | Game Gear | `gamegear` |
| Game Boy | `gb` | Dreamcast | `dreamcast` |
| Game Boy Color | `gbc` | Neo Geo | `neogeo` |
| Game Boy Advance | `gba` | TurboGrafx-16 | `tg16` |
| PlayStation | `psx` | PlayStation 2 | `ps2` |
| PSP | `psp` | Sega 32X | `sega32x` |
| Nintendo DS | `nds` | Nintendo 3DS | `n3ds` |

Set the names **before** opening Cocoon. We renamed `PS1` to `psx` afterward, and Cocoon kept looking in the old folder.

Wait for the copy to finish, too. Cocoon's first-run setup only found one system because the rest were still copying.

### Copying problems we hit

- **Extra nested folder.** `adb push folder /sdcard/ROMs/psx` creates `psx/folder` if `psx` already exists. Push to a path that doesn't exist yet, or use `folder/.` as the source.
- **Renames that only change case fail.** `mv PS2 ps2` gave "Invalid argument". Go through a temporary name: `mv PS2 tmp_ps2 && mv tmp_ps2 ps2`.
- **Leftovers in game sets.** Ours included nested folders, text files and a Windows emulator. Clean the copy on the Thor, not your archive.
- **32X games mixed in with Genesis.** Genesis Plus GX doesn't run `.32x` files. They belong in `sega32x`, with a core that supports 32X. We moved ours there, installed PicoDrive, added Sega 32X in Cocoon and rescanned.

Copying ran at about 30 to 36 MB/s over USB, or roughly half an hour for 60 GB.

## Install RetroArch cores

RetroArch needs a "core", a plug-in for each system. **Install them inside RetroArch:** Online Updater > Core Downloader.

| System | Core we used |
|---|---|
| Genesis, Master System, Game Gear | Genesis Plus GX |
| SNES | Snes9x |
| NES | Nestopia (Cocoon's default) or FCEUmm |
| Game Boy, Game Boy Color | Gambatte |
| Game Boy Advance | mGBA |
| Nintendo 64 | Mupen64Plus-Next GLES3 |
| TurboGrafx-16 | Beetle PCE FAST |
| Neo Geo | FinalBurn Neo |
| PlayStation | SwanStation |
| Sega 32X | PicoDrive |

Match the core to the player Cocoon shows for that platform. Similar names are easy to confuse: Snes9x has several older versions, and Genesis Plus GX has a "Wide" one.

### Why `adb push` doesn't work

Cocoon tells RetroArch to load cores from RetroArch's private folder:

```
/data/data/com.retroarch.aarch64/cores/
```

A normal `adb` shell can't write there. We copied cores to `/sdcard/RetroArch/cores` instead. They looked installed, but Cocoon's launches never used them, and games opened to a black screen.

Pointing RetroArch at the shared folder isn't a way around it. Since November 7, 2026, RetroArch builds [refuse cores outside the app's own folders](https://github.com/libretro/RetroArch/commit/d94f129883).

### The Thor's built-in root service

The Core Downloader isn't the only possible route. According to [tShop's research](https://github.com/tshop-app/tshop/blob/main/specs/97-ayn-root-research.md), stock Thor firmware has a service called `PServerBinder` that runs commands as root for any app that asks. tShop uses it to put cores in the private folder. We didn't know about it during our setup and haven't tested it.

We still suggest the Core Downloader. It's RetroArch's own method, and a mistake made as root can break an app or lose data.

**This is also a security risk.** If any app can use the service, any app you install could take full control of the device. Only install apps you trust.

### If an agent is driving the Core Downloader

- Type the search, then **press Enter** (`input -d 0 keyevent 66`). Until you do, the search box is still open and taps on results do nothing.
- Take a screenshot and check the exact row before tapping.
- A checkmark on the row means the core is installed.
- Searching for `Snes9x)`, with the closing bracket, shows only the current version.

## Set up Cocoon

### Add platforms, then rescan

These are separate steps. In Cocoon 3.13:

1. Go to **Settings > Library & data > Platforms**.
2. Tap the round button at the top right to open **Add platforms**. handholder documents the `Y` button on Library & data as another way in.
3. Tap each system you want. You can choose several. A checkmark shows what's selected, and systems you've already added stay checked.
4. Tap the confirm button in the title bar. Cocoon finds the matching folder and suggests a player.
5. Check the folder and player for each one.
6. Go to **Library & data > Rescan games** and start the scan.

Read the result. The added and removed counts should match what you changed. We couldn't find a way to start a rescan over `adb` without using the screen.

Watch for near-matches: we first added "Super Nintendo Entertainment System MSU-1" instead of plain SNES.

### Check the real state in Cocoon's files

| File | What it tells you |
|---|---|
| `/sdcard/Cocoon/cocoon-database-log.txt` | Game and folder counts; whether a change was saved |
| `/sdcard/Cocoon/scan_debug.log` | What the scanner found |
| `/sdcard/Android/data/rip.moth.cocoonshell/files/scrape_reports/` | Scraping results |

These caught a case where the screen showed a new NES player but Cocoon hadn't saved it. We kept the default player and installed its core.

### Scrape last

Scrape after the final rescan and cleanup. LaunchBox, IGDB and HowLongToBeat needed no account. SteamGridDB needs an API key and ScreenScraper needs an account. We found no TheGamesDB option.

About 8,700 games took several hours and 4.7 GB. After a small rescan, Cocoon offers to scrape only the new games; 119 took under ten minutes. If you start from the Scrape page instead, check **Platform filter** and **Scrape type** first. Ours was set to redo everything.

## Set up DS and 3DS

These systems use both of the Thor's screens, with touch on the bottom one. We nearly finished without them, so put them on the list from the start.

**DS: WatermelonDS 0.8.1**

1. Open it and choose your `ROMs/nds` folder when it asks.
2. Launch a game. It used both screens with no other setup.
3. Check **Settings > Input > Key mapping**. It assumes an Xbox layout, so on a Thor with Nintendo-style buttons, A/B and X/Y come out swapped. Clear each one with its X before setting it, or it adds a second button instead.

**3DS: Azahar 2127.1.1**

1. During setup, allow file access, then choose a data folder (we used `/sdcard/Azahar`) and your `ROMs/n3ds` folder. Android won't let you pick the top level of storage. We skipped the notification, microphone and camera permissions.
2. Close Azahar and set these in `config/config.ini`, inside the data folder:

   ```
   layout_option = 1
   enable_secondary_display = 1
   secondary_display_layout = 2
   ```

   That puts the 3DS top screen on top and its touch screen below. With `layout_option = 2`, the top screen also shows a small copy of the bottom one.
3. Map the controls in its settings. Ours started out blank.
4. Hide the touch buttons: press Back in a game, then **Overlay Options > Show Controller Overlay**.

Then [add both platforms in Cocoon](#add-platforms-then-rescan) and rescan. Cocoon chose the right emulator for each.

### 3DS microphone popups

Super Mario 3D Land asks for the microphone at startup. If you say no, Azahar shows a second popup. To turn the microphone off, close Azahar and set `input_type = 1` in `config.ini`. Games that use the microphone will need it back on.

### 3DS games with a broken icon

Azahar only runs decrypted games. If a game shows a broken icon and won't start, check its header before assuming the file is bad.

Fifty of our 51 games were already decrypted, but their headers still said "encrypted". The log only said `Failed to determine system mode (Error 8)`. The hashes stored in each game matched its contents, which proved that only the label was wrong. Setting the "no encryption" flag (`0x04` in the last byte of the NCCH flags, at offset `0x18F`) in a copy fixed it.

This doesn't decrypt anything. If the hashes don't match, leave the file alone.

## Set up PS2

NetherSX2 has a setup wizard, and PS2 games won't start until it's done. Opening the app once isn't enough.

1. Copy your PS2 BIOS to `/sdcard/Android/data/xyz.aethersx2.android/files/bios/`. The wizard then lists it, so you can skip the file picker.
2. Go through the wizard: keep **Optimal/Safe**, select the BIOS, and add your `ROMs/ps2` folder.
3. Open **Controller Settings > Controller Port 1 > Automatic Mapping** and choose **Odin Controller**, which is the Thor's built-in controls. Ours started out blank.
4. In the **Touchscreen** tab, set **Touchscreen Controller View** to **None** to hide the touch buttons.

Keep BIOS files out of `ROMs/ps2`. Cocoon listed ours as games.

## Dreamcast and PSP

Both started from Cocoon without extra setup. Flycast ran Crazy Taxi 2 without a BIOS, and its controls were already mapped. We couldn't copy a BIOS into its data folder with adb ("Permission denied").

**PSP saves:** PPSSPP asks where to keep its data the first time it runs. Choose **Create or Choose a PSP folder** and pick a normal folder, not **Use App Private Data**, which is deleted if you uninstall PPSSPP. We used `Documents`, so saves are in `/sdcard/Documents/PSP/SAVEDATA`, where adb can copy them. To check yours, open **Settings > System > Memory Stick folder**.

An earlier version of this guide said PPSSPP's saves couldn't be backed up. That was wrong. We had looked in the wrong folder.

## Control both screens

**Button presses go to the screen you touched last.** If a game ignores the buttons, tap the top screen. Agents hit this often, because launching a game from Cocoon means tapping the bottom one. Check with `adb shell "dumpsys input | grep FocusedDisplayId"`; the top screen is 0.

The top screen is Android's main display. Cocoon shows its grid on the bottom one, so an agent needs to see and tap both.

**Input and screenshots use different display numbers.**

| | Top | Bottom |
|---|---|---|
| Size | 1920 x 1080 | 1240 x 1080 |
| Tap | `input -d 0 tap X Y` | `input -d 4 tap X Y` |
| Screenshot | `screencap -p /sdcard/top.png` | `screencap -d <physical-id> -p /sdcard/bottom.png` |

Find your own numbers:

```sh
adb shell "dumpsys activity activities | grep -E 'Display #|topResumedActivity'"
adb shell dumpsys SurfaceFlinger --display-id
```

The first gives the short IDs for `input`. The second gives the long IDs for `screencap`.

- **Always pass `-d` to `input`.** Without it, taps can go to the wrong screen.
- **`screencap -d 0` gave us an empty file.** It wants the long physical ID.
- **On Windows, save the screenshot on the device and `adb pull` it.** Redirecting it with `>` in PowerShell corrupted the image.
- **`uiautomator dump` failed in Cocoon.** It worked at times in Android's folder picker, but also hung. Use screenshots.
- **Use a model that can see images.** We lost hours to OCR on a launcher that is mostly icons. With a vision model, the same menus took minutes.
- **Cocoon's grid moves the selected icon.** The first tap selects and may scroll the grid. Take another screenshot before the second tap.
- **Some buttons need two taps.** The first may only highlight the button. Check that the action really happened.
- **Swipe distances vary.** Scroll, look, and repeat instead of counting swipes.
- **Send Start only when a game is in front.** In Cocoon, `keyevent 108` opens a menu instead.

### RetroArch button shortcuts

These let you save, load and quit without the touch menu. Close RetroArch, back up `/sdcard/Android/data/com.retroarch.aarch64/files/retroarch.cfg`, then change these lines in it:

```
input_enable_hotkey_btn = "109"
input_save_state_btn = "103"
input_load_state_btn = "102"
input_exit_emulator_btn = "108"
```

- **Select + R1:** save state
- **Select + L1:** load state
- **Select + Start, twice:** quit. RetroArch asks for the second press to prevent accidents.

We tested them in one SNES game. The idea and the combinations come from tShop, which follows EmuDeck. A save state is a snapshot, so loading one discards anything since. Keep using the game's own saves too.

### Games opening on the bottom screen

Early on, some games opened on the bottom screen. It didn't happen in our tests after we installed the cores, though we didn't prove the two were connected. If you see it, long-press the app icon and choose **Screen Launch > Top Screen**, the fix the Thor guides give.

RetroArch's touch buttons on the bottom screen are normal.

## Fix a black screen

**1. Launch a game directly**, so the launcher is out of the picture:

```sh
adb shell "am start -n com.retroarch.aarch64/com.retroarch.browser.retroactivity.RetroActivityFuture \
  -a android.intent.action.VIEW \
  -e ROM '/storage/emulated/0/ROMs/snes/Your Game.zip' \
  -e LIBRETRO /data/data/com.retroarch.aarch64/cores/snes9x_libretro_android.so \
  -e CONFIGFILE /storage/emulated/0/Android/data/com.retroarch.aarch64/files/retroarch.cfg"
```

Run `ls` on the game first. We lost time to a test that used a filename that didn't exist. In PowerShell, put the command on one line.

**2. Turn on RetroArch's log.** Force-stop RetroArch, back up `retroarch.cfg`, and set:

```
log_verbosity = "true"
log_to_file = "true"
frontend_log_level = "0"
```

`frontend_log_level` matters. Ours was `31`, which hid everything useful.

**3. Read `/sdcard/RetroArch/logs/retroarch.log`:**

| Message | Meaning | Fix |
|---|---|---|
| `is not a file, core name or directory` | The core isn't installed | Core Downloader |
| `not found in the app's own folders` | RetroArch refused the core's location | Install it with Core Downloader; if it's already there, update RetroArch |
| `Loading dynamic libretro core from` | RetroArch accepted the path and is loading the core | If it's still black, look at the game file or BIOS |

**4. Put the log settings back** to what they were.

"No Core" in RetroArch's title bar only means nothing is loaded right now.

### The bug we wrongly blamed

[RetroArch #20131](https://github.com/libretro/RetroArch/issues/20131) describes the Thor, Cocoon and a black screen. Some builds refused `/data/data/...` paths even when the core was installed. The fix was merged on November 30, 2026 as part of [#20204](https://github.com/libretro/RetroArch/pull/20204).

It matched so well that we called it proven. The log later showed our cores were simply missing. The two problems look the same on screen, and only the log tells them apart.

## PlayStation discs

### Test `.pbp` files before converting them

Cocoon's docs list `.pbp` as supported. Our first scan missed ours, so we converted about 110 games to `.bin`/`.cue`. Cocoon did list the `.pbp` files later, so the conversion may have been unnecessary. The folder we had renamed is a likelier cause, but we didn't prove that. Try a few first.

### If you do convert

We used [PSXPackager](https://github.com/RupertAvery/PSXPackager):

- **It can hang.** One file kept it at full CPU until we stopped it. Set a time limit per file and make the batch resumable.
- **It crashed when its output was redirected.** Run it in a real console window, which can be minimized.
- **"Finished" doesn't mean "works".** Check every result.

### Check the results

[`scripts/check_ps1_images.py`](scripts/check_ps1_images.py) looks for these problems in `.cue`/`.bin` images. It only reads files and needs nothing beyond Python 3.8:

```sh
python scripts/check_ps1_images.py /path/to/psx
```

| Problem | What we saw | Fix |
|---|---|---|
| Disc missing | Final Fantasy VIII lost Disc 4 with no error. The script doesn't check for this | Compare with the number of discs in the `.pbp` |
| Empty `.bin` | Conversion failed quietly | Find a better source |
| Impossible track positions in the `.cue` | One game dropped to the PlayStation's own menu | Keep only the data track; see below |
| CD audio missing | About 16 games are short of music tracks | A complete disc image; the games still have all their data |
| Game data missing | None of ours | Find a better source |
| Wrong name | "Breath of Fire IV" was really III | Compare the disc's serial number; `--all` shows it when it can be read |

If the extra tracks are bogus, a minimal `.cue` looks like this:

```
FILE "Game.bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
```

Four of our games needed this, and all four then booted. **Don't do it to a disc with valid audio tracks**, because it removes the music.

### Black boxes, missing textures or lines

Use SwanStation's software renderer for every PS1 game. With its default OpenGL renderer on the Thor, *Final Fantasy Tactics* showed solid black boxes instead of graphics, and *Mega Man 8* had thin horizontal lines. Software rendering fixed both. Others report similar OpenGL problems ([#178](https://github.com/libretro/swanstation/issues/178), [#175](https://github.com/libretro/swanstation/issues/175)).

Close RetroArch, then change this line in `/sdcard/RetroArch/config/SwanStation/SwanStation.opt`:

```
swanstation_GPU_Renderer = "Software"
```

The file appears after you first run a PS1 game. Software rendering stays at the PS1's original resolution, so you can't upscale. We first fixed only the game where we saw lines, and the owner then found the problem in others. Apply it to all of them.

### Multi-disc games

Without a playlist, RetroArch can only see the disc you opened, so there's nothing to swap to. Create one `.m3u` text file per game, next to the discs:

```
Final Fantasy VIII - Disc 1.cue
Final Fantasy VIII - Disc 2.cue
Final Fantasy VIII - Disc 3.cue
Final Fantasy VIII - Disc 4.cue
```

Then rescan. Cocoon replaced our 18 separate discs with seven games.

To change discs in a game, tap the RetroArch icon on the lower screen, then **Disc Control > Current Disc Index**, and pick the disc. On our December 2026 nightly it's inserted straight away. On stable 1.22.2, choose **Eject Disc** first, then pick the disc, then insert it. That's from RetroArch's code; we only ran the nightly.

Set this up before anyone starts playing. RetroArch names save files after the file you open, so a save made from a single disc won't appear in the playlist version unless you rename it.

**Count the discs after converting.** A `.pbp` can hold up to five. PSXPackager gave us three of the four *Final Fantasy VIII* discs without an error, and we didn't notice until the owner tried to change discs.

## Remove duplicates safely

Our Genesis set had 5,873 files, many of them bad dumps, hacks and alternate versions. We kept one good copy of each game.

In GoodTools names, `[!]` marks a verified good dump. `[b]`, `[h]`, `[a]`, `[p]`, `[f]`, `[t]` and `[T+]` mark bad, hacked, alternate, pirate, fixed, trainer and translated versions. Some hacks use `(Hack)` in the name instead, so check for both.

1. Treat the archive as read-only. Delete only from the handheld.
2. Write out the exact list of files to delete, and get the owner's approval.
3. Confirm every file on the list is in the archive **at the same size**.
4. If you're replacing a file with a converted copy, confirm the copy works first.
5. Delete, then compare the count.
6. Rescan and check that the launcher's numbers match yours.

Our last cleanup removed 211 files, and Cocoon reported exactly 211 removed. We did skip step 4 and only found the bad conversions afterward. The untouched archive is what made that harmless.

**Use LF line endings in the list.** With Windows line endings, `rm` looked for names that didn't exist and deleted nothing.

## Back up

- **Cocoon:** Settings > Library & data > Backup. It saves to `/sdcard/Cocoon/backups/`. Pull it to your PC, and make a new one after big library changes. Check that a new folder appeared; our first tap only highlighted the button. Each backup's `manifest.json` lists sizes and SHA-256 checksums for its main data files, so you can verify the copy.
- **Artwork isn't included.** It's in `/sdcard/Cocoon/downloaded_media`.
- **RetroArch saves** are in `/sdcard/RetroArch/saves` and `/sdcard/RetroArch/states`.
- **Standalone emulators** each keep their own. Ours were: PSP in `/sdcard/Documents/PSP`, 3DS in `/sdcard/Azahar`, DS as `.sav` files beside the games, PS2 in `/sdcard/Android/data/xyz.aethersx2.android/files/memcards`, and Dreamcast in `/sdcard/Android/data/com.flycast.emulator/files/data`.

**Test a save, not just a launch.** Save in a game, force-stop the emulator, reopen it and check that the save loads. Then find the file and copy it. We borrowed this from tShop's [test checklist](https://github.com/tshop-app/tshop/issues/151), which also reboots before reloading. We've only done it for PSP.

## Before you unplug

- [ ] One game per system launches from Cocoon, on the right screen
- [ ] Leaving a game returns to Cocoon
- [ ] RetroArch logging is off
- [ ] Screen timeout and stay-awake settings are back to normal
- [ ] No copies are still running
- [ ] Backup is pulled to the PC

To restore the screen settings, use the values you recorded at the start:

```sh
adb shell settings put system screen_off_timeout <old value>
adb shell settings put global stay_on_while_plugged_in <old value>
```

We forgot to record ours and had to pick a timeout.

## Lessons for agents

**Diagnosis**

- A bug report that matches your symptoms is a lead. It isn't proof.
- Before trusting a failed test, check its inputs. Ours had a missing file and logging turned off.
- Two builds can report the same version number. RetroArch nightlies still say 1.22.2, and one behaves differently from stable 1.22.2. Record the build date too.
- Copying a file somewhere doesn't mean the app uses it. Check the path the app actually asks for.
- Change one thing at a time, and check that the change was really applied.
- One black screenshot might be a fade between scenes. Take a few.

**Working on the device**

- Look, act, then look again. Don't chain taps from old coordinates.
- Trust logs and file counts over what the screen seems to say.
- Test the way the person will use it. A direct launch working doesn't prove the launcher works.
- Look inside disk images before saying a game isn't there. We told the owner he had no 3DS games. He had 51, inside an SD card image that a normal file search can't see into.
- An installed emulator isn't a working one. Launch a game on every system, or say plainly which ones you didn't.
- Ask the person for help early. Being told where the settings button was saved a lot of guessing.

**Long jobs**

- Keep a handoff file with the current state, what's proven, and what's only suspected. Label the difference. Ours said "proven" about a wrong diagnosis, and the next model had to undo it.
- If you're going in circles, stop and list what you can verify.
- Undo temporary settings before you finish.

## What we didn't test

- **Launched directly, not from Cocoon:** Game Boy Color, Game Boy Advance, NES, Nintendo 64, TurboGrafx-16, Neo Geo
- Most individual games. We usually launched one or two per system
- tShop, or the Thor's built-in root service
- Long play sessions, save states, controller remapping, or performance
- Any other Thor, firmware or launcher

Corrections and results from other setups are welcome. Please include your firmware, app versions and the relevant log lines.

## License

[MIT](LICENSE).
