# SoloLexis — App Store Connect 提审清单（非大陆区）

版本：2.3.0 · 英文界面 · 个人开发者账号 · 目标：先上非中国大陆地区

## 1. 地区与合规（决定性一步）

**App → 定价与可售地区（App Information → Availability）**
- [ ] **不勾选 China mainland（中国大陆）**；其余目标地区按需勾选（美国、中国香港、中国澳门、中国台湾、日本、英国等）
- [ ] 由于不含中国大陆，AIGC 与 Security Assessment 两项声明**无需填写、无需提交任何备案材料**
- [ ] 若后续要进中国大陆：用 `--features mainland-compliance` 单独构建（`core` / `src-tauri` 已加该 feature，锁定只能使用已备案的通义千问端点），并到阿里云百炼以个人身份申请盖章合作证明，在 App 合规页 AIGC 选「是」填 `ZheJiang-TongYiQianWen-20230901` + `网信算备 330110507206401230035号`；安全评估选「否」
- [ ] 后续若想进大陆，另按「个人身份申请阿里云百炼合作证明 → 补 AI 生成标识与备案公示 → 提交合规声明」流程走，不影响本次提审

**App 合规（App Compliance）**
- [ ] 如后台在未勾选中国大陆时仍显示两项声明，按实际功能填「是」也不触发大陆区材料校验；若可留空则留空即可
- [ ] 中国大陆 App Store 的 2027-01-31 截止日只针对「已在中国大陆区上架」的现有 App，新 App 不勾选中国大陆即不受影响

## 2. 基础字段（App Information）

| 字段 | 值 |
| :--- | :--- |
| App Name | `SoloLexis` |
| Subtitle | `Quiet Language Practice`（23 / 30 字符） |
| Category（主） | Education |
| Promotional Text | 见 `appstore/asc-listing-en.md`（169 / 170 字符） |
| Description | 见 `appstore/asc-listing-en.md`（3867 / 4000 字符） |
| Keywords | 见 `appstore/asc-listing-en.md`（98 / 100 字符，无空格逗号分隔） |
| Technical Support URL | `https://github.com/sky-jiangcheng/sololexis/issues` |
| Marketing URL | `https://github.com/sky-jiangcheng/sololexis` |
| Privacy Policy URL | `https://github.com/sky-jiangcheng/sololexis/blob/main/PRIVACY.md` |
| Copyright | `2026 sky-jiangcheng and SoloLexis contributors`（文本字段，非 URL） |

> 完整可直接复制的英文文案：`appstore/asc-listing-en.md`。

## 3. 待办：App Store Connect 显示名改为 SoloLexis

- 当前 iOS bundle id 冻结在 `app.opensay.desktop.ios`（Apple 侧描述文件 "OpenSay App Store" 不可改名），TestFlight / App Store Connect 的 App 记录可能仍显示旧名 OpenSay
- [ ] 用「账户持有人」或「管理」职能登录 App Store Connect → App → App Information → Name 改成 `SoloLexis`；**不要动 Bundle ID**
- [ ] 改完后 TestFlight 列表里就能直接看到 SoloLexis

## 4. 素材对应目录

**App 预览（App Preview，1920×886 横 / 886×1920 竖；iPad 1600×1200 横 / 1200×1600 竖）**
- `appstore/connect/preview-1920x886.png`、`appstore/connect/preview-886x1920.png`（iPhone）
- `appstore/connect/preview-1600x1200.png`、`appstore/connect/preview-1200x1600.png`（13" iPad）

**App 截屏（App Screenshots，每尺寸 4 张，顺序：首页 → 对话反馈 → 写作 → 设置）**

| 尺寸 | 目录 |
| :--- | :--- |
| 2556 × 1179（6.9" 横） | `appstore/connect/screenshots-2556x1179/` |
| 1179 × 2556（6.9" 竖） | `appstore/connect/screenshots-1179x2556/` |
| 2622 × 1206（6.5" 横） | `appstore/connect/screenshots-2622x1206/` |
| 1206 × 2622（6.5" 竖） | `appstore/connect/screenshots-1206x2622/` |
| 2732 × 2048（13" iPad 横） | `appstore/connect/screenshots-2732x2048/` |
| 2048 × 2732（13" iPad 竖） | `appstore/connect/screenshots-2048x2732/` |
| 2752 × 2064（13" iPad 横） | `appstore/connect/screenshots-2752x2064/` |
| 2064 × 2752（13" iPad 竖） | `appstore/connect/screenshots-2064x2752/` |

**宣传图（按需用于产品页/外部宣传，非 App Store 必填）**
- `appstore/promo/promo-5244x2950.png`（16:9）
- `appstore/promo/promo-3840x1646.png`（21:9）

**搜索结果素材（Search Results）**

| 尺寸 | 文件 |
| :--- | :--- |
| 5244 × 2950 | `appstore/search-results/search-5244x2950.png` |
| 3840 × 2560 | `appstore/search-results/search-3840x2560.png` |
| 1920 × 1280 | `appstore/search-results/search-1920x1280.png` |

生成脚本：`scripts/render-search-results.py`

**6.9" 竖版底图与生成脚本（备查）**
- `appstore/ios/01-home.png` … `04-settings.png`（1320×2868）
- `scripts/capture-ios-screenshots.mjs`、`scripts/capture-ipad-screenshots.mjs`、`scripts/render-appstore-connect-assets.py`、`scripts/render-appstore-promo.py`

## 5. 提审前核对

- [ ] 等 v2.3.0 的 iOS 构建（如 2.3.0 (62.1)）在 App Store Connect 显示、**不再是 Missing Compliance**
- [ ] 将该构建加入 TestFlight 外部测试组的公开链接，并替换旧 56.1 / 57.1
- [ ] 确认构建带 `ITSAppUsesNonExemptEncryption = NO` 与 `NSMicrophoneUsageDescription`（CI 已双校验）
- [ ] 90725（iOS 26.5 SDK）是 2027-04 才生效的预告警告，不阻塞本次提审；CI 已加 Xcode 27+ 自动切换
- [ ] 隐私政策 URL 如被要求，需另备一份英文隐私政策页（基于本地优先、练习数据不上传）
- [ ] 提交 App Review 时，审核备注可说明：本地优先、用户自带模型/API Key、练习内容仅存本机
