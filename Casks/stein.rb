cask "stein" do
  version "0.6.1"
  sha256 "6781d7872148e04c6f5f2eb4e0e6adc06e1f0dbcf5b9c6a8e17f755a0223239d"

  url "https://github.com/hawkiyc-research/Stein/releases/download/v#{version}/Stein-#{version}.zip"
  name "Stein"
  desc "Update manager for Homebrew apps, command-line tools and libraries"
  homepage "https://github.com/hawkiyc-research/Stein"

  livecheck do
    url :url
    regex(/^v(\d+\.\d+\.\d+)$/i)
    strategy :github_releases
  end

  depends_on arch: :arm64
  depends_on cask: "hawkiyc-research/tap/stein-updater"
  depends_on macos: :sonoma

  app "Stein.app"

  uninstall quit: "app.stein.Stein"

  zap trash: [
    "~/Library/Application Support/Stein",
    "~/Library/Preferences/app.stein.Stein.plist",
  ]

  caveats <<~EOS
    This build is self-signed and has not been notarized by Apple.
    macOS may block the first launch. Review the release before opening Stein.
    Quit Stein before upgrading it with Homebrew.
  EOS
end
