import os
import sys
import asyncio
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("DiscordAIBot")

# Load environment variables from .env file
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

ALLOWED_CHANNEL_ID_RAW = os.getenv("ALLOWED_CHANNEL_ID")
ALLOWED_CHANNEL_ID = int(ALLOWED_CHANNEL_ID_RAW) if ALLOWED_CHANNEL_ID_RAW else 1539578274307506256

if not DISCORD_TOKEN or DISCORD_TOKEN == "YOUR_DISCORD_BOT_TOKEN_HERE":
    logger.error("DISCORD_TOKEN is missing or not set in .env file.")
    sys.exit(1)

# Import Google GenAI SDK
genai_client = None
gemini_mode = None
genai_config = None

ARABIC_SYSTEM_INSTRUCTION = "أنت مساعد ذكاء اصطناعي ذكي ولطيف، تتحدث باللغة العربية دائماً وبأسلوب طبيعي ومفيد وسلس."

if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
    try:
        from google import genai
        from google.genai import types
        genai_client = genai.Client(api_key=GEMINI_API_KEY)
        genai_config = types.GenerateContentConfig(
            system_instruction=ARABIC_SYSTEM_INSTRUCTION
        )
        gemini_mode = "genai"
        logger.info("Successfully initialized google-genai SDK.")
    except ImportError:
        try:
            import google.generativeai as legacy_genai
            legacy_genai.configure(api_key=GEMINI_API_KEY)
            genai_client = legacy_genai.GenerativeModel(
                "gemini-3.6-flash",
                system_instruction=ARABIC_SYSTEM_INSTRUCTION
            )
            gemini_mode = "legacy"
            logger.info("Successfully initialized google.generativeai legacy SDK.")
        except Exception as e:
            logger.warning(f"Could not initialize Gemini SDK: {e}")
else:
    logger.warning("GEMINI_API_KEY is missing or placeholder in .env. The bot will notify users to set GEMINI_API_KEY.")

# Setup Discord bot intents
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# Conversation history storage per channel/DM ID
# Format: { channel_id: [ {"role": "user"/"model", "parts": [text]} ] }
chat_histories = {}
MAX_HISTORY_LEN = 20  # Keep last 20 messages for context


def split_message(text: str, limit: int = 1900) -> list[str]:
    """Splits long text messages into clean chunks under Discord's 2000 char limit."""
    if len(text) <= limit:
        return [text]

    chunks = []
    while len(text) > limit:
        split_at = text.rfind("\n", 0, limit)
        if split_at == -1 or split_at < limit // 2:
            split_at = text.rfind(" ", 0, limit)
            if split_at == -1 or split_at < limit // 2:
                split_at = limit
        
        chunks.append(text[:split_at].strip())
        text = text[split_at:].strip()
    
    if text:
        chunks.append(text)
    return chunks


def call_gemini_api(history: list[dict], prompt: str) -> str:
    """Calls Gemini API synchronously in a thread pool."""
    global genai_client, gemini_mode, genai_config

    if not genai_client:
        return (
            "⚠️ **مفتاح Gemini API غير موجود!**\n"
            "يرجى إضافة `GEMINI_API_KEY` الخاص بك في ملف `.env`.\n"
            "يمكنك الحصول على مفتاح مجاني من: https://aistudio.google.com/"
        )

    try:
        if gemini_mode == "genai":
            # Using google-genai SDK
            contents = []
            for item in history:
                contents.append({
                    "role": item["role"],
                    "parts": [{"text": item["parts"][0]}]
                })
            contents.append({"role": "user", "parts": [{"text": prompt}]})

            response = genai_client.models.generate_content(
                model="gemini-3.6-flash",
                contents=contents,
                config=genai_config
            )
            return response.text.strip()

        elif gemini_mode == "legacy":
            # Using legacy google.generativeai SDK
            formatted_history = []
            for item in history:
                formatted_history.append({
                    "role": "user" if item["role"] == "user" else "model",
                    "parts": item["parts"]
                })
            chat = genai_client.start_chat(history=formatted_history)
            response = chat.send_message(prompt)
            return response.text.strip()

    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return f"❌ **حدث خطأ أثناء توليد الإجابة:** {str(e)}"


@bot.event
async def on_ready():
    logger.info(f"Logged in successfully as {bot.user} (ID: {bot.user.id})")
    logger.info("Bot is ready and listening for messages!")
    await bot.change_presence(activity=discord.Game(name="تحدث معي بالعربية! 🤖"))


@bot.event
async def on_message(message: discord.Message):
    # Ignore messages sent by the bot itself
    if message.author == bot.user:
        return

    # Check if message is a DM
    is_dm = isinstance(message.channel, discord.DMChannel)

    # Respond only in the allowed server channel OR in private DMs
    if not is_dm and ALLOWED_CHANNEL_ID and message.channel.id != ALLOWED_CHANNEL_ID:
        return

    # Process explicit bot commands first (!reset, !help)
    if message.content.startswith("!"):
        content_lower = message.content.strip().lower()
        if content_lower in ["!reset", "!clear"]:
            channel_id = message.channel.id
            if channel_id in chat_histories:
                del chat_histories[channel_id]
            await message.reply("🧹 **تم مسح سجل المحادثة بنجاح!** يمكنك البدء من جديد.")
            return

        if content_lower == "!help":
            help_text = (
                "🤖 **تعليمات البوت:**\n\n"
                "• **كيف تتحدث معي:** اكتب أي رسالة مباشرة في هذه القناة أو أرسل لي رسالة خاصة (DM)!\n"
                "• **`!reset` أو `!clear`**: مسح سجل المحادثة لهذه القناة أو المحادثة الخاصة.\n"
                "• **`!help`**: عرض هذه القائمة."
            )
            await message.reply(help_text)
            return

    # Clean the message prompt (remove @bot mention)
    prompt = message.content.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()

    if not prompt:
        await message.reply("أهلاً بك! كيف يمكنني مساعدتك اليوم؟ اسألني أي شيء! 😊")
        return

    channel_id = message.channel.id
    if channel_id not in chat_histories:
        chat_histories[channel_id] = []

    history = chat_histories[channel_id]

    # Indicate typing state while calling AI
    async with message.channel.typing():
        # Call Gemini in a thread executor to keep Discord loop responsive
        response_text = await asyncio.to_thread(call_gemini_api, history, prompt)

    # Save to context memory if successful
    if not response_text.startswith("⚠️") and not response_text.startswith("❌"):
        history.append({"role": "user", "parts": [prompt]})
        history.append({"role": "model", "parts": [response_text]})
        # Trim history if too long
        if len(history) > MAX_HISTORY_LEN:
            chat_histories[channel_id] = history[-MAX_HISTORY_LEN:]

    # Send response in chunks if necessary
    chunks = split_message(response_text)
    for i, chunk in enumerate(chunks):
        if i == 0:
            await message.reply(chunk)
        else:
            await message.channel.send(chunk)


if __name__ == "__main__":
    logger.info("Starting Discord AI Bot...")
    try:
        bot.run(DISCORD_TOKEN)
    except discord.errors.LoginFailure:
        logger.critical("Invalid Discord Bot Token provided in .env!")
    except Exception as e:
        logger.critical(f"Fatal error running bot: {e}")
