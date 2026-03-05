import discord
from discord import app_commands
from discord.ext import commands
import json

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def load():
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save(data):
    with open("config.json", "w") as f:
        json.dump(data, f, indent=4)

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")
    await bot.tree.sync()

class WelcomeModal(discord.ui.Modal, title="Configuration du message de bienvenue"):
    def __init__(self, guild_id, channel_id):
        super().__init__()
        self.guild_id = guild_id
        self.channel_id = channel_id

    title_input = discord.ui.TextInput(label="Titre (utilise {user})", placeholder="Bienvenue {user} !", max_length=100)
    message_input = discord.ui.TextInput(label="Message (utilise {user})", style=discord.TextStyle.paragraph, max_length=500)
    image_input = discord.ui.TextInput(label="URL Image (laisser vide si aucune)", required=False)
    footer_input = discord.ui.TextInput(label="Footer", required=False)
    color_input = discord.ui.TextInput(label="Couleur HEX (ex: FF0000)", max_length=6)

    async def on_submit(self, interaction: discord.Interaction):
        data = load()
        data[str(self.guild_id)] = data.get(str(self.guild_id), {})
        data[str(self.guild_id)]["welcome"] = {
            "enabled": True,
            "channel": str(self.channel_id),
            "title": self.title_input.value,
            "message": self.message_input.value,
            "image": self.image_input.value,
            "footer": self.footer_input.value,
            "color": self.color_input.value
        }
        save(data)
        await interaction.response.send_message("Message de bienvenue configuré ✅", ephemeral=True)

class GoodbyeModal(discord.ui.Modal, title="Configuration du message d'au revoir"):
    def __init__(self, guild_id, channel_id):
        super().__init__()
        self.guild_id = guild_id
        self.channel_id = channel_id

    title_input = discord.ui.TextInput(label="Titre (utilise {user})", placeholder="Au revoir {user} !", max_length=100)
    message_input = discord.ui.TextInput(label="Message (utilise {user})", style=discord.TextStyle.paragraph, max_length=500)
    image_input = discord.ui.TextInput(label="URL Image (laisser vide si aucune)", required=False)
    footer_input = discord.ui.TextInput(label="Footer", required=False)
    color_input = discord.ui.TextInput(label="Couleur HEX (ex: FF0000)", max_length=6)

    async def on_submit(self, interaction: discord.Interaction):
        data = load()
        data[str(self.guild_id)] = data.get(str(self.guild_id), {})
        data[str(self.guild_id)]["goodbye"] = {
            "enabled": True,
            "channel": str(self.channel_id),
            "title": self.title_input.value,
            "message": self.message_input.value,
            "image": self.image_input.value,
            "footer": self.footer_input.value,
            "color": self.color_input.value
        }
        save(data)
        await interaction.response.send_message("Message d'au revoir configuré ✅", ephemeral=True)

@bot.tree.command(name="setup-welcome", description="Configurer le message de bienvenue")
@app_commands.describe(channel="Channel pour envoyer le message")
async def setup_welcome(interaction: discord.Interaction, channel: discord.TextChannel):
    await interaction.response.send_modal(WelcomeModal(interaction.guild.id, channel.id))

@bot.tree.command(name="setup-goodbye", description="Configurer le message d'au revoir")
@app_commands.describe(channel="Channel pour envoyer le message")
async def setup_goodbye(interaction: discord.Interaction, channel: discord.TextChannel):
    await interaction.response.send_modal(GoodbyeModal(interaction.guild.id, channel.id))

@bot.event
async def on_member_join(member):
    data = load()
    cfg = data.get(str(member.guild.id), {}).get("welcome", {})
    if not cfg.get("enabled"):
        return
    channel = member.guild.get_channel(int(cfg["channel"]))
    if not channel:
        return
    embed = discord.Embed(
        title=cfg["title"].replace("{user}", member.name),
        description=cfg["message"].replace("{user}", member.mention),
        color=int(cfg["color"], 16)
    )
    if cfg["image"]:
        embed.set_image(url=cfg["image"])
    embed.set_footer(text=cfg["footer"])
    await channel.send(embed=embed)

@bot.event
async def on_member_remove(member):
    data = load()
    cfg = data.get(str(member.guild.id), {}).get("goodbye", {})
    if not cfg.get("enabled"):
        return
    channel = member.guild.get_channel(int(cfg["channel"]))
    if not channel:
        return
    embed = discord.Embed(
        title=cfg["title"].replace("{user}", member.name),
        description=cfg["message"].replace("{user}", member.name),
        color=int(cfg["color"], 16)
    )
    if cfg["image"]:
        embed.set_image(url=cfg["image"])
    embed.set_footer(text=cfg["footer"])
    await channel.send(embed=embed)

bot.run("INSERT_TOKEN_HERE")