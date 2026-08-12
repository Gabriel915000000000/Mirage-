import threading
import discord
from discord.ext import commands
from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime

# ================= 1. CONFIGURATION DU BOT DISCORD (MIRAGE) =================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix="!", intents=intents)
user_message_counts = {}

@bot.event
async def on_ready():
    print(f"Le bot {bot.user.name} est connecté et opérationnel !")

@bot.event
async def on_member_join(member):
    account_created = member.created_at
    now = datetime.now(account_created.tzinfo)
    age_days = (now - account_created).days
    print(f"[SÉCURITÉ] {member.name} a rejoint. Son compte a {age_days} jours.")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    author_id = message.author.id
    content = message.content

    if author_id not in user_message_counts:
        user_message_counts[author_id] = {"last_msg": "", "count": 0}

    user_data = user_message_counts[author_id]

    if user_data["last_msg"] == content:
        user_data["count"] += 1
    else:
        user_data["last_msg"] = content
        user_data["count"] = 1

    if user_data["count"] >= 25:
        try:
            await message.author.send("Tu as été averti pour spam répété sur le serveur.")
            await message.delete()
        except Exception as e:
            print(f"Erreur anti-spam : {e}")

    await bot.process_commands(message)


# ================= 2. CONFIGURATION DU SITE WEB (FLASK) =================
app = Flask(__name__)

HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Mirage - Dashboard</title>
    <style>
        body { background-color: #131316; color: #ffffff; font-family: Arial, sans-serif; text-align: center; padding: 50px; }
        .box { background: #1e1e24; padding: 20px; border-radius: 10px; display: inline-block; margin-top: 20px; width: 400px; }
        select, input, button { width: 100%; padding: 10px; margin-top: 10px; background: #2a2a35; color: #fff; border: 1px solid #444; border-radius: 5px; }
        button { background: #5865F2; font-weight: bold; cursor: pointer; }
    </style>
</head>
<body>
    <h1>Bienvenue sur Mirage 🌌</h1>
    <div class="box">
        <h3>Paramètres du Bot</h3>
        <form method="POST" action="/save">
            <label>📢 Message de Bienvenue :</label>
            <input type="text" name="welcome_msg" placeholder="Bienvenue {user} !">
            <label>🛡️ Anti-Spam (Répétitions max) :</label>
            <input type="number" name="spam_limit" value="25">
            <button type="submit">Sauvegarder</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)

@app.route('/save', methods=['POST'])
def save_settings():
    welcome_msg = request.form.get('welcome_msg')
    print(f"[CONFIGURATION] Nouveau message de bienvenue enregistré : {welcome_msg}")
    return redirect(url_for('home'))


# ================= 3. LANCEMENT EN PARALLÈLE =================
def run_flask():
    app.run(host='0.0.0.0', port=5000)

if __name__ == '__main__':
    # Lance le site web Flask dans un espace séparé (thread)
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.start()

    # Lance le bot Discord en même temps dans le programme principal
    # Remplace 'TON_TOKEN_SECRET' par ton vrai token Discord
    bot.run("TON_TOKEN_SECRET")
  
