require('dotenv').config();
const TelegramBot = require('node-telegram-bot-api');

// Using TELEGRAM_TOKEN to match your local .env file
const token = process.env.TELEGRAM_TOKEN || process.env.TELEGRAM_BOT_TOKEN;

if (!token) {
    console.error("Please add TELEGRAM_TOKEN to your .env file");
    process.exit(1);
}

// Initialize Telegram bot with polling
const bot = new TelegramBot(token, { polling: true });

console.log("Bot is starting...");

// Listen for any kind of message
bot.on('message', async (msg) => {
    const chatId = msg.chat.id;
    const userText = msg.text;

    if (!userText) return;

    try {
        // Show typing status
        await bot.sendChatAction(chatId, 'typing');

        // Simple echo response - replace with your own logic
        const replyText = `You said: ${userText}`;

        bot.sendMessage(chatId, replyText);
    } catch (error) {
        console.error("Error:", error);
        bot.sendMessage(chatId, "Sorry, I encountered an error.");
    }
});

// Handle errors
bot.on('polling_error', (error) => {
    console.error('Polling error:', error);
});

console.log("Bot is running...");
