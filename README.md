# Westlands

A walking game for Apple silicon Macs, set in the west of Middle-earth.

Follow the lamps down to the White Ship in the Grey Havens, cross the Bruinen to the Hall of Books in Rivendell, or climb the stairs of Orthanc in Isengard. Each journey keeps its own place. The two volumes of the atlas hold 24 views, from the quays of Mithlond to Mount Doom.

## Play

Use macOS 14 or later with the Apple Command Line Tools installed. Double-click **Play.command** or run the following commands from a Terminal in this directory.

```sh
bash build.sh
open dist/Westlands.app
```

The app runs offline. The build unpacks the included meshes and signs the bundle locally. The first launch compiles the Metal shaders.

## On the road

Walk with **W A S D**, look around with the mouse, and use **E** at a lamp, book or stone. **G** opens the map. **Esc** opens the journal and **Tab** in the journal brings up the controls.

Press **V** to see the nearby views or **B** to start at Hobbiton. **Return** opens the index. Use the arrow keys to choose a view, **Tab** to change volumes and **Return** to visit. On location, press **Space** to tour the views or **C** to fly freely. **Esc** brings you back to your walk.

## Project

- `game/` contains the Swift game, AppKit interface, Metal shaders and validation suite.
- `Assets/` holds the textures, illustrations, camera settings and page sound.
- `Worlds/` holds the compressed geometry used by the build.
- `SourceModels/` and `work/` contain the original harbour geometry and procedural modelling tools.

An unofficial fan project inspired by J. R. R. Tolkien’s world. See [credits](game/Credits.txt) for materials and artwork.
