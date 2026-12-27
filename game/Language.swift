import Foundation

/// Game preferences are independent of macOS and of each region’s save slot.
enum Language: Int {
    case english, chinese
    static let preference = "Westward-Language"

    static func read(_ defaults: UserDefaults?) -> Language {
        Language(rawValue: defaults?.integer(forKey: preference) ?? 0) ?? .english
    }

    private static let translations: [String:String] = {
        guard let url = Bundle.main.url(forResource: "zh-Hans", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let words = try? JSONDecoder().decode([String:String].self, from: data)
        else { return [:] }
        return words
    }()

    func text(_ source: String) -> String {
        self == .english ? source : Self.translations[source] ?? source
    }
}
