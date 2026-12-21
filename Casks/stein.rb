cask "stein" do
  version "0.6.0"
  sha256 "ec1613321fb4445844153bbd07fbc91bd26a3fc0b439c9f635fccd6126f981cd"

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
