# Westlands

Explore Middle-earth on foot or in flight. A native macOS game built with Swift and Metal, featuring three journeys and 24 scenic views.

<p align="center">
  <a href="docs/harbour.jpg"><img src="docs/preview/harbour.webp" width="768" alt="The harbour lights at sunset, seen from the journal"></a>
</p>

**[Download for Mac (.dmg)](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-2.4.3-macOS-arm64.dmg)** &nbsp; · &nbsp; [Release notes](https://github.com/Texasforever48/Westlands/releases/tag/v2.4.3) &nbsp; · &nbsp; [A Traveller’s Atlas](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-Atlas-2.4.3.pdf) &nbsp; · &nbsp; [GitHub Packages](https://github.com/Texasforever48/Westlands/packages/3494867)

## Three journeys

In **the Grey Havens**, follow the lamps down to the White Ship. In **Rivendell**, cross the Bruinen and find the open book by the fire. In **Orthanc**, climb the stairs from the vale of Isengard and look into the Seeing-stone.

In Rivendell, turn right at the courtyard mosaic for the gallery above the falls. The broad stair on the left leads to the library.

Each journey remembers your position, weather and progress. You can leave the road at any time to look through the atlas. The second volume opens in Hobbiton and ends on the slopes of Mount Doom.

## Play on Mac

**[Download Westlands 2.4.3 for Mac (.dmg)](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-2.4.3-macOS-arm64.dmg)** · Apple silicon · macOS 14 or later

1. Open the downloaded disk image. In the harbour window, drag **Westlands** onto **Applications**.
2. Wait for the copy to finish. In the Finder sidebar, eject **Westlands 2.4.3**.
3. Open **Applications** in Finder and double-click **Westlands**. If the game opens, you’re ready to play.

<p align="center">
  <a href="docs/installer.png"><img src="docs/preview/installer.webp" width="768" alt="The Westlands disk image in Finder, with the White Ship app icon on the left and Applications on the right"></a>
</p>

Prefer the [ZIP archive](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-2.4.3-macOS-arm64.zip)? Unzip it, copy **Westlands.app** from the extracted folder to **Applications**, then follow step 3.

### First launch

Westlands is ad hoc signed and has not been notarised by Apple. No Terminal commands are needed.

If macOS says it cannot verify the developer or check the app for malicious software, dismiss the alert. Only continue if you trust the source and are confident the download is intact.

1. Soon after trying to open the app, go to **System Settings → Privacy & Security**.
2. Scroll to **Security**, find **Westlands** and click **Open Anyway**. Authenticate if prompted, then confirm **Open**.
3. Next time, open **Westlands** normally from **Applications**.

If macOS reports that the app is damaged, contains malware or will harm your Mac, stop. Do not override that warning. See [Apple’s guidance on opening downloaded apps](https://support.apple.com/en-us/102445).

### Controls

**English is the default.** Press **Esc** to open the journal. Select **Language** and click or press **←** or **→** to switch between English and Simplified Chinese. Your choice takes effect immediately and is saved separately from the journeys.

| On the road | Controls |
| --- | --- |
| Walk or run | W A S D, hold Shift to run |
| Look and zoom | Mouse or arrow keys, scroll to zoom |
| Interact | E |
| Destinations and quick travel | G or 1 – 3 |
| Weather and sound | Tab and M |
| Fly, descend and rise | C, then Q and E |
| Hide the interface or take a photograph | H and P |
| Journal and controls | Esc, then Tab |

Photographs go to **Pictures/Westlands**. Press **R** on foot to return to the starting point without losing progress.

## Destinations

<p align="center">
  <a href="docs/atlas.jpg"><img src="docs/preview/atlas.webp" width="768" alt="Destinations, with three journeys and twenty-four scenic views"></a>
</p>

Press **G** to open **Destinations**. All three journeys and all 24 views fit on one page. Click a name or its preview to travel. With the keyboard, use the arrow keys to choose, **Tab** to jump between groups and **Return** to visit. **Esc** closes the page without moving the camera.

On foot, **V** opens the first local view and **B** takes you to Hobbiton. In a view, press **Space** to start or pause the tour, **C** to fly, **Return** to choose another destination or **Esc** to return to your walk.

The three journeys have walking routes. The twelve locations in the second volume are scenic stops with free flight. Flying beyond the intended views can reveal the edges of the scenery.

### Take the atlas with you

The [26-page book](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-Atlas-2.4.3.pdf) pairs each view with an English and Chinese caption. Select a name in the contents to visit a plate. Select its number to return.

The [atlas ZIP](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-Atlas-2.4.3.zip) contains 24 JPEGs and a [JSON catalogue](release/Atlas.md) with the camera paths, weather and captions. The same ZIP is available through [GitHub Packages](https://github.com/Texasforever48/Westlands/packages/3494867) for use in other tools.

[Explore the six chapters, try the Python example or configure Maven](docs/atlas-package.md)

| Maven repository | Artifact |
| --- | --- |
| `https://maven.pkg.github.com/texasforever48/Westlands` | `io.github.texasforever48:westlands-atlas:zip:2.4.3` |

## Inside the project

- [game](game) contains the Swift game, AppKit interface, Metal shaders and validation suite.
- [Language.swift](game/Language.swift) reads the optional [Chinese translations](game/zh-Hans.json). English is the source language. The journal uses Hoefler Text for headings, Baskerville for running text and Songti SC for Chinese.
- [Assets](Assets) holds the textures, illustrations, cameras and page sound.
- [Worlds](Worlds) holds the compressed meshes. [SourceModels](SourceModels) and [work](work) contain the base harbour geometry and procedural modelling tools.

### Build from source

To build from source, install the Apple Command Line Tools and double-click **Play.command** or run the following from the project directory.

```sh
bash build.sh
open dist/Westlands.app
```

The build uses the included meshes and signs the app locally. Once built, it runs offline. The first launch compiles the Metal shaders.

### Verify a download

[DMG checksum](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-2.4.3-macOS-arm64.dmg.sha256) · [ZIP and PDF checksums](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/SHA256SUMS.txt) · [Public download checks](https://github.com/Texasforever48/Westlands/actions/workflows/verify.yml)

To check the downloads against the corresponding source tag, put the disk image, its .sha256 file, both ZIPs, the PDF and SHA256SUMS.txt in one directory. Run `python3 release/verify_downloads.py PATH_TO_TAGGED_SOURCE PATH_TO_DOWNLOADS` from this checkout.

For the disk image, see the [installer build and verification guide](release/README.md#disk-image).

### Test a build

The tests use isolated saves. Run them in a graphical Mac session with Metal available.

```sh
dist/Westlands.app/Contents/MacOS/Mithlond --smoke
dist/Westlands.app/Contents/MacOS/Mithlond --frames .build/frames
```

The first test exercises mouse and keyboard input in a hidden window. The second checks both languages, all three journeys and the atlas, and writes screenshots to the given directory.

An unofficial fan project inspired by the writings of J. R. R. Tolkien. See [credits](game/Credits.txt) for materials and artwork.
