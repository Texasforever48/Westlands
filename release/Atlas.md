# Westlands Atlas

The two volumes follow the game’s own order. The first twelve plates belong to the three walking regions. The second volume sets out from Hobbiton and ends at Mount Doom. Open the JPEG files in `plates` directly, or use `atlas.json` as an index.

## Reading the catalogue

`views` contains 24 entries in reading order. Plate numbers and volumes start at 1. The fields `title`, `chapter`, `country`, `weather` and `caption` contain English (`en`) and Simplified Chinese (`zh-Hans`) text. The image path is relative to this directory.

Each camera uses local world coordinates with Y up. `eye` is the initial position, `focus` the point of interest, `slide` the movement vector and `verticalFovDegrees` the lens angle. Positions belong to the individual scenes and do not describe a single continuous map. The package has no runtime dependencies.

An unofficial companion to [Westlands](https://github.com/Texasforever48/Westlands). See Credits.txt for the materials used in the game.
