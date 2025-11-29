from flask import Flask, request, abort
import os

from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage

# --- 1. 設定 LINE Channel 金鑰 (請替換為您的金鑰) ---
CHANNEL_ACCESS_TOKEN = os.environ.get("CHANNEL_ACCESS_TOKEN")
CHANNEL_SECRET =os.environ.get("CHANNEL_SECRET")           

app = Flask(__name__)

# 初始化 LINE Bot API 和 Webhook Handler
line_bot_api = LineBotApi(CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(CHANNEL_SECRET)

# --- 2. 接收 LINE 傳來的訊息 (Webhook URL 的入口) ---
# 確保這個路由名稱是 "/callback"，與您在 LINE 後台設定的一致
@app.route("/callback", methods=['POST'])
def callback():
    # 取得 X-Line-Signature 標頭值 (用於驗證請求是否來自 LINE)
    signature = request.headers['X-Line-Signature']

    # 取得請求主體內容
    body = request.get_data(as_text=True)
    app.logger.info("Request body: " + body)

    try:
        # 處理 Webhook 事件
        handler.handle(body, signature)
    except InvalidSignatureError:
        print("Invalid signature. Please check your channel access token/secret.")
        abort(400)

    # 必須回傳狀態碼 200 (OK) 給 LINE 平台
    return 'OK'

# --- 3. 處理文字訊息事件 (機器人核心邏輯) ---
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_message = event.message.text.strip()
    reply_text = "抱歉，我不明白您的意思。這是留學諮詢服務，請輸入關鍵字如：申請流程、預約諮詢。"

    # --- 您的留學諮詢邏輯判斷 ---
    if user_message == "申請流程":
        reply_text = "好的，請告訴我想申請哪個國家？例如：美國留學。"
    elif user_message == "預約諮詢":
        reply_text = "請輸入您的姓名和聯繫方式，我們會盡快安排顧問為您服務。"
    
    # 回覆訊息給使用者
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )

# --- 4. 啟動 Flask 伺服器 ---
if __name__ == "__main__":
    # 使用 Port 8000 啟動，與 ngrok 連線埠一致
    port = int(os.environ.get("PORT", 8000))
    app.run(host='0.0.0.0', port=port)