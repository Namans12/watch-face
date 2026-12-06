# Setup

Everything to install before the first build. The instructions are written for macOS (where the toolkit
was developed and tested); Linux and Windows notes are at the end.

You need five things: Python with Pillow, a JDK, the Android SDK command-line tools with three packages, `adb`,
and a watch with wireless debugging switched on.

## 1. Python 3.10+ and Pillow

```bash
brew install python          # or any Python 3.10 or newer
python3 --version
pip install pillow
```

Pillow is the only Python dependency. Nothing else needs installing.

## 2. Java 17 or newer

`apksigner` and `keytool` are Java programs. Either of these works:

```bash
brew install --cask temurin@17
# or
brew install openjdk@17
```

Check with `java -version`.

If you use a Homebrew `openjdk` formula, `preview.py` finds it automatically: when `JAVA_HOME` is unset it
looks, in order, at `/opt/homebrew/opt/openjdk@21`, `openjdk@17`, `openjdk`, and the same names under
`/usr/local/opt/`. For any other JDK (Temurin cask, SDKMAN, Linux packages), set `JAVA_HOME` yourself:

```bash
export JAVA_HOME=$(/usr/libexec/java_home -v 17)      # macOS
```

## 3. Android command-line tools and SDK packages

Download "Command line tools only" from <https://developer.android.com/studio#command-line-tools-only>, or
install via Homebrew:

```bash
brew install --cask android-commandlinetools
```

Install the three packages the toolkit needs, then accept the licences:

```bash
sdkmanager "build-tools;35.0.0" "platforms;android-35" "platform-tools"
sdkmanager --licenses            # answer y to each
```

If you installed the command-line tools by hand, point `sdkmanager` at the SDK folder with
`--sdk_root=$HOME/Library/Android/sdk` (the zip must be unpacked to `<sdk_root>/cmdline-tools/latest/`).

What each package provides:

| Package | Used for |
|---|---|
| `build-tools;35.0.0` | `aapt2` (compile and link resources), `zipalign`, `apksigner` |
| `platforms;android-35` | `android.jar`, which `aapt2 link` needs |
| `platform-tools` | `adb` |

Installing Android Studio instead also works; it puts the SDK at `~/Library/Android/sdk`, and you can add the
same packages from its SDK Manager.

### How `preview.py` finds the tools

`preview.py` (imported by `build_face.py`) resolves everything in `tools()`:

1. **SDK root**: the first existing directory among `$ANDROID_HOME`, `$ANDROID_SDK_ROOT`, then
   `~/Library/Android/sdk` (the macOS default). If none exists it exits with "Android SDK not found".
   On Linux the default location is not checked, so set `ANDROID_HOME`, for example
   `export ANDROID_HOME=$HOME/Android/Sdk`.
2. **Build-tools and platform**: the newest version directories under `<sdk>/build-tools/` and `<sdk>/platforms/`.
   So `aapt2`, `zipalign`, `apksigner` and `android.jar` come from the newest versions you have installed.
3. **adb**: the first `adb` on `PATH`, otherwise `<sdk>/platform-tools/adb`.
4. **Java**: `$JAVA_HOME` if set, otherwise the Homebrew `openjdk` locations listed above; the JDK's `bin/` is put on
   `PATH` for `apksigner` and `keytool`. If nothing is found, whatever `java` is on your `PATH` is used.

Add the exports to your shell profile so every terminal has them:

```bash
export ANDROID_HOME=$HOME/Library/Android/sdk
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
export PATH=$PATH:$ANDROID_HOME/platform-tools
```

### Signing key

On the first build the toolkit generates a local debug keystore, `toolkit/.preview-debug.keystore` (RSA 2048,
password `android`, alias `preview`), with `keytool`. It is git-ignored. Keep it: builds signed with the same key can
install over each other. If you lose it, uninstall the faces from the watch before installing new builds.

## 4. Prepare the watch

These steps are for a Galaxy Watch (Wear OS 5 or newer, One UI Watch 6 or newer); other Wear OS watches differ slightly.
Watch Face Format version 2, which the faces use, needs Wear OS 5 (API 34).

1. On the watch: Settings, About watch, Software information, tap **Software version** seven times to enable
   Developer options.
2. Settings, Developer options: turn on **ADB debugging** and **Wireless debugging**.
3. The watch and your computer must be on the same Wi-Fi network.
4. Tap Wireless debugging, then **Pair new device**. The watch shows an IP address, a pairing port and a six-digit code.
5. On your computer:

   ```bash
   adb pair 192.168.x.x:PAIRPORT CODE
   ```

   Use the pairing IP, port and code shown on the watch. Pairing is done once per computer.
6. The pairing port is different from the connection port. Find the connection address on the main Wireless debugging
   screen, or discover it:

   ```bash
   adb mdns services
   adb connect 192.168.x.x:PORT
   ```

   `adb devices` should now list the watch as `device`.

After the first pairing, `adb mdns services` plus `adb connect` is enough. Turn Wireless debugging off when you finish for
the day: it keeps the Wi-Fi radio awake and drains the battery.

If `build_face.py` finds no connected device it still builds the APK and tells you so.

## 5. Check the whole chain

```bash
python3 toolkit/mock_face.py cascade --time 10:08:32      # needs only Python and Pillow
python3 toolkit/build_face.py cascade --no-install        # needs Java and the SDK
python3 toolkit/build_face.py cascade                     # needs the watch connected
```

## Troubleshooting

These all happened in real use.

| Symptom | Fix |
|---|---|
| `adb pair` fails with "protocol fault" | `adb kill-server`, then retry the pairing. Generate a fresh code on the watch if it still fails. |
| The watch vanishes from `adb mdns services` | The watch turns its own Wi-Fi off when it is connected to the phone over Bluetooth. Turn Wi-Fi back on in the watch's quick settings (or Settings, Connections, Wi-Fi), then run `adb mdns services` again. |
| `adb: more than one device/emulator` | The watch is listed twice, usually as an `adb-...` mDNS entry and a plain `IP:PORT` entry. Run `adb devices`, then `adb disconnect IP:PORT` for the duplicate. |
| The first screenshot after switching faces is blank | The face is still loading. Wait a few seconds and take the screenshot again. `build_face.py` already waits 3.5 s. |
| The screenshot shows the always-on (dimmed) face | Wake the watch: `adb shell input keyevent KEYCODE_WAKEUP`. `build_face.py` does this before each screenshot. |
| The face installs but the watch does not switch to it | Long-press the current face, swipe to the end of the list and pick the new face. A reinstalled face moves to the end of the list. |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | The installed copy was signed with a different key. `adb uninstall com.titanpreview.face.<name>` and install again. |
| `Android SDK not found` | Set `ANDROID_HOME` to the SDK folder (see above). |
| `apksigner` or `keytool` complains about Java | Install a JDK 17+ and set `JAVA_HOME`. |
| `adb connect` times out | Check both devices are on the same Wi-Fi and that the port is the connection port, not the pairing port. The connection port changes every time Wireless debugging is toggled. |

## Linux and Windows

- **Linux**: everything works the same. Install Python 3.10+, Pillow, a JDK 17 (`apt install openjdk-17-jdk`), and the SDK
  command-line tools; set `ANDROID_HOME` (the macOS default path is not searched) and `JAVA_HOME`. `mock_face.py` looks for
  macOS system fonts (`SFNS.ttf`, Helvetica) for its approximate text rendering and falls back to Pillow's built-in font, so
  mock text will look slightly different.
- **Windows**: the toolkit has not been run natively on Windows. The SDK's tools there are `aapt2.exe`, `zipalign.exe` and
  `apksigner.bat`, which `preview.py` does not look for, so use WSL2 and follow the Linux notes. The watch must be reachable
  over the network from inside WSL (mirrored networking helps). This path is untested.
