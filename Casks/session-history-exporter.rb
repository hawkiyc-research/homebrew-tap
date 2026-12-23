cask "session-history-exporter" do
  version "0.2.0"
  sha256 "1ad984cec96af2c5f90e7be1818d150abebf647a6a8880d92b627d3234959a1a"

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
