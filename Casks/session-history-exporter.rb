cask "session-history-exporter" do
  version "0.1.1"
  sha256 "2e8deaa8ac0f2519758ebdde007bb01ea0dedd1648932cf74fb6187da02443ce"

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
