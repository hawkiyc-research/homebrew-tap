cask "notchfit" do
  version "0.3.2"
  sha256 "919c25b80d6342d73eddd59a6f51be7a0d9e0a4dfebda0cf2622a056c424c48b"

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
