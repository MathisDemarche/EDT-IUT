"""
Firsty Support - Panneau de tickets (Components V2)

Prérequis :
    - Python 3.10+
    - discord.py >= 2.6.0  (pip install -U "discord.py>=2.6")
    - Variable d'environnement DISCORD_TOKEN (ne jamais écrire le token dans le code)
    - Optionnel : variable GUILD_ID pour une synchronisation instantanée de la commande

Utilisation :
    1. Lancer le bot : python firsty_ticket_panel.py
    2. Dans un salon, exécuter /panneau_tickets (permission Administrateur requise)

Ce script ne contient QUE le panneau visuel. Aucune logique de ticket n'est implémentée.
"""

import os

import discord
from discord import app_commands
from discord.ext import commands

# ---------------------------------------------------------------------------
# Configuration visuelle
# ---------------------------------------------------------------------------

# Couleur principale (bleu) appliquée à la barre d'accent du conteneur
COULEUR_PRINCIPALE = discord.Colour(0x2563EB)

# Images de démonstration, à remplacer par vos propres visuels.
# Mettre None pour désactiver l'élément concerné (le panneau reste propre).
BANNIERE_URL = 'https://placehold.co/1200x360/1D4ED8/FFFFFF.png?text=Firsty+Support'
LOGO_URL = 'https://placehold.co/256x256/2563EB/FFFFFF.png?text=F'

# Identifiant persistant du menu (permet au panneau de survivre à un redémarrage)
SELECT_CUSTOM_ID = 'firsty:ticket_panel:select'

# Les six catégories : (valeur unique, label, description, emoji)
CATEGORIES = [
    ('general', 'Support général', 'Questions et assistance générale.', '🎫'),
    ('achat', 'Achat et commande', 'Problèmes de paiement, commandes et achats.', '🛒'),
    ('technique', 'Assistance technique', 'Bugs, erreurs et problèmes techniques.', '🛠️'),
    ('partenariat', 'Partenariat', 'Collaborations et demandes professionnelles.', '🤝'),
    ('signalement', 'Signalement', 'Signalements et problèmes nécessitant une intervention.', '🚨'),
    ('autre', 'Autre demande', 'Toute demande hors des catégories précédentes.', '📩'),
]

# Accès rapide valeur -> (label, emoji) pour le callback de démonstration
CATEGORIES_PAR_VALEUR = {valeur: (label, emoji) for valeur, label, _, emoji in CATEGORIES}


# ---------------------------------------------------------------------------
# Panneau Components V2
# ---------------------------------------------------------------------------

class FirstyTicketPanel(discord.ui.LayoutView):
    """Panneau d'ouverture de tickets, entièrement construit avec Components V2."""

    def __init__(self) -> None:
        # timeout=None + custom_id fixe = vue persistante
        super().__init__(timeout=None)

        # --- Menu de sélection natif -------------------------------------
        self.select = discord.ui.Select(
            custom_id=SELECT_CUSTOM_ID,
            placeholder='Choisissez la catégorie de votre demande…',
            min_values=1,
            max_values=1,
            options=[
                discord.SelectOption(
                    label=label,
                    value=valeur,
                    description=description,
                    emoji=emoji,
                )
                for valeur, label, description, emoji in CATEGORIES
            ],
        )
        self.select.callback = self.on_select

        # --- Conteneur principal (barre d'accent bleue) --------------------
        conteneur = discord.ui.Container(accent_colour=COULEUR_PRINCIPALE)

        # A. En-tête : bannière
        if BANNIERE_URL:
            conteneur.add_item(
                discord.ui.MediaGallery(
                    discord.MediaGalleryItem(BANNIERE_URL, description='Bannière Firsty Support')
                )
            )

        # A. En-tête : titre de marque + sous-titre (avec logo en accessoire)
        textes_entete = (
            discord.ui.TextDisplay('# 💠 Firsty Support'),
            discord.ui.TextDisplay(
                '**Votre centre d’assistance officiel.**\n'
                'Une question, un souci ou une demande ? Notre équipe est là pour vous accompagner.'
            ),
        )
        if LOGO_URL:
            conteneur.add_item(
                discord.ui.Section(*textes_entete, accessory=discord.ui.Thumbnail(LOGO_URL))
            )
        else:
            for texte in textes_entete:
                conteneur.add_item(texte)

        conteneur.add_item(discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.large))

        # B. Présentation du support
        conteneur.add_item(
            discord.ui.TextDisplay(
                '### 🔹 Comment contacter l’équipe\n'
                '**1.** Choisissez la catégorie qui correspond à votre demande.\n'
                '**2.** Donnez des informations précises pour accélérer le traitement.\n'
                '**3.** Un membre du support prendra en charge votre demande.'
            )
        )

        conteneur.add_item(discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small))

        # C. Menu de sélection intégré dans le conteneur
        conteneur.add_item(
            discord.ui.TextDisplay(
                '### 📂 Ouvrir une demande\n'
                '-# Sélectionnez une catégorie dans le menu ci-dessous.'
            )
        )
        conteneur.add_item(discord.ui.ActionRow(self.select))

        conteneur.add_item(discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.large))

        # D. Bonnes pratiques
        conteneur.add_item(
            discord.ui.TextDisplay(
                '### ✅ Bonnes pratiques\n'
                '• Sélectionnez **une seule** catégorie adaptée.\n'
                '• Décrivez clairement votre problème.\n'
                '• Joignez les informations utiles (captures, identifiants, contexte).'
            )
        )

        conteneur.add_item(discord.ui.Separator(visible=False, spacing=discord.SeparatorSpacing.small))

        # E. Pied de panneau (discret, sans promesse de délai ni de disponibilité)
        conteneur.add_item(
            discord.ui.TextDisplay(
                '-# 💠 Firsty Support • Chaque demande est prise en charge par un membre de l’équipe.'
            )
        )

        self.add_item(conteneur)

    # --- Callback de démonstration (aucune logique de ticket) --------------
    async def on_select(self, interaction: discord.Interaction) -> None:
        valeur = self.select.values[0]
        label, emoji = CATEGORIES_PAR_VALEUR.get(valeur, ('Inconnue', '❔'))

        # Réponse éphémère de démonstration
        await interaction.response.send_message(
            f'{emoji} Vous avez sélectionné la catégorie **{label}**.\n'
            '-# Démonstration : aucun ticket n’a été créé.',
            ephemeral=True,
        )

        # Réinitialise la sélection visible dans le panneau pour que
        # la même catégorie puisse être rechoisie ensuite.
        try:
            if interaction.message is not None:
                await interaction.message.edit(view=FirstyTicketPanel())
        except discord.HTTPException:
            pass


# ---------------------------------------------------------------------------
# Bot et commande de publication
# ---------------------------------------------------------------------------

class FirstyBot(commands.Bot):
    def __init__(self) -> None:
        super().__init__(command_prefix='!', intents=discord.Intents.default())

    async def setup_hook(self) -> None:
        # Réenregistre la vue persistante pour que le menu fonctionne après un redémarrage
        self.add_view(FirstyTicketPanel())

        # Synchronisation des commandes (serveur de test si GUILD_ID est défini)
        guild_id = os.getenv('GUILD_ID')
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def on_ready(self) -> None:
        print(f'Connecté en tant que {self.user} (ID : {self.user.id})')


bot = FirstyBot()


@bot.tree.command(name='panneau_tickets', description='Publie le panneau Firsty Support dans ce salon.')
@app_commands.default_permissions(administrator=True)
@app_commands.guild_only()
async def panneau_tickets(interaction: discord.Interaction) -> None:
    """Publie le panneau dans le salon courant."""
    if interaction.channel is None:
        await interaction.response.send_message('Salon introuvable.', ephemeral=True)
        return

    try:
        # Les Components V2 s'envoient uniquement via `view=` (pas de content ni d'embed)
        await interaction.channel.send(view=FirstyTicketPanel())
    except discord.Forbidden:
        await interaction.response.send_message(
            'Je n’ai pas la permission d’envoyer des messages dans ce salon.', ephemeral=True
        )
        return
    except discord.HTTPException as erreur:
        await interaction.response.send_message(f'Échec de la publication : {erreur}', ephemeral=True)
        return

    await interaction.response.send_message('✅ Le panneau a été publié.', ephemeral=True)


if __name__ == '__main__':
    bot.run("OTUzNjc0MzE5MDk4MTcxNDEy.GUSpvo.Pf7MOrM4WJJQHmKDTFG8nul0zX2fscTANElTiI")