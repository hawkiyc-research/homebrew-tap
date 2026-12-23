cask "session-history-exporter" do
  version "0.2.1"
  sha256 "b9e8930e2c452eeec8dbb0ba85ffce8f2e04115e49be5c92d0debc2e0d65c7d0"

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
    This build is self-signed and has not been notarized by Apple.
    macOS blocks the first launch, and once more after updating from 0.1.0.
    After checking that you trust this release, allow it with "Open Anyway"
    in System Settings > Privacy & Security. Later updates keep your approval.
  EOS
end
