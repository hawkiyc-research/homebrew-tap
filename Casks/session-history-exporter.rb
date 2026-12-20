cask "session-history-exporter" do
  version "0.1.0"
  sha256 "1ed394fbb32894ae26fdd1049f169dddc7acb2a6e9bad4a1d9cf879e0304e22b"

  url "https://github.com/hawkiyc-research/session-history-exporter/releases/download/v#{version}/SessionHistoryExporter-#{version}.zip"
  name "Session History Exporter"
  desc "Exporter for local Codex, Claude Code and Antigravity conversation history"
  homepage "https://github.com/hawkiyc-research/session-history-exporter"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "SessionHistoryExporter.app"

  uninstall quit: "local.sessionhistory.exporter"

  zap trash: "~/Library/Preferences/local.sessionhistory.exporter.plist"

  caveats <<~EOS
    This build is signed ad hoc and has not been notarized by Apple.
    macOS blocks the first launch. After checking that you trust this release,
    allow it with "Open Anyway" in System Settings > Privacy & Security.
  EOS
end
