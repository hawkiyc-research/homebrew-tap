cask "stein-updater" do
  version "0.6.1"
  sha256 "6cab71e86b25d1e6f22c53831e77c418096438a868994cea4ad25f60e29f2e64"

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
