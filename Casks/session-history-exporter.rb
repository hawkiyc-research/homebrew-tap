cask "session-history-exporter" do
  version "0.1.3"
  sha256 "c8e2c96c41936aa29bafc03eb3431df3c36f732e7ea44befc8fe78c7ad188219"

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
