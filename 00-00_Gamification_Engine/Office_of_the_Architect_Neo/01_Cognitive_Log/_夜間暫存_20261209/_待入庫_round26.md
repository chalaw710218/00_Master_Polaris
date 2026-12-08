## 第 26 輪｜textContent 防禦 XSS 做法與限制：建立純文字節點不解析 HTML，但不可用於不可信 script 或 style
- 網址：https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
- 逐字摘句：When displaying text with JavaScript, assign it to the textContent property of an ordinary element such as a <div>...Do not use it for untrusted script or style
- 核心事實：用 JavaScript 顯示文字時應指派給一般元素的 textContent 屬性以建立不解析 HTML 的純文字節點，但不可用於不可信的 script 或 style 內容。
