# -*- coding: utf-8 -*-
"""
寄發 2026 秋季實戰家教班（第 1 講、第 2 講、第 3 講）完整教學簡報 PDF
予其餘三位正式學員：蔡佩真、李淑芬、陳豊鍾
嚴格遵守對外品牌紅線：統一使用「生活管家，就醬點！」與「生活管家」，零內部代號。
"""
import smtplib
import sys
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

ROOT_DIR = Path(r"c:\Users\lenovo\我的雲端硬碟\00_Master_Polaris")
ENV_PATH = ROOT_DIR / ".secrets.env"
DESKTOP = Path(r"C:\Users\lenovo\Desktop")


def load_env(path: Path) -> dict:
    env = {}
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env


ATTACHMENTS = [
    (DESKTOP / "第1講教學簡報.pdf", "第1講教學簡報_NotebookLM漏斗深挖提示法.pdf"),
    (DESKTOP / "第2講教學簡報.pdf", "第2講教學簡報_Antigravity與Meta自動發文串接.pdf"),
    (DESKTOP / "第3講教學簡報.pdf", "第3講教學簡報_商業資料架構與AI擬人化工程.pdf"),
]

REMAINING_STUDENTS = [
    {"full_name": "蔡佩真", "short_name": "佩真", "email": "peichen06@gmail.com"},
    {"full_name": "李淑芬", "short_name": "淑芬", "email": "a828603@yahoo.com.tw"},
    {"full_name": "陳豊鍾", "short_name": "豊鍾", "email": "jimchenlichung@gmail.com"},
]


def build_message(gmail_user: str, full_name: str, short_name: str, email_addr: str, loaded_pdfs: list) -> EmailMessage:
    subject = "【課後完整教材】生活管家 2026 秋季 AI 實戰家教班（第 1～3 講完整教學簡報 PDF）"

    plain_text = f"""{short_name}您好：

謝謝您這陣子一起參與「生活管家 · 2026 秋季 AI 實戰家教班」！
我們已幫您把三堂課的完整教學簡報整理成高清晰 PDF 檔案（隨信附上 3 份附件），方便您在電腦或平板上隨時翻閱複習：

1. 【第 1 講 · 大腦】NotebookLM 深度應用 ✕ 漏斗式三層深挖提示法（共 12 頁）
2. 【第 2 講 · 手腳】Antigravity 操作 ✕ Meta 官方自動發文 10 步黃金發射台 SOP（共 11 頁）
3. 【第 3 講 · 靈魂】商業資料與價格架構 ✕ AI 擬人化工程（共 27 頁，含 12 組實戰提示詞）

💡 複習小撇步：
簡報 PDF 裡面的所有「實戰 Prompt 提示詞」都是文字格式，您可以直接用滑鼠反白複製、貼進對話視窗跟著練習！
平常實際操作時若有任何卡關的地方，隨時在 LINE 跟我們說一聲，我們一直都在。

祝 順心如意、生意興隆！

生活管家，就醬點！
創辦人 陳品碩（闆仔）＆ 教學團隊 敬上
地址：台東市正氣北路166巷90號（生活管家·家宅總部）
官方 LINE：https://lin.ee/z83YSq6
"""

    html_body = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft JhengHei", sans-serif; line-height: 1.7; color: #1e293b; background-color: #f8fafc; margin: 0; padding: 20px; }}
  .container {{ max-width: 620px; margin: 0 auto; background: #ffffff; border-radius: 10px; border: 1px solid #e2e8f0; overflow: hidden; }}
  .header {{ background: #0d1117; color: #ffffff; padding: 26px 24px; text-align: center; border-bottom: 3px solid #f59e0b; }}
  .badge {{ display: inline-block; background: #f59e0b; color: #0d1117; padding: 4px 12px; border-radius: 999px; font-size: 12px; font-weight: 800; margin-bottom: 10px; }}
  .header h1 {{ margin: 0; font-size: 20px; color: #fbbf24; letter-spacing: 0.5px; }}
  .header p {{ margin: 6px 0 0; font-size: 14px; color: #cbd5e1; }}
  .content {{ padding: 28px 26px; }}
  .deck-box {{ background: #fffbeb; border-left: 4px solid #f59e0b; padding: 16px 18px; margin: 20px 0; border-radius: 0 8px 8px 0; }}
  .deck-box h3 {{ margin: 0 0 10px; color: #b45309; font-size: 16px; }}
  .deck-box ul {{ margin: 0; padding-left: 20px; }}
  .deck-box li {{ margin-bottom: 8px; color: #334155; }}
  .tip-box {{ background: #f1f5f9; border-radius: 8px; padding: 14px 18px; font-size: 14px; color: #334155; margin-top: 18px; }}
  .footer {{ background: #f8fafc; padding: 18px 24px; font-size: 13px; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <div class="badge">生活管家 ｜ 2026 秋季實戰家教班</div>
    <h1>第 1～3 講完整教學簡報 PDF</h1>
    <p>大腦智囊 ✕ 自動發射台 ✕ 專屬數位店長 三部曲教材全收錄</p>
  </div>
  <div class="content">
    <p>親愛的 <strong>{short_name}</strong> 您好：</p>
    <p>謝謝您參與<strong>「生活管家 · 2026 秋季 AI 實戰家教班」</strong>！我們已將三堂課的完整教學簡報整理成高清晰 16:9 PDF 檔案（隨信附上 3 份附件），方便您在筆電或平板上隨時打開複習：</p>

    <div class="deck-box">
      <h3>📎 隨信附件教材一覽（共 3 份 PDF）</h3>
      <ul>
        <li><strong>第 1 講 · 大腦（12 頁）</strong>：NotebookLM 深度應用 ✕ 漏斗式三層深挖提示法</li>
        <li><strong>第 2 講 · 手腳（11 頁）</strong>：Antigravity 操作 ✕ Meta 官方自動發文 10 步黃金發射台 SOP</li>
        <li><strong>第 3 講 · 靈魂（27 頁）</strong>：商業資料與價格架構 ✕ AI 擬人化工程（含最新 12 組實戰提示詞）</li>
      </ul>
    </div>

    <div class="tip-box">
      💡 <strong>貼心小提醒</strong>：這三份 PDF 裡的提示詞皆為可選取文字，練習時直接用滑鼠反白複製、貼給 AI 就能一步一步跟著實作！若操作上有任何卡關的地方，隨時在 LINE 找我們聊聊。
    </div>

    <p style="margin-top: 24px;">祝您操作順手、事半功倍！</p>
    <p style="margin-top: 16px; font-weight: bold; color: #0f172a;">生活管家，就醬點！<br>創辦人 陳品碩（闆仔）＆ 教學團隊 敬上</p>
  </div>
  <div class="footer">
    📍 生活管家·家宅總部 ｜ 台東市正氣北路166巷90號<br>
    💬 官方 LINE 諮詢：<a href="https://lin.ee/z83YSq6" style="color: #2563eb; text-decoration: none;">https://lin.ee/z83YSq6</a>
  </div>
</div>
</body>
</html>
"""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr(("生活管家 闆仔", gmail_user))
    msg["To"] = formataddr((full_name, email_addr))
    msg.set_content(plain_text)
    msg.add_alternative(html_body, subtype="html")

    for pdf_bytes, attach_name in loaded_pdfs:
        msg.add_attachment(
            pdf_bytes,
            maintype="application",
            subtype="pdf",
            filename=attach_name,
        )
    return msg


def main():
    env = load_env(ENV_PATH)
    gmail_user = env.get("GMAIL_USER")
    gmail_pwd = env.get("GMAIL_APP_PASSWORD")

    if not gmail_user or not gmail_pwd:
        raise RuntimeError("未找到 GMAIL_USER 或 GMAIL_APP_PASSWORD 設定")

    loaded_pdfs = []
    total_bytes = 0
    for file_path, attach_name in ATTACHMENTS:
        if not file_path.exists():
            raise FileNotFoundError(f"找不到簡報檔案：{file_path}")
        b = file_path.read_bytes()
        total_bytes += len(b)
        loaded_pdfs.append((b, attach_name))
        print(f"📎 已載入附件: {attach_name} ({len(b):,} bytes)")

    print(f"📦 每封附件總大小: {total_bytes / (1024 * 1024):.2f} MB\n")

    sent = 0
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=90) as server:
        server.login(gmail_user, gmail_pwd)
        for s in REMAINING_STUDENTS:
            full_name = s["full_name"]
            short_name = s["short_name"]
            email_addr = s["email"]
            print(f"🚀 正在寄送至 {full_name} <{email_addr}>...")
            msg = build_message(gmail_user, full_name, short_name, email_addr, loaded_pdfs)
            server.send_message(msg)
            print(f"✅ 成功寄出：{full_name} ({email_addr})")
            sent += 1

    print(f"\n🎉 全部寄送完畢！本次成功寄出 {sent} / {len(REMAINING_STUDENTS)} 封（全班 4 位學員皆已收齊）！")


if __name__ == "__main__":
    main()
