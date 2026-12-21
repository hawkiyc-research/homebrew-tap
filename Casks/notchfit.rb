cask "notchfit" do
  version "0.3.0"
  sha256 "86e62551127bea7eac0b4db0575e8f623569a442595adf8784df433339c675d1"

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
