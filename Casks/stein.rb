cask "stein" do
  version "0.5.0"
  sha256 "a6076fdc13d167e2435b540bece1898a9c5cd2792cba08328f90a8a2393e06f6"

  url "https://github.com/hawkiyc-research/Stein/releases/download/v#{version}/Stein-#{version}.zip"
  name "Stein"
  desc "Update manager for Homebrew apps, command-line tools and libraries"
  homepage "https://github.com/hawkiyc-research/Stein"

  livecheck do
    url :url
    strategy :github_latest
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
    This build is signed ad hoc and has not been notarized by Apple.
    macOS may block the first launch. Review the release before opening Stein.
    Quit Stein before upgrading it with Homebrew.
  EOS
end
