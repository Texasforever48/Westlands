// Build the atlas from the game's own camera and translation tables, without
// opening a Metal window. The catalogue and the book share these entries.
import Foundation

@main
struct ExportAtlas {
    static func main() throws {
        let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
        let assets = root.appendingPathComponent("Assets")
        let strings = try Data(contentsOf: root.appendingPathComponent("game/zh-Hans.json"))
        let chinese = try JSONDecoder().decode([String:String].self, from: strings)
        func pair(_ text: String) throws -> [String:String] {
            guard let translated = chinese[text], !translated.isEmpty else {
                throw BootFailure("Missing translation for " + text)
            }
            return ["en": text, "zh-Hans": translated]
        }
        func vector(_ p: P) -> [Float] { [p.x, p.y, p.z] }

        try Vista.installRoad(assets)
        guard Vista.all.count == 24 else { throw BootFailure("Incomplete atlas") }
        let chapters = Region.allCases.map { $0.title } + Road.itineraries
        var entries = [[String:Any]]()
        for (index, vista) in Vista.all.enumerated() {
            let number = index + 1
            guard skies.indices.contains(vista.light), vista.eye != vista.focus,
                  vista.road?.number == (index < 12 ? nil : number) else {
                throw BootFailure("Invalid plate \(number)")
            }
            let camera: [String:Any] = [
                "eye": vector(vista.eye), "focus": vector(vista.focus),
                "slide": vector(vista.slide), "verticalFovDegrees": vista.lens
            ]
            let entry: [String:Any] = [
                "number": number, "volume": index / 12 + 1,
                "chapter": try pair(chapters[index / 4]),
                "country": try pair(vista.country), "title": try pair(vista.title),
                "caption": try pair(vista.note), "weather": try pair(skies[vista.light]),
                "image": String(format: "plates/View%02d.jpg", number),
                "camera": camera, "inWalkingRegion": vista.site != nil
            ]
            entries.append(entry)
        }
        let version = try String(contentsOf: root.appendingPathComponent("release/version.txt"),
                                 encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines)
        let atlas: [String:Any] = ["version": version, "schema": 1, "views": entries]
        let data = try JSONSerialization.data(withJSONObject: atlas, options: [
            .sortedKeys, .prettyPrinted, .withoutEscapingSlashes
        ])
        FileHandle.standardOutput.write(data)
    }
}
