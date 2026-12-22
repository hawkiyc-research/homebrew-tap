cask "notchfit" do
  version "0.3.3"
  sha256 "9bf5591264b223a1f0c1e95ecc1b2c8ebbb9fcbb7411c8dd92fa40a5c6e94e98"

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
    This build is self-signed and has not been notarized by Apple.
    macOS blocks the first launch. After checking that you trust this release,
    allow it with "Open Anyway" in System Settings > Privacy & Security.
    Later upgrades keep that approval. Upgrading from 0.2.0 asks once more.

    Before uninstalling, turn off "Enabled" in the NotchFit menu and visit
    every desktop once to restore your wallpapers, then turn off
    "Launch at Login".
  EOS
end
