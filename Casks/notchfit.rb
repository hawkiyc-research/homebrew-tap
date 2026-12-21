cask "notchfit" do
  version "0.2.0"
  sha256 "e929fb8164865b572b9c8ef3c463027f792982d45cef022ccf883409e9379800"

  url "https://github.com/hawkiyc-research/NotchFit/releases/download/v#{version}/NotchFit-#{version}.zip"
  name "NotchFit"
  desc "Hides the notch in a black menu bar and fits the wallpaper below it"
  homepage "https://github.com/hawkiyc-research/NotchFit"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :golden_gate

  app "NotchFit.app"

  uninstall quit: "io.github.hawkiyc.NotchFit"

  zap trash: [
    "~/Library/Application Support/NotchFit",
    "~/Library/Logs/NotchFit.log",
    "~/Library/Logs/NotchFit.log.old",
    "~/Library/Preferences/io.github.hawkiyc.NotchFit.plist",
  ]

  caveats <<~EOS
    This build is signed ad hoc and has not been notarized by Apple.
    macOS blocks the first launch, and may do so again after each upgrade.
    After checking that you trust this release, allow it with "Open Anyway"
    in System Settings > Privacy & Security.

    Before uninstalling, turn off "Enabled" in the NotchFit menu and visit
    every desktop once to restore your wallpapers, then turn off
    "Launch at Login".
  EOS
end
