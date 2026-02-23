import os
import discord
from discord.ext import commands
from datetime import datetime

TOKEN = os.getenv("TOKEN")
RAID_CHANNEL_ID = int(os.getenv("RAID_CHANNEL_ID"))

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


class RaidView(discord.ui.View):
    def __init__(self, raid_time, opponent):
        super().__init__(timeout=None)
        self.raid_time = raid_time
        self.opponent = opponent
        self.votes = {"yes": set(), "no": set(), "maybe": set()}

    def create_message(self):
        def format_users(user_ids):
            if not user_ids:
                return "Niemand"
            return "\n".join([f"<@{uid}>" for uid in user_ids])

        return f"""📅 **Scrim Announcement**

🆚 Gegner: {self.opponent}
🗓 Datum: {self.raid_time.strftime("%d.%m.%Y")}
⏰ Uhrzeit: {self.raid_time.strftime("%H:%M")}

✅ Yes ({len(self.votes["yes"])}):
{format_users(self.votes["yes"])}

❌ No ({len(self.votes["no"])}):
{format_users(self.votes["no"])}

🤔 Maybe ({len(self.votes["maybe"])}):
{format_users(self.votes["maybe"])}
"""

    async def update_message(self, interaction):
        await interaction.response.edit_message(
            content=self.create_message(),
            view=self
        )

    @discord.ui.button(label="✅ Yes", style=discord.ButtonStyle.success)
    async def yes(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user.id
        self.votes["no"].discard(user)
        self.votes["maybe"].discard(user)
        self.votes["yes"].add(user)
        await self.update_message(interaction)

    @discord.ui.button(label="❌ No", style=discord.ButtonStyle.danger)
    async def no(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user.id
        self.votes["yes"].discard(user)
        self.votes["maybe"].discard(user)
        self.votes["no"].add(user)
        await self.update_message(interaction)

    @discord.ui.button(label="🤔 Maybe", style=discord.ButtonStyle.secondary)
    async def maybe(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user.id
        self.votes["yes"].discard(user)
        self.votes["no"].discard(user)
        self.votes["maybe"].add(user)
        await self.update_message(interaction)


@bot.command()
async def raid(ctx, date: str, time: str, *, opponent: str):
    try:
        raid_time = datetime.strptime(f"{date} {time}", "%d.%m.%Y %H:%M")
    except ValueError:
        await ctx.send("Format: !raid 25.12.2026 19:30 TeamName")
        return

    channel = bot.get_channel(RAID_CHANNEL_ID)
    if channel is None:
        await ctx.send("Raid-Channel nicht gefunden.")
        return

    view = RaidView(raid_time, opponent)
    await channel.send(view.create_message(), view=view)
    await ctx.send("Scrim wurde erstellt ✅")


@bot.event
async def on_ready():
    print(f"Bot ist online als {bot.user}")


bot.run(TOKEN)