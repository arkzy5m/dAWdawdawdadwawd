import discord
from discord.ext import commands
from discord.ui import Select, View

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

class TicketSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Purchase Ticket", description="Buy or upgrade something", emoji="🛒"),
            discord.SelectOption(label="Support Ticket", description="Need general help", emoji="❓"),
            discord.SelectOption(label="Reset HWID Ticket", description="Request HWID reset", emoji="🔄"),
        ]
        super().__init__(placeholder="Select a ticket type...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        ticket_type = self.values[0]

        # Create ticket channel
        category = discord.utils.get(interaction.guild.categories, name="Tickets")  # Change if you want different category
        if not category:
            category = await interaction.guild.create_category("Tickets")

        channel = await interaction.guild.create_text_channel(
            name=f"{ticket_type.lower().replace(' ', '-')}-{interaction.user.name}",
            category=category,
            topic=f"Ticket Type: {ticket_type} | User: {interaction.user.id}"
        )

        # Set permissions (only user + staff can see)
        await channel.set_permissions(interaction.guild.default_role, view_channel=False)
        await channel.set_permissions(interaction.user, view_channel=True, send_messages=True)
        # Add your staff role here if you want:
        # staff_role = discord.utils.get(interaction.guild.roles, name="Staff")
        # if staff_role:
        #     await channel.set_permissions(staff_role, view_channel=True, send_messages=True)

        embed = discord.Embed(
            title=f"🎟️ New {ticket_type}",
            description=f"{interaction.user.mention} has opened a **{ticket_type}**.",
            color=0x5865F2
        )
        embed.add_field(name="User", value=interaction.user.mention, inline=True)
        embed.add_field(name="Created", value=f"<t:{int(interaction.created_at.timestamp())}:R>", inline=True)

        close_button = discord.ui.Button(label="Close Ticket", style=discord.ButtonStyle.red, emoji="🔒")

        async def close_callback(inter: discord.Interaction):
            await inter.response.send_message("Closing ticket in 3 seconds...", ephemeral=True)
            await asyncio.sleep(3)
            await channel.delete()

        close_button.callback = close_callback
        view = View()
        view.add_item(close_button)

        await channel.send(embed=embed, view=view)
        await interaction.response.send_message(f"✅ Your **{ticket_type}** has been created: {channel.mention}", ephemeral=True)


@bot.command()
@commands.has_permissions(administrator=True)
async def setup_tickets(ctx):
    embed = discord.Embed(
        title="Vital Ticket System",
        description="Choose below to create a ticket.",
        color=0x5865F2
    )
    embed.set_footer(text="Vital Ticket System")

    view = View()
    view.add_item(TicketSelect())

    await ctx.send(embed=embed, view=view)
    await ctx.message.delete()  # optional: remove the command message

bot.run("MTQ4NjE5Njg1NzI4MDY1OTQ4Ng.G9VFoo.8CWzjTUnxGCKTCyLNvAd0_auU2UAWDYnpH76xs")