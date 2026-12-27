# Westlands Atlas

**[GitHub Packages · 2.4.3](https://github.com/Texasforever48/Westlands/packages/3494867)** &nbsp; · &nbsp; Two volumes &nbsp; · &nbsp; Six chapters &nbsp; · &nbsp; Twenty-four plates

[Download the plates and catalogue](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-Atlas-2.4.3.zip) &nbsp; · &nbsp; [Read the bilingual book](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/Westlands-Atlas-2.4.3.pdf) &nbsp; · &nbsp; [View the release](https://github.com/Texasforever48/Westlands/releases/tag/v2.4.3)

| I. The Grey Havens | II. Rivendell | III. Orthanc |
| :---: | :---: | :---: |
| [![White Ship at the quay](../Assets/View02.jpg)](../Assets/View02.jpg) | [![Bridge over the Bruinen](../Assets/View06.jpg)](../Assets/View06.jpg) | [![The pinnacles of Orthanc](../Assets/View10.jpg)](../Assets/View10.jpg) |
| 02 · At the Quay | 06 · The Bridge of Imladris | 10 · The Pinnacles of Orthanc |
| **IV. The Western Road** | **V. Woods and Plains** | **VI. Gondor and Mordor** |
| [![A green door in Hobbiton](../Assets/View13.jpg)](../Assets/View13.jpg) | [![The trees of Lothlórien](../Assets/View17.jpg)](../Assets/View17.jpg) | [![The seven walls of Minas Tirith](../Assets/View21.jpg)](../Assets/View21.jpg) |
| 13 · Hobbiton | 17 · Caras Galadhon | 21 · Minas Tirith |

Each photograph has a corresponding entry in `atlas.json`. The catalogue includes English and Simplified Chinese titles, places, field notes and weather. It also records the initial camera position, focus, movement and field of view used in the game.

## Read a plate

Run this example with Python 3 inside the extracted **Westlands-Atlas** folder. The thirteenth plate is the first view of the second volume.

```python
import json
from pathlib import Path

atlas = json.loads(Path("atlas.json").read_bytes())
plate = next(view for view in atlas["views"] if view["number"] == 13)

print(plate["title"]["en"], plate["country"]["en"])
print(plate["caption"]["en"])
print(plate["camera"]["verticalFovDegrees"])
print(Path(plate["image"]).resolve())
```

Use `zh-Hans` in place of `en` to read the Chinese text. See the [field guide](../release/Atlas.md) for the coordinate system and file layout.

## Use the package in a build

The release ZIP and the Maven artifact contain the same bytes. For a one-off download use the ZIP link above. For a build, follow [GitHub’s Maven registry guide](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-apache-maven-registry) to configure authentication for the server ID `github`. Keep credentials out of the project.

```xml
<repositories>
  <repository>
    <id>github</id>
    <url>https://maven.pkg.github.com/texasforever48/Westlands</url>
  </repository>
</repositories>

<dependencies>
  <dependency>
    <groupId>io.github.texasforever48</groupId>
    <artifactId>westlands-atlas</artifactId>
    <version>2.4.3</version>
    <type>zip</type>
  </dependency>
</dependencies>
```

## Verify a download

Place [SHA256SUMS.txt](https://github.com/Texasforever48/Westlands/releases/download/v2.4.3/SHA256SUMS.txt) beside the downloaded ZIP. On macOS, run the following in that directory.

```sh
grep '  Westlands-Atlas-2.4.3.zip$' SHA256SUMS.txt | shasum -a 256 -c -
```
