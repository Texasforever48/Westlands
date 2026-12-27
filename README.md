# Westlands

Explore Middle-earth on foot or in flight. A native macOS game built with Swift and Metal, featuring three journeys and 24 scenic views.

![The harbour lights at sunset, seen from the journal](docs/harbour.jpg)

## Three journeys

In **the Grey Havens**, follow the lamps down to the White Ship. In **Rivendell**, cross the Bruinen and find the open book by the fire. In **Orthanc**, climb the stairs from the vale of Isengard and look into the Seeing-stone.

Each journey remembers your position, weather and progress. You can leave the road at any time to look through the atlas. The second volume opens in Hobbiton and ends on the slopes of Mount Doom.

## Play on Mac

Use an Apple silicon Mac with macOS 14 or later and the Apple Command Line Tools installed. Double-click **Play.command** or run the following from the project directory.

```sh
bash build.sh
open dist/Westlands.app
```

The build uses the included meshes and signs the app locally. Once built, it runs offline. The first launch compiles the Metal shaders.

**English is the default.** Press **Esc** to open the journal. Select **Language** and click or press **←** or **→** to switch between English and Simplified Chinese. Your choice takes effect immediately and is saved separately from the journeys.

| On the road | Controls |
| --- | --- |
| Walk or run | W A S D, hold Shift to run |
| Look and zoom | Mouse or arrow keys, scroll to zoom |
| Interact | E |
| Map and quick travel | G or 1 – 3 |
| Weather and sound | Tab and M |
| Fly, descend and rise | C, then Q and E |
| Hide the interface or take a photograph | H and P |
| Journal and controls | Esc, then Tab |

Photographs go to **Pictures/Westlands**. Press **R** on foot to return to the starting point without losing progress.

## The atlas

![The second volume of the atlas, open at Caras Galadhon](docs/atlas.jpg)

Press **V** for nearby views or **B** to set out from Hobbiton. **Return** opens the index. Use the arrow keys to choose a view, **Tab** to change volumes and **Return** to visit. On location, press **Space** to tour the views or **C** to fly freely. **Esc** brings you back to your walk.

The three journeys have walking routes. The twelve locations in the second volume are scenic stops with free flight. Flying beyond the intended views can reveal the edges of the scenery.

## Inside the project

- [game](game) contains the Swift game, AppKit interface, Metal shaders and validation suite.
- [Language.swift](game/Language.swift) reads the optional [Chinese translations](game/zh-Hans.json). English is the source language. The journal uses Hoefler Text for headings, Baskerville for running text and Songti SC for Chinese.
- [Assets](Assets) holds the textures, illustrations, cameras and page sound.
- [Worlds](Worlds) holds the compressed meshes. [SourceModels](SourceModels) and [work](work) contain the base harbour geometry and procedural modelling tools.

### Test a build

The tests use isolated saves. Run them in a graphical Mac session with Metal available.

```sh
dist/Westlands.app/Contents/MacOS/Mithlond --smoke
dist/Westlands.app/Contents/MacOS/Mithlond --frames .build/frames
```

The first test exercises mouse and keyboard input in a hidden window. The second checks both languages, all three journeys and the atlas, and writes screenshots to the given directory.

An unofficial fan project inspired by the writings of J. R. R. Tolkien. See [credits](game/Credits.txt) for materials and artwork.
