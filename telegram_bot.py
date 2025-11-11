import asyncio
import os
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
import httpx
import json

# Load .env from project root
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SSE_SERVER_URL = "http://localhost:8000"


class TelegramBot:
    def __init__(self):
        if not TELEGRAM_TOKEN:
            raise ValueError(
                "TELEGRAM_BOT_TOKEN not found in environment!\n"
                "Please create a .env file with your token:\n"
                "  cp .env.example .env\n"
                "  # Edit .env and add your TELEGRAM_BOT_TOKEN"
            )
        self.app = Application.builder().token(TELEGRAM_TOKEN).build()
        self.setup_handlers()

    def setup_handlers(self):
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🧠 Cortex-R Agent Ready!\n\n"
            "Send me any question and I'll use my tools to find the answer.\n\n"
            "Examples:\n"
            "- What's 25 + 17?\n"
            "- Find ASCII values of INDIA and sum their exponentials\n"
            "- Search for information about AI\n"
            "- What is the relationship between Cricket and Sachin?"
        )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Available capabilities:\n"
            "📊 Math operations\n"
            "📄 Document search\n"
            "🔍 Web search\n"
            "🧮 Complex calculations\n\n"
            "Just ask me anything!"
        )

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_query = update.message.text
        chat_id = update.effective_chat.id
        
        # Send thinking message
        thinking_msg = await update.message.reply_text("🤔 Processing your query...")
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                # Stream response from SSE server
                async with client.stream(
                    "POST",
                    f"{SSE_SERVER_URL}/query",
                    json={"query": user_query, "chat_id": str(chat_id)}
                ) as response:
                    current_text = ""
                    step_info = ""
                    
                    async for line in response.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        
                        data_str = line[6:]  # Remove "data: " prefix
                        if data_str.strip() == "[DONE]":
                            break
                        
                        try:
                            data = json.loads(data_str)
                            event_type = data.get("type")
                            
                            if event_type == "step":
                                step_info = f"🔄 Step {data['step']}: {data['stage']}"
                                await thinking_msg.edit_text(step_info)
                            
                            elif event_type == "perception":
                                intent = data.get("intent", "")
                                step_info = f"🧠 Intent: {intent}"
                                await thinking_msg.edit_text(step_info)
                            
                            elif event_type == "tool_call":
                                tool_name = data.get("tool_name", "")
                                step_info = f"⚙️ Using tool: {tool_name}"
                                await thinking_msg.edit_text(step_info)
                            
                            elif event_type == "tool_result":
                                result = data.get("result", "")[:100]
                                step_info = f"✅ Tool result: {result}..."
                                await thinking_msg.edit_text(step_info)
                            
                            elif event_type == "final_answer":
                                final_answer = data.get("answer", "")
                                await thinking_msg.delete()
                                await update.message.reply_text(f"💡 {final_answer}")
                                return
                            
                            elif event_type == "error":
                                error_msg = data.get("message", "Unknown error")
                                await thinking_msg.edit_text(f"❌ Error: {error_msg}")
                                return
                        
                        except json.JSONDecodeError:
                            continue
                    
                    # If we reach here without final answer
                    await thinking_msg.edit_text("⚠️ Query completed but no final answer received")
        
        except httpx.TimeoutException:
            await thinking_msg.edit_text("⏱️ Request timed out. Please try again.")
        except Exception as e:
            await thinking_msg.edit_text(f"❌ Error: {str(e)}")

    def run(self):
        print("🤖 Telegram bot starting...")
        self.app.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Main entry point for the Telegram bot"""
    bot = TelegramBot()
    bot.run()


if __name__ == "__main__":
    main()
