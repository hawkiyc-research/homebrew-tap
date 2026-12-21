cask "stein-updater" do
  version "0.5.0"
  sha256 "133ab5221f952537891d7470e683a7954862ebe3dc50138bc4b169f8aaceb778"

  url "https://github.com/hawkiyc-research/Stein/releases/download/updater-v#{version}/SteinUpdater-#{version}.zip"
  name "SteinUpdater"
  desc "Companion that updates Stein through Homebrew after Stein quits"
  homepage "https://github.com/hawkiyc-research/Stein"

  livecheck do
    url :url
    regex(/^updater-v(\d+\.\d+\.\d+)$/i)
    strategy :github_releases
  end

  depends_on arch: :arm64
  depends_on macos: :sonoma

  # The updater must survive replacement of Stein.app and has no standalone interface.
  app "SteinUpdater.app", target: "#{HOMEBREW_PREFIX}/libexec/stein/SteinUpdater.app"

  uninstall quit: "app.stein.SteinUpdater"

  caveats <<~EOS
    Installed with Stein. Open Stein to manage updates.
    This build is self-signed and has not been notarized by Apple.
  EOS
end
