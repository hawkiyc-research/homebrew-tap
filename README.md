> [!WARNING]
> **Stein 0.4.0 及更早版本不支援自我更新。** 請先按 ⌘Q 結束 Stein，再[手動升級 Homebrew 或 ZIP 版](#從舊版升級-stein)。從 Stein 0.5.0 起，只要 Stein 和 SteinUpdater 都由 Homebrew 管理，在 App 內確認更新後，Stein 就能自動升級並重新開啟。只安裝 ZIP 的版本仍需自行更新。
>
> **Stein 0.4.0 and earlier cannot update themselves.** Quit with ⌘Q, then [upgrade manually using the Homebrew or ZIP steps](#upgrade-an-older-version-of-stein). Starting with Stein 0.5.0, you can confirm updates in the app when Homebrew manages both Stein and SteinUpdater. Stein then upgrades itself and reopens automatically. ZIP-only installations still need manual updates.

# hawkiyc-research Homebrew Tap

[繁體中文](#繁體中文) · [English](#english)

## 繁體中文

### 從舊版升級 Stein

**Stein 0.4.0 及更早版本不支援自我更新。** 請勿在舊版的更新清單勾選 Stein。等目前的更新完成，按 ⌘Q 完全結束 Stein。只關閉視窗仍會在背景執行。

**原本透過 Homebrew 安裝**

若你透過 Homebrew 安裝的是 Stein 0.4.0 或更早版本，請在「終端機」手動執行以下三行。先用 `brew trust` 信任 SteinUpdater 的 Cask。`brew update` 會刷新套件資訊，執行 `brew upgrade` 才會升級 Stein 並自動安裝 SteinUpdater。

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew update
brew upgrade --cask hawkiyc-research/tap/stein
```

**原本從 GitHub 下載 ZIP 安裝**

[下載最新版 Stein ZIP](https://github.com/hawkiyc-research/Stein/releases/latest)。解壓縮後，用新版取代 `/Applications/Stein.app`，保留原本的設定資料夾。只複製 App 不會建立 Homebrew 安裝紀錄，即使升到 0.5.0 或更新版本，仍須自行下載以後的更新。

**想改用 Homebrew 管理 ZIP 版？** 先確認剛換上的 Stein 來自官方發行版，且版本與組建編號都和目前 Cask 相同。保持 Stein 關閉，執行下列指令。若 Homebrew 回報不符，請停下來核對副本，勿強制覆蓋。

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew update
brew install --cask --adopt hawkiyc-research/tap/stein
```

從 0.5.0 起，只有透過 Homebrew 管理 Stein 與 SteinUpdater，才能在 App 內更新。重新開啟 Stein，分別允許兩個 App 的「App 管理」與 Stein 的「背景執行」，再於監控清單勾選 Stein。

**[瀏覽套件目錄](https://hawkiyc-research.github.io/homebrew-tap/)** · [Stein 安裝與更新指令](https://hawkiyc-research.github.io/homebrew-tap/cask/stein/) · [Session History Exporter 安裝與更新指令](https://hawkiyc-research.github.io/homebrew-tap/cask/session-history-exporter/) · [NotchFit 安裝與更新指令](https://hawkiyc-research.github.io/homebrew-tap/cask/notchfit/)

這是 [hawkiyc-research](https://github.com/hawkiyc-research) 維護的第三方 [Homebrew Tap](https://docs.brew.sh/Taps)。每個工具的原始碼、發行說明與安裝檔都由各自的專案管理。這裡集中管理 Homebrew 安裝與升級所需的套件定義。

| 工具 | 用途 | 系統需求 | 套件定義 |
| --- | --- | --- | --- |
| [Stein](https://github.com/hawkiyc-research/Stein#繁體中文) | 集中檢查並選擇性更新 Homebrew 安裝的 App、命令列工具與函式庫 | Apple 晶片、macOS 14 以上 | [Cask](Casks/stein.rb) |
| [Session History Exporter](https://github.com/hawkiyc-research/session-history-exporter#中文說明) | 把 Mac 上的 ChatGPT（Codex）、Claude Code 與 Antigravity 對話紀錄匯出成 Markdown、JSON、CSV 或純文字 | Apple 晶片、macOS 14 以上 | [Cask](Casks/session-history-exporter.rb) |
| [NotchFit](https://github.com/hawkiyc-research/NotchFit#繁體中文) | 把 MacBook 的選單列塗成黑色，讓瀏海融入其中，並把桌布排在選單列下方 | Apple 晶片、macOS 27 以上、有瀏海或動態島的 MacBook | [Cask](Casks/notchfit.rb) |

### 安裝 Stein

請先安裝 [Homebrew](https://brew.sh/)。第一行只信任 SteinUpdater 的 Cask，無須[信任整個 Tap](https://docs.brew.sh/Tap-Trust)。第二行安裝 Stein 時，Homebrew 會自動加入這個 Tap，並一併安裝 SteinUpdater。若 Homebrew 要求確認，請先核對來源與套件名稱。

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew install --cask hawkiyc-research/tap/stein
```

> 從 0.5.0 起，Stein.app 和 SteinUpdater.app 沿用同一張自簽憑證，各有獨立的 App 識別碼。兩者均未經 Apple 公證。首次啟動或更新後，macOS 可能分別阻擋這兩個 App。若提示「Apple 無法驗證」，先按「完成」。確認來源可信且檔案與發行版相符後，前往「系統設定 → 隱私權與安全性」，在被攔下的 App 旁按「強制打開」，再確認「打開」。另一個 App 若被阻擋，請核對名稱後再操作一次。若系統指出含有惡意軟體或檔案已損毀，請停止安裝。 [Apple 安全開啟指引](https://support.apple.com/zh-tw/102445)
>
> 「強制打開」只處理啟動限制。請另行檢查兩個 App 的「App 管理」以及 Stein 的「背景執行」。從舊版臨時簽章轉換到固定自簽憑證，或日後更換簽署身分時，macOS 可能要求重新授權。若需要重新授權，請離開再進入「App 管理」，允許新版元件，再回 Stein 重試未完成的更新。

**已允許「App 管理」，重開機後仍收到「已防止修改 App」通知？**

無論透過哪種方式安裝 Stein，都可能收到 macOS 的「App 管理」通知。首次設定時，Stein 會在更新前要求授權。即使使用 ZIP 版或自行從原始碼建置，也可能看到這則通知。

Homebrew 會一併安裝 `Stein.app` 和 `SteinUpdater.app`。macOS 將兩者視為獨立的 App，兩者各自要求「App 管理」權限，因此你可能收到兩則通知，每個 App 各一則。

macOS 可能在你允許前就建立通知，等到下次登入才顯示或再次顯示。請核對「系統設定 → 隱私權與安全性 → App 管理」的開關和 Stein 主畫面的對應燈號。若權限都已允許，且沒有更新遭拒，可在「通知中心」逐一清除相關舊通知。若清除後又出現或更新遭拒，請[依步驟檢查權限和更新結果](https://github.com/hawkiyc-research/Stein#授權後仍出現-app-管理警示)。

### 更新或移除 Stein

0.5.0 起，在 Stein 主畫面分別允許 Stein 與 [SteinUpdater](Casks/stein-updater.rb) 的「App 管理」權限。勾選 Stein 即可管理兩個元件。它們有獨立版號，只有需要更新的元件才會升級。若兩者都要更新，會先更新 SteinUpdater。更新工具由 Homebrew 放在 `$(brew --prefix)/libexec/stein/SteinUpdater.app`，平時不必手動開啟。

要解除安裝，請先在系統設定停用 Stein 的背景活動並結束 App。以下指令保留監控清單與提醒。加入 `--zap` 也會清除這些設定。

```sh
brew uninstall --cask hawkiyc-research/tap/stein hawkiyc-research/tap/stein-updater
```

### 安裝、更新或移除 Session History Exporter

```sh
brew install --cask hawkiyc-research/tap/session-history-exporter
```

**首次啟動**　從 0.1.1 起使用固定自簽憑證，未經 Apple 公證，macOS 會阻擋首次啟動。從 0.1.0 更新時需要再允許一次，之後用 Homebrew 更新會沿用你的允許。請先核對檔案來源及[首次開啟說明](https://github.com/hawkiyc-research/session-history-exporter#第一次開啟)。偵測到檔案損毀或惡意軟體時，請停止使用。

```sh
brew update
brew upgrade --cask hawkiyc-research/tap/session-history-exporter
```

以下指令保留 app 的偏好設定。加入 `--zap` 也會清除這些設定。對話紀錄與匯出檔不受影響。

```sh
brew uninstall --cask hawkiyc-research/tap/session-history-exporter
```

### 安裝、更新或移除 NotchFit

```sh
brew install --cask hawkiyc-research/tap/notchfit
```

**首次啟動**　NotchFit 從 0.2.1 起使用固定自簽憑證，未經 Apple 公證，macOS 會阻擋首次啟動。允許後，透過 Homebrew 更新會沿用這次允許；從 0.2.0 更新時需要再允許一次。請先核對檔案來源及[第一次打開的說明](https://github.com/hawkiyc-research/NotchFit#第一次打開)。偵測到檔案損毀或惡意軟體時，請停止使用。

```sh
brew update
brew upgrade --cask hawkiyc-research/tap/notchfit
```

解除安裝前，請先在 NotchFit 選單關閉「Enabled」，把每個桌面切過一次，讓它們換回原本的桌布，再關閉「Launch at Login」。以下指令保留設定與處理好的桌布。加入 `--zap` 會把這些檔案一起移到垃圾桶，原始照片不受影響。

```sh
brew uninstall --cask hawkiyc-research/tap/notchfit
```

### 套件網站

[套件目錄](https://hawkiyc-research.github.io/homebrew-tap/) 可依名稱或說明搜尋。套件頁提供版本、安裝、更新與移除指令，以及套件定義和專案連結。頁面顯示 Tap 提供的版本。若能確認 GitHub 上對應的發行標籤，頁面也會列出發布日期。

#### 新增或維護套件頁

1. 把有效的 Cask 放在 `Casks/`，或把 Formula 放在 `Formula/`。一般推送或合併到 `main` 後，[網站工作流程](https://github.com/hawkiyc-research/homebrew-tap/actions/workflows/pages.yml) 會遞迴找出兩個目錄中的 `.rb`，用 Homebrew 讀取套件資訊，自動產生 `cask/<名稱>/` 或 `formula/<名稱>/` 及對應的英文頁面。改名或移除套件後，下次成功部署就會移除舊頁。網站收錄不需要登記在發行同步清單中。
2. 圖示與翻譯都可省略。可將 PNG 放在 `site/icons/cask/<名稱>.png` 或 `site/icons/formula/<名稱>.png`，繁中說明與注意事項則在 [site/zh-Hant.json](site/zh-Hant.json) 依同一組路徑填寫。缺少這些檔案時，頁面使用類別圖示和 Homebrew 提供的原文。
3. 使用 `GITHUB_TOKEN` 更新 `main` 的流程應在成功推送後直接呼叫 [pages.yml](.github/workflows/pages.yml)，可參考 [sync-casks.yml](.github/workflows/sync-casks.yml) 的 `pages` 工作。現有同步流程若只預覽或未更新套件，會略過部署。維護者也可在 **Actions → Publish Homebrew catalog → Run workflow** 選擇 `main` 重新發布。

網站由 Ubuntu 24.04 上的 Homebrew 產生，套件的系統與處理器需求仍取自套件定義。在 Linux 或 macOS 預覽時，請先確認 Homebrew 已載入與目前倉庫內容相符的 Tap，且你信任這些套件定義。下列指令將網站寫到全新目錄，僅在本機提供預覽。若 Homebrew 回傳的套件來源或檔案校驗碼不符，建置會停止。

```sh
preview="$(mktemp -d)"
python3 -B -m scripts.build_site --output "$preview/catalog" &&
  python3 -m http.server 8000 --bind 127.0.0.1 --directory "$preview/catalog"
```

### 維護與自動更新

每個 App 的 Cask 放在 `Casks/`，命令列工具的 Formula 可放在 `Formula/`。目前只有 [來源清單](scripts/sources.json) 內的 Cask 會參加同步。其他專案與 Formula 各自維護。

[同步工作流程](https://github.com/hawkiyc-research/homebrew-tap/actions/workflows/sync-casks.yml) 可由專案的發行流程或維護者手動觸發。每次只查指定 Cask 對應的最新正式版。發行 Stein 時，請用 `vX.Y.Z` 標籤並附上 `Stein-X.Y.Z.zip`，例如 `v0.3.6` 和 `Stein-0.3.6.zip`。只有程式碼提交、標籤、草稿或預發行版時，Tap 會保留現有版本。同步不會建立發行版或在使用者的電腦上安裝更新。

1. 讀取工作會核對專案識別碼、發行版本、檔名、下載網址與 GitHub 提供的 SHA-256。若有新版，會下載 ZIP，計算 SHA-256 並檢查 App 識別碼、版本、最低 macOS 版本、arm64 執行檔與必要元件。校驗碼可核對下載內容，無法替代 Apple 簽章與公證。
2. 若驗證通過且版本較新，獨立的發布工作只會將新版號和 SHA-256 提交到 Tap 的 `main`。工作使用限於此倉庫的短效 `GITHUB_TOKEN`。同版換檔、降版、缺檔或驗證失敗時，該 Cask 會保留原版。請檢查 Actions 紀錄並修正來源。如需更換已發布的檔案，請發行新版本。
3. Stein 和 SteinUpdater 使用同一個倉庫，分別追蹤 `vX.Y.Z` 與 `updater-vA.B.C`。後者的附件為 `SteinUpdater-A.B.C.zip`。每次只驗證指定元件，並核對交接協定。Linux 上的同步工作以 OpenSSL 驗證程式與內嵌工具的 CMS 簽章，核對簽署憑證指紋、執行檔各分頁及資源檔。若簽章格式改變或檢查失敗，同步會停止。另一個元件的版號和 SHA-256 維持不變。簽署在發行者的 Mac 完成，Tap 只需要公開指紋。

   可在 **Actions → Sync Homebrew casks → Run workflow** 選擇 `main`，輸入 Cask 名稱（例如 `stein`）。勾選 `dry_run` 只驗證與預覽。不同套件可以同時驗證，只有寫入 `main` 時需要排隊。發布前會重新讀取最新的 `main`，若目標 Cask、驗證腳本或工作流程已變更，就停止該次發布。網站部署不會阻塞後續的 Cask 發布。若流程執行時有其他提交導致推送被拒，確認最新內容後再執行一次。

要替 App 啟用發行同步，請先檢查封裝與平台需求，建立對應 Cask，再把專案識別碼和檔案規格加入來源清單。在來源專案獨立設定授權，觸發 `main` 上的 `sync-casks.yml` 並傳入 `cask` 名稱。目前同步工具支援此組織採用相同發行格式的單一 arm64 App ZIP。架構、簽章方式或安裝步驟變動時，請先檢查並更新套件定義及驗證規則。可在倉庫根目錄用 Python 3.9 以上版本與 curl 執行唯讀檢查。驗證 Stein 與 SteinUpdater 時，Linux 需要 OpenSSL 3 或更新版本，macOS 使用內建的 `codesign`。

```sh
python3 -B -m unittest discover -s tests
python3 -B scripts/sync_casks.py scan --verify-current
```

---

## English

### Upgrade an older version of Stein

**Stein 0.4.0 and earlier cannot update themselves.** Leave Stein unchecked in the old update list. Wait for the current batch to finish, then quit Stein with ⌘Q. Closing the window leaves it running in the background.

**Installed with Homebrew**

If you installed Stein 0.4.0 or earlier with Homebrew, run these three commands manually in Terminal. First, use `brew trust` to trust the SteinUpdater cask. `brew update` refreshes package information. `brew upgrade` upgrades Stein and installs SteinUpdater automatically.

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew update
brew upgrade --cask hawkiyc-research/tap/stein
```

**Installed from a GitHub ZIP**

[Download the latest Stein ZIP](https://github.com/hawkiyc-research/Stein/releases/latest). Extract it and replace `/Applications/Stein.app`. Keep the settings folder intact. Copying the app alone does not register it with Homebrew. Even on 0.5.0 or later, ZIP-only installations need new downloads for future updates.

**Want Homebrew to manage your ZIP installation?** Check that the replacement is an official release with the same version and build number as the current cask. Keep Stein closed and run the commands below. If Homebrew reports a mismatch, stop and check your copy before proceeding.

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew update
brew install --cask --adopt hawkiyc-research/tap/stein
```

In-app updates from 0.5.0 onward require Homebrew to manage both Stein and SteinUpdater. Reopen Stein, allow App Management for each app and background activity for Stein, then select Stein in the monitoring list.

**[Browse the catalog](https://hawkiyc-research.github.io/homebrew-tap/en/)** · [Install and update Stein](https://hawkiyc-research.github.io/homebrew-tap/en/cask/stein/) · [Install and update Session History Exporter](https://hawkiyc-research.github.io/homebrew-tap/en/cask/session-history-exporter/) · [Install and update NotchFit](https://hawkiyc-research.github.io/homebrew-tap/en/cask/notchfit/)

This third-party [Homebrew tap](https://docs.brew.sh/Taps) is maintained by [hawkiyc-research](https://github.com/hawkiyc-research). Each project hosts its own source, releases and downloads. This repository provides the package definitions Homebrew uses for installation and upgrades.

| Tool | Purpose | Requirements | Definition |
| --- | --- | --- | --- |
| [Stein](https://github.com/hawkiyc-research/Stein#english) | Check and selectively update apps, command-line tools and libraries installed through Homebrew | Apple silicon, macOS 14 or later | [Cask](Casks/stein.rb) |
| [Session History Exporter](https://github.com/hawkiyc-research/session-history-exporter#english) | Export local ChatGPT (Codex), Claude Code and Antigravity conversations to Markdown, JSON, CSV or plain text | Apple silicon, macOS 14 or later | [Cask](Casks/session-history-exporter.rb) |
| [NotchFit](https://github.com/hawkiyc-research/NotchFit#english) | Hide the MacBook notch in a black menu bar, with the wallpaper fitted below it | Apple silicon, macOS 27 or later, a MacBook with a notch or the Dynamic Island | [Cask](Casks/notchfit.rb) |

### Install Stein

Install [Homebrew](https://brew.sh/) first. The first command trusts only the SteinUpdater cask. You don’t need to [trust the entire tap](https://docs.brew.sh/Tap-Trust). The second command adds the tap and installs Stein along with its dependency, SteinUpdater. If Homebrew prompts for confirmation, check the source and package names before accepting.

```sh
brew trust --cask hawkiyc-research/tap/stein-updater
brew install --cask hawkiyc-research/tap/stein
```

> From 0.5.0 onward, Stein.app and SteinUpdater.app have distinct bundle IDs and share a stable self-signed certificate. Neither app is notarized by Apple. macOS may block each separately at first launch or after an update. If Apple cannot verify the app, click Done. Check the source and release files. Only if you trust that copy, go to System Settings → Privacy & Security, click Open Anyway next to the blocked app and confirm Open. If the other app is blocked, check its name and repeat. Stop if macOS reports malware or damage. [Apple’s guide to opening apps safely](https://support.apple.com/en-us/102445)
>
> Open Anyway only affects launching the app. Check App Management separately for both apps, and Background Activity for Stein. The first migration from an ad hoc build or a change of signing identity may require fresh approval. If prompted again, reopen App Management, allow the new version and retry unfinished updates in Stein.

**Still seeing App Management alerts after restarting your Mac?**

You may see a macOS App Management notification no matter how you installed Stein. Stein requests access during setup, before the first update. This also applies to ZIP installations and builds from source.

Homebrew installs both `Stein.app` and `SteinUpdater.app`. macOS treats them as separate apps. Each requests App Management access independently, so you may see two notifications, one for each app.

macOS may create a notification before you grant access and show it for the first time or again at the next login. Check System Settings → Privacy & Security → App Management and the corresponding indicators in Stein. If access is allowed and no update was blocked, clear the matching old alerts individually in Notification Center. If an alert returns or an update is blocked, [check permissions and the update result](https://github.com/hawkiyc-research/Stein#app-management-alerts-after-approval).

### Update or remove Stein

Starting with 0.5.0, allow App Management for Stein and [SteinUpdater](Casks/stein-updater.rb), then select Stein to manage the pair. Their versions are independent. Only outdated components are upgraded, with SteinUpdater going first if both need updates. Homebrew keeps the companion in `$(brew --prefix)/libexec/stein/SteinUpdater.app`. You can leave it closed.

To uninstall, disable Stein’s background activity in System Settings and quit the app. The following command preserves your monitoring list and reminders. Adding `--zap` removes those settings too.

```sh
brew uninstall --cask hawkiyc-research/tap/stein hawkiyc-research/tap/stein-updater
```

### Install, update or remove Session History Exporter

```sh
brew install --cask hawkiyc-research/tap/session-history-exporter
```

**First launch** — From 0.1.1 on, the app is signed with a fixed self-signed certificate. It has not been notarized by Apple, so macOS blocks the first launch. Updating from 0.1.0 needs one more approval; later Homebrew updates keep it. Verify the source and review the [first launch guide](https://github.com/hawkiyc-research/session-history-exporter#first-launch). Stop if macOS reports malware or damage.

```sh
brew update
brew upgrade --cask hawkiyc-research/tap/session-history-exporter
```

The following command preserves the app's preferences. Adding `--zap` removes them too. Conversations and exported files are not affected.

```sh
brew uninstall --cask hawkiyc-research/tap/session-history-exporter
```

### Install, update or remove NotchFit

```sh
brew install --cask hawkiyc-research/tap/notchfit
```

**First launch** — From 0.2.1 onward, NotchFit uses a stable self-signed certificate. It has not been notarized by Apple, so macOS blocks the first launch. Once allowed, updates through Homebrew keep that approval; updating from 0.2.0 asks once more. Verify the source and review the [first launch guide](https://github.com/hawkiyc-research/NotchFit#first-launch). Stop if macOS reports malware or damage.

```sh
brew update
brew upgrade --cask hawkiyc-research/tap/notchfit
```

Before uninstalling, turn off "Enabled" in the NotchFit menu and visit every desktop once so each gets its original wallpaper back, then turn off "Launch at Login". The following command preserves the settings and processed wallpapers. Adding `--zap` also moves them to the Trash. Your original photos are not affected.

```sh
brew uninstall --cask hawkiyc-research/tap/notchfit
```

### Package website

Search the [catalog](https://hawkiyc-research.github.io/homebrew-tap/en/) by name or description. Each page shows the version available in this tap, install, upgrade and uninstall commands, and links to the definition and project. A release date appears when the matching GitHub release can be identified.

#### Adding or maintaining a package page

1. Place a valid cask in `Casks/` or a formula in `Formula/`. On a regular push or merge to `main`, the [Pages workflow](https://github.com/hawkiyc-research/homebrew-tap/actions/workflows/pages.yml) discovers `.rb` files recursively, reads their metadata with Homebrew, and generates `cask/<name>/` or `formula/<name>/` plus English pages under `en/`. Renaming or removing a package removes the old page on the next successful deployment. Listing a package is independent of release sync enrollment.
2. Both icons and translations are optional. Place a PNG at `site/icons/cask/<name>.png` or `site/icons/formula/<name>.png`. Add Traditional Chinese descriptions and caveats under the same package path in [site/zh-Hant.json](site/zh-Hant.json). Missing entries fall back to a category icon and Homebrew text.
3. Workflows pushing to `main` with `GITHUB_TOKEN` should call [pages.yml](.github/workflows/pages.yml) after a successful push. See the `pages` job in [sync-casks.yml](.github/workflows/sync-casks.yml). The existing sync skips deployment on dry runs and unchanged versions. To rebuild manually, select `main` in **Actions → Publish Homebrew catalog → Run workflow**.

The site uses Homebrew on Ubuntu 24.04. Platform and processor requirements come from the package definitions. To preview on Linux or macOS, first check that Homebrew has loaded the same tap contents and that you trust the definitions. These commands write a fresh site and serve it on localhost. A mismatch in package origin or source checksum stops the build.

```sh
preview="$(mktemp -d)"
python3 -B -m scripts.build_site --output "$preview/catalog" &&
  python3 -m http.server 8000 --bind 127.0.0.1 --directory "$preview/catalog"
```

### Maintenance and automatic updates

Place each app’s cask in `Casks/` and command-line formulae in `Formula/`. Only casks in the [source list](scripts/sources.json) participate in the sync. Other projects and formulae are maintained separately.

The [sync workflow](https://github.com/hawkiyc-research/homebrew-tap/actions/workflows/sync-casks.yml) can be triggered by the project’s release workflow or manually by a maintainer. Each run checks the latest stable GitHub release for exactly one named cask. To release Stein, tag it `vX.Y.Z` and attach `Stein-X.Y.Z.zip`, for example `v0.3.6` and `Stein-0.3.6.zip`. Commits, tags alone, drafts and prereleases leave the tap unchanged. Sync does not build releases or install updates on users’ computers.

1. A read-only job checks the project ID, version, filename, download URL and SHA-256 published by GitHub. For a new version it downloads the ZIP, computes its SHA-256 and checks the bundle ID, version, minimum macOS, arm64 executables and required components. A checksum verifies the download. Apple signing and notarization are separate checks.
2. If a newer release passes validation, a separate job commits only the new version and SHA-256 to the tap’s `main` branch. It uses the repository’s short-lived `GITHUB_TOKEN`. Replaced assets with the same version, downgrades, missing files and failed checks leave that cask unchanged. Review the Actions logs and fix the source. Publish a new version to replace an existing download.
3. Stein and SteinUpdater share a repository and track separate tags, `vX.Y.Z` and `updater-vA.B.C`. Attach `SteinUpdater-A.B.C.zip` to the latter. Each run checks the requested component and its handoff protocol. On Linux, the sync job uses OpenSSL to verify the CMS signatures of the app and its helpers. It checks the signing certificate fingerprint, executable pages and sealed resources. An unexpected signature format or a failed check stops the sync. The other component keeps its version and SHA-256. Signing takes place on the maintainer’s Mac. The tap uses only the public fingerprint.

   Under **Actions → Sync Homebrew casks → Run workflow**, select `main` and enter a cask name such as `stein`. Enable `dry_run` to preview the update without publishing. Packages can be verified in parallel. Only writes to `main` are queued. Each writer reads the latest `main` and stops if the target cask, validation scripts or workflows have changed. Site deployment does not hold up other cask updates. If another commit causes the push to fail, review the new state and rerun the workflow.

To enroll another app in release sync, review its packaging and platform requirements, create its cask and add its repository ID and asset details to the source list. For release-triggered sync, configure authorization separately for the source project and dispatch `sync-casks.yml` on `main` with the `cask` name. The sync tool supports single-app arm64 ZIPs in this organization that follow the same release format. Review the cask and checks when the architecture, signing method or installation steps change. Run these read-only checks from the repository root with Python 3.9 or later and curl. Verifying Stein and SteinUpdater requires OpenSSL 3 or later on Linux or the built-in `codesign` on macOS.

```sh
python3 -B -m unittest discover -s tests
python3 -B scripts/sync_casks.py scan --verify-current
```
