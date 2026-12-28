# ResignIPA

macOS 上的 iOS IPA 本機重簽核心套件（**`ResignKit`**）與命令列工具（**`resign-ipa`**）。

你提供原始未加密 IPA、P12／PFX 憑證與描述檔，工具在 Mac 本機建立工作副本完成重簽，永遠保留原始檔並產生新的 IPA。`resign-ipa` 是單一 Universal（`arm64` + `x86_64`）執行檔，執行時不需要安裝 Xcode、不依賴額外執行環境，也不需要登入 Apple 帳號。

支援 **macOS 14 或更新版本**。不支援 App Store 加密 IPA、Watch App、App Clip 或含符號連結的 IPA。重新簽署不會延長描述檔的有效期限。

## 透過 Homebrew 安裝

```sh
brew install tom19830924/tap/resign-ipa
```

更新與移除：

```sh
brew update && brew upgrade tom19830924/tap/resign-ipa
brew uninstall tom19830924/tap/resign-ipa
```

## 使用方式

### 重簽並輸出 IPA

```sh
resign-ipa \
  --ipa "/path/to/App.ipa" \
  --p12 "/path/to/signing.p12" \
  --profile "/path/to/App.mobileprovision"
```

執行後依提示輸入 P12 密碼（輸入內容不會顯示，無密碼直接按 Enter）。預設會在原始 IPA 同資料夾產生 `App-signed.ipa`；同名時自動編號為 `App-signed-2.ipa`、`App-signed-3.ipa` 等。

### 檢查 IPA 內容

```sh
resign-ipa inspect "/path/to/App.ipa"
```

### 常用選項

| 選項 | 用途 |
| --- | --- |
| `-v`／`--version` | 顯示 `resign-ipa` 版號。 |
| `--output PATH`／`-o PATH` | 指定輸出 IPA 路徑（資料夾須已存在）。 |
| `--bundle-id ID` | 指定新的主 App Bundle ID，須符合描述檔；預設依描述檔決定。 |
| `--extension-profile ORIGINAL_ID=PATH` | 為 Extension 指定描述檔，以原始 Bundle ID 配對，可重複指定。 |
| `--app-group OLD=NEW` | 指定 App Group 對照，可重複指定。 |
| `--omit-capability NAME` | 略過 `health-records`、`healthkit-background` 或 `increased-memory`，可重複指定。 |
| `--device UDID` | 檢查描述檔是否包含指定裝置 UDID。 |
| `--password-env NAME` | 從指定環境變數讀取 P12 密碼（讀取後立即清除），供自動化使用。 |
| `--password-stdin` | 從標準輸入讀取 P12 密碼。 |
| `--json` | 輸出逐行 JSON 事件供外部程式整合。 |
| `--force` | 允許覆蓋既有輸出；仍禁止覆蓋原始 IPA、憑證與描述檔。 |

查看完整說明：

```sh
resign-ipa --help
```

## 作為 Swift Package 依賴（`ResignKit`）

在 `Package.swift` 加入：

```swift
dependencies: [
    .package(url: "https://github.com/tom19830924/ResignIPA.git", from: "<version>"),
]
```

請將 `<version>` 替換為 [Releases](https://github.com/tom19830924/ResignIPA/releases) 頁面的最新版本號，並在目標依賴 `.product(name: "ResignKit", package: "ResignIPA")`。

## 手動建置與測試

需要 macOS 14+ 與 Swift 6.0+（完整 Xcode）：

```sh
# 執行邏輯與封裝測試
swift test

# 執行完整測試（含使用拋棄式自簽憑證的原生 codesign / security 測試）
RESIGNIPA_RUN_NATIVE_TESTS=1 swift test

# 執行發佈打包腳本測試
python3 -B -m unittest discover -s Tools -v

# 建置 Universal Release 執行檔
swift build -c release --arch arm64 --arch x86_64
```

## 授權

本專案採用 [MIT License](LICENSE)。使用的 Swift 套件為 [ZIPFoundation](https://github.com/weichsel/ZIPFoundation) 與 [swift-argument-parser](https://github.com/apple/swift-argument-parser)（MIT／Apache-2.0 授權）。
