# Notification Enhancement - Both Ways

Receive notifications via **BOTH** email AND Odoo inbox simultaneously.

---

## Overview

By default, Odoo users can choose to receive notifications either by **email** or in their **Odoo inbox** - but not both. This module adds a third option: **"Handle by both ways"**, allowing users to receive notifications through both channels at the same time.

**Perfect for users who:**
- Want immediate email alerts for mobile access
- Also want to track and manage messages within Odoo
- Need redundant notification channels for important communications

---

## Features

- **Dual Notification Delivery** - Receive every notification in both your email inbox AND Odoo inbox
- **One-Click Setup** - Simple preference setting, no complex configuration required
- **Security Built-in** - Option available only for internal users (not portal users)
- **Seamless Integration** - Works with all existing Odoo notification features
- **No Duplicates** - Smart architecture ensures clean notification records

---

## Requirements

| Requirement | Version |
|-------------|---------|
| Odoo | 18.0 |
| Dependencies | `mail` (included in Odoo) |

---

## Installation

1. Copy the module **woow_notification_enhancement** to your odoo server. If you use Samba Share, copy to path `\addon_configs\local_odoo\odoo_custom_addons`.
2. Restart odoo. You can restart odoo in HomeAssistant addon.
3. Install module
   - Go to **Apps** menu in Odoo
   - Click **Update Apps List** (enable Developer Mode if not visible)
   - Search for **woow_notification_enhancement**
   - Click **Install**

---

## User Guide

### How to Enable "Both Ways" Notifications

1. Click your **user avatar** in the top-right corner
2. Select **Preferences** (or go to Settings > Users & Companies > Users > Select your user)
3. Find the **Notification** section
4. Change the notification type to **"Handle by both ways"**
5. Click **Save**

### What to Expect

After enabling "Handle by both ways":

- **Email**: You will receive email notifications for messages, mentions, and activities
- **Odoo Inbox**: The same notifications will appear in your Odoo inbox (bell icon)
- **Tracking**: Both channels are linked - marking as read in inbox doesn't affect email (and vice versa)
- **Delivery status**: the email is tracked like any Odoo notification email (delivered, failed, bounced); a failed email can be resent
- **Browser push**: you get the same browser push notifications as "Handle in Odoo" users

---

## Important Notes

- **Internal Users Only**: This feature is only available for internal users. Portal users cannot use the "both ways" option due to security restrictions.
- **Automatic Group Assignment**: When you enable "both ways", the system automatically adds you to the inbox notification group.
- **Uninstallation**: If this module is uninstalled, users with "both ways" selected will automatically revert to the default "email" notification type (and leave the inbox notification group).

---

## License

This module is licensed under **LGPL-3** (GNU Lesser General Public License v3); see [LICENSE](LICENSE) and [COPYING](COPYING).

Since 18.0.1.1.0 the module extends Odoo's own notification methods (`super()`) instead of replacing them, so Odoo fixes to those methods apply as they are released. See [CHANGELOG](woow_notification_enhancement/CHANGELOG.md).

---

## Support

**Author**: WOOWTECH
**Website**: [https://github.com/WOOWTECH/woow_notification_enhancement](https://github.com/WOOWTECH/woow_notification_enhancement)

For issues, feature requests, or contributions, please contact the author or submit via the repository.

---

---

# 通知增強 - 雙向發送

同時透過電子郵件**和** Odoo 收件匣接收通知。

---

## 概述

Odoo 預設情況下，使用者只能選擇透過**電子郵件**或 **Odoo 收件匣**其中一種方式接收通知。此模組新增第三個選項：**「雙向處理」**，讓使用者可以同時透過兩個管道接收通知。

**適合以下使用者：**
- 需要即時電子郵件提醒以便行動裝置存取
- 同時希望在 Odoo 內追蹤和管理訊息
- 需要重要通訊的備援通知管道

---

## 功能特點

- **雙重通知發送** - 在電子郵件收件匣和 Odoo 收件匣同時收到每則通知
- **一鍵設定** - 簡單的偏好設定，無需複雜配置
- **內建安全機制** - 此選項僅供內部使用者使用（不適用於入口網站使用者）
- **無縫整合** - 與所有現有 Odoo 通知功能相容
- **無重複記錄** - 智慧架構確保通知記錄整潔

---

## 系統需求

| 需求 | 版本 |
|------|------|
| Odoo | 18.0 |
| 相依模組 | `mail`（Odoo 內建）|

---

## 安裝指南

### 步驟 1：下載模組

將此模組**woow_notification_enhancement**下載或複製到您的 Odoo 附加模組目錄：

### 步驟 2：重啟 odoo server

### 步驟 3：更新應用程式清單

1. 以管理員身分登入 Odoo
2. 啟用**開發者模式**（設定 > 一般設定 > 開發者工具）
3. 前往**應用程式**選單
4. 點擊**更新應用程式清單**
5. 確認更新

### 步驟 4：安裝模組

1. 在**應用程式**選單中，移除「應用程式」篩選條件
2. 搜尋 **woow_notification_enhancement** 
3. 點擊**安裝**

---

## 使用指南

### 如何啟用「雙向處理」通知

1. 點擊右上角的**使用者頭像**
2. 選擇**偏好設定**（或前往 設定 > 使用者與公司 > 使用者 > 選擇您的使用者）
3. 找到**通知**區段
4. 將通知類型變更為**「雙向處理」**
5. 點擊**儲存**

### 預期結果

啟用「雙向處理」後：

- **電子郵件**：您將收到訊息、提及和活動的電子郵件通知
- **Odoo 收件匣**：相同的通知將出現在您的 Odoo 收件匣中（鈴鐺圖示）
- **追蹤**：兩個管道相互連結 - 在收件匣中標記為已讀不會影響電子郵件（反之亦然）
- **寄送狀態**：這封郵件和 Odoo 其他通知郵件一樣會追蹤狀態（已送達、失敗、退信），寄送失敗可以重新寄送
- **瀏覽器推播**：和選「在 Odoo 中處理」的使用者收到一樣的瀏覽器推播通知

---

## 重要注意事項

- **僅限內部使用者**：此功能僅適用於內部使用者。基於安全限制，入口網站使用者無法使用「雙向處理」選項。
- **自動群組指派**：啟用「雙向處理」時，系統會自動將您加入收件匣通知群組。
- **解除安裝**：如果此模組被解除安裝，選擇「雙向處理」的使用者將自動恢復為預設的「電子郵件」通知類型（並移出收件匣通知群組）。

---

## 授權

此模組採用 **LGPL-3**（GNU 較寬鬆通用公共授權第 3 版）授權，全文見 [LICENSE](LICENSE) 與 [COPYING](COPYING)。

自 18.0.1.1.0 起，本模組改為擴充（呼叫 `super()`）Odoo 本身的通知方法，不再取代它們，Odoo 對這些方法的修正會直接生效。詳見 [變更紀錄](woow_notification_enhancement/CHANGELOG.md)。

---

## 支援

**作者**：WOOWTECH
**網站**：[https://github.com/WOOWTECH/woow_notification_enhancement](https://github.com/WOOWTECH/woow_notification_enhancement)

如有問題、功能請求或貢獻，請聯繫作者或透過儲存庫提交。
