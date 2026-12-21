cask "stein-updater" do
  version "0.5.0"
  sha256 "e493788c182a46cdf73985a561a36f830ea575064a96df9e27023f4e272d986a"

  url "https://github.com/hawkiyc-research/Stein/releases/download/v#{version}/SteinUpdater-#{version}.zip"
  name "SteinUpdater"
  desc "Companion that updates Stein through Homebrew after Stein quits"
  homepage "https://github.com/hawkiyc-research/Stein"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :sonoma

  # The updater must survive replacement of Stein.app and has no standalone interface.
  app "SteinUpdater.app", target: "#{HOMEBREW_PREFIX}/libexec/stein/SteinUpdater.app"

  uninstall quit: "app.stein.SteinUpdater"

  caveats <<~EOS
    Installed with Stein. Open Stein to manage updates.
    This build is signed ad hoc and has not been notarized by Apple.
  EOS
end
