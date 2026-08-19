# 🤖 Discord AI Bot (Powered by Google Gemini)

An intelligent Discord AI chatbot built with Python, `discord.py`, and Google's Gemini AI. The bot supports direct messages (DMs), server mentions, thread replies, and conversation memory.

---

## ⚡ Quick Setup Instructions

### 1. Prerequisites & Installation

Open a terminal or command prompt in this directory (`C:\Users\mnhbv\.gemini\antigravity\scratch\discord-ai-bot`) and install dependencies:

```bash
python -m pip install -r requirements.txt
```

---

### 2. Configure Environment (`.env`)

Your `.env` file has already been generated with your Discord Token!

1. Open the `.env` file in this folder.
2. Get your free **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/).
3. Paste your Gemini API key in `.env`:
   ```env
   DISCORD_TOKEN=MTUxNTEwMTcxNTY1NTgxOTI2NA...
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```

---

### 3. Enable Privileged Gateway Intent (Crucial!)

For the bot to read messages in server channels:

1. Go to [Discord Developer Portal](https://discord.com/developers/applications).
2. Click your Bot Application -> select **Bot** from the left menu.
3. Scroll down to **Privileged Gateway Intents**.
4. Enable **MESSAGE CONTENT INTENT** (Toggle ON and click **Save Changes**).

---

### 4. How to Invite Bot to Your Server

1. In the Discord Developer Portal, go to **OAuth2** -> **URL Generator**.
2. Under **Scopes**, check `bot`.
3. Under **Bot Permissions**, check:
   - `Send Messages`
   - `Read Message History`
   - `Use Slash Commands`
4. Copy the generated URL at the bottom and open it in your browser to invite the bot to your Discord server!

---

### 5. Start the Bot

Run the following command:

```bash
python bot.py
```

You should see:
```text
INFO - Logged in successfully as YourBotName#1234
INFO - Bot is ready and listening for messages!
```

---

## 💬 Features & How to Use

- **Tag to Chat**: Mention `@YourBotName What is quantum computing?` in any channel.
- **Reply to Chat**: Reply to any message sent by the bot to continue the conversation.
- **Direct Messages (DMs)**: Send a private DM to the bot for 1-on-1 chatting.
- **`!reset` or `!clear`**: Resets conversation context for the current channel or DM.
- **`!help`**: Shows help menu.
