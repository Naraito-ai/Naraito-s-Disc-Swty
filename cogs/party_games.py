import os
import re
import sys
import json
import time
import random
import asyncio
import difflib
import logging
from typing import Optional, Dict, List, Set, Tuple, Any

import aiohttp
import discord
from discord.ext import commands
from discord import app_commands
from database import db

logger = logging.getLogger("SweetyBot.PartyGames")

# ── Curated Emoji Puzzles (Movie, Anime, Song, Game, Football) ───────────────
CURATED_EMOJI_PUZZLES: List[Dict[str, Any]] = [
    {"emojis": "🦁👑🌅", "answer": "The Lion King", "aliases": ["lion king"], "category": "Movie"},
    {"emojis": "🕷️🧑🕸️🏙️", "answer": "Spider-Man", "aliases": ["spiderman", "spider man"], "category": "Movie"},
    {"emojis": "🚢🧊💔🌊", "answer": "Titanic", "aliases": [], "category": "Movie"},
    {"emojis": "⚡👓🪄🏰", "answer": "Harry Potter", "aliases": [], "category": "Movie"},
    {"emojis": "🦇🤡🌃🃏", "answer": "The Dark Knight", "aliases": ["batman", "dark knight"], "category": "Movie"},
    {"emojis": "🎈🏠👴👦", "answer": "Up", "aliases": [], "category": "Movie"},
    {"emojis": "❄️👸⛄🎶", "answer": "Frozen", "aliases": [], "category": "Movie"},
    {"emojis": "🦖🦕🌴🚙", "answer": "Jurassic Park", "aliases": ["jurassic world"], "category": "Movie"},
    {"emojis": "🦈🌊🏖️😱", "answer": "Jaws", "aliases": [], "category": "Movie"},
    {"emojis": "👻🚫🔫🟢", "answer": "Ghostbusters", "aliases": ["ghost busters"], "category": "Movie"},
    {"emojis": "🚗⚡🏁🏆", "answer": "Cars", "aliases": [], "category": "Movie"},
    {"emojis": "🤠🚀🧸🐍", "answer": "Toy Story", "aliases": [], "category": "Movie"},
    {"emojis": "🐀👨‍🍳🍲🗼", "answer": "Ratatouille", "aliases": [], "category": "Movie"},
    {"emojis": "🐼🥋🥟👊", "answer": "Kung Fu Panda", "aliases": [], "category": "Movie"},
    {"emojis": "🧙‍♂️💍🌋🦅", "answer": "Lord of the Rings", "aliases": ["lotr", "the lord of the rings"], "category": "Movie"},
    {"emojis": "🕶️💊💻🐇", "answer": "The Matrix", "aliases": ["matrix"], "category": "Movie"},
    {"emojis": "🌌🚀⚔️✨", "answer": "Star Wars", "aliases": [], "category": "Movie"},
    {"emojis": "👽🚲🌕☝️", "answer": "E.T.", "aliases": ["et"], "category": "Movie"},
    {"emojis": "🥊🥊🔔🇺🇸", "answer": "Rocky", "aliases": [], "category": "Movie"},
    {"emojis": "💎🧤🫰🦸‍♂️", "answer": "Avengers Endgame", "aliases": ["avengers", "endgame", "infinity war"], "category": "Movie"},
    {"emojis": "🌀🦊🍥🥷", "answer": "Naruto", "aliases": ["naruto shippuden"], "category": "Anime"},
    {"emojis": "🏴‍☠️👒🍖🌊", "answer": "One Piece", "aliases": [], "category": "Anime"},
    {"emojis": "📓🍎💀✍️", "answer": "Death Note", "aliases": [], "category": "Anime"},
    {"emojis": "🐉🟠🥋💥", "answer": "Dragon Ball", "aliases": ["dragon ball z", "dbz"], "category": "Anime"},
    {"emojis": "⚔️🧱😱🧣", "answer": "Attack on Titan", "aliases": ["aot"], "category": "Anime"},
    {"emojis": "👹🗡️🌊🔥", "answer": "Demon Slayer", "aliases": ["kimetsu no yaiba"], "category": "Anime"},
    {"emojis": "🤞👁️👹🏫", "answer": "Jujutsu Kaisen", "aliases": ["jjk"], "category": "Anime"},
    {"emojis": "🦸‍♂️🏫💥🥦", "answer": "My Hero Academia", "aliases": ["mha", "boku no hero"], "category": "Anime"},
    {"emojis": "⚡🐭🎒🧢", "answer": "Pokemon", "aliases": ["pokémon"], "category": "Anime"},
    {"emojis": "⚽🐐🇵🇹7️⃣", "answer": "Cristiano Ronaldo", "aliases": ["ronaldo", "cr7"], "category": "Football Legend"},
    {"emojis": "🏀👑2️⃣3️⃣", "answer": "LeBron James", "aliases": ["lebron", "mj", "michael jordan"], "category": "Basketball"},
    {"emojis": "⛏️🧱💎🧟", "answer": "Minecraft", "aliases": [], "category": "Game"},
    {"emojis": "🪂🚌🔫🏝️", "answer": "Fortnite", "aliases": [], "category": "Game"},
    {"emojis": "🚗⚽🚀🏆", "answer": "Rocket League", "aliases": [], "category": "Game"},
    {"emojis": "🔴🗡️🚀🔪", "answer": "Among Us", "aliases": [], "category": "Game"},
    {"emojis": "🍄🐢👸🏰", "answer": "Super Mario", "aliases": ["mario", "super mario bros"], "category": "Game"},
    {"emojis": "🌴🏎️🔫💰", "answer": "Grand Theft Auto", "aliases": ["gta", "gta 5", "gta v"], "category": "Game"},
    {"emojis": "🐎🤠🔫🌅", "answer": "Red Dead Redemption", "aliases": ["rdr", "rdr2"], "category": "Game"},
    {"emojis": "👁️🐯🥊🎶", "answer": "Eye of the Tiger", "aliases": [], "category": "Song"},
    {"emojis": "☔💜🎸🎶", "answer": "Purple Rain", "aliases": [], "category": "Song"},
    {"emojis": "💃🕺🪩👑", "answer": "Dancing Queen", "aliases": [], "category": "Song"},
    {"emojis": "🌟👦🚗🌃", "answer": "Starboy", "aliases": [], "category": "Song"},
    {"emojis": "🔥👶🧊👑", "answer": "Ice Ice Baby", "aliases": [], "category": "Song"},
]

STARTER_WORDS = [
    "apple", "ocean", "dream", "music", "dragon", "galaxy", "shadow", "phoenix",
    "storm", "spark", "river", "flame", "tiger", "knight", "crystal", "velvet",
    "rocket", "planet", "thunder", "whisper", "legend", "crown", "emerald", "sunset"
]

RHYME_TARGETS = [
    "star", "night", "fire", "king", "rain", "dream", "gold", "play",
    "heart", "blue", "fast", "flow", "moon", "light", "ring", "game",
    "shine", "beat", "sky", "snow", "time", "rock", "soul", "glow"
]

CURATED_TRUTHS = {
    "chill": [
        "What is the most embarrassing song on your playlist that you secretly love?",
        "What is the weirdest food combination you actually enjoy?",
        "If you could swap lives with anyone in this server for 24 hours, who would it be and why?",
        "What was your cringiest childhood phase?",
        "What is the longest you have gone without showering?",
        "Have you ever pretended to laugh at a joke you didn't understand at all?",
        "What is your most irrational fear?",
        "What is the worst gift you've ever received and pretended to love?",
    ],
    "funny": [
        "Read the last 3 Google searches in your history out loud (be honest!).",
        "Who in this server would survive the longest in a zombie apocalypse, and who goes first?",
        "What's the dumbest thing you've ever cried over?",
        "Have you ever accidentally sent a screenshot of a chat to the person you were talking about?",
        "If your browser history was leaked to this server, how fast are you moving to another country?",
        "What's the most chaotic lie you told as a kid that somehow worked?",
        "Which member in this server gives off the biggest NPC energy?",
    ],
    "spicy": [
        "Who in this server has the best vibe / rizz, honestly?",
        "Have you ever stalked someone's profile for way too long and accidentally liked an old post?",
        "What is a secret opinion you hold that would start an argument in this chat right now?",
        "Have you ever ghosted someone and blamed it on 'being super busy'?",
        "What's the pettiest reason you ever stopped talking to someone?",
        "Who in this server are you lowkey intimidated by or impressed by the most?",
    ],
}

CURATED_DARES = {
    "chill": [
        "Send the 5th photo/meme in your recent gallery (keep it SFW!) or describe it in detail.",
        "Type your next 3 messages in this chat using ONLY emojis.",
        "Change your server nickname to something the next person picks for 10 minutes.",
        "Compliment the last 2 people who talked in chat like you're a dramatic anime protagonist.",
        "Type a message with your eyes closed and send it with zero edits.",
    ],
    "funny": [
        "Speak like a medieval knight ('Hear ye!') for the next 5 minutes in chat.",
        "Ask Sweety the weirdest question you can think of right now.",
        "Write a 2-line rap about the person who sent the message right before yours.",
        "Use `uwu` or `frfr` at the end of every sentence for your next 5 messages.",
        "Ping a random online member and tell them 'I know what you did last summer.' with zero context.",
    ],
    "spicy": [
        "Send a bold confession about your gaming or music taste that everyone here will judge.",
        "Let the chat pick your Discord status for the next 30 minutes (SFW).",
        "Rate the last person who spoke in chat from 1 to 10 on pure chaos energy.",
        "Admit one thing you're lowkey jealous of someone else for.",
        "Drop your hottest take on football, anime, or music and defend it for 3 minutes.",
    ],
}


def _normalize_guess(text: str) -> str:
    """Normalizes guesses by stripping punctuation, leading articles, and extra spaces."""
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    for prefix in ("the ", "a ", "an "):
        if s.startswith(prefix):
            s = s[len(prefix):].strip()
    return s


def _mask_answer_hint(answer: str) -> str:
    """Creates a hangman-style hint revealing the first letter of each word."""
    words = answer.split()
    masked = []
    for w in words:
        if len(w) <= 1:
            masked.append(w)
        else:
            masked.append(w[0] + " " + " ".join("_" if ch.isalnum() else ch for ch in w[1:]))
    return "   ".join(masked)


async def _call_bot_ai(bot: commands.Bot, prompt: str, system_instruction: str, json_mode: bool = False) -> Optional[str]:
    """Safely invokes Sweety's Gemini/Groq AI generator from bot.py."""
    ai_fn = getattr(bot, "call_gemini_ai", None)
    if not ai_fn:
        bot_mod = sys.modules.get("__main__") or sys.modules.get("bot")
        ai_fn = getattr(bot_mod, "call_gemini_ai", None)
    if not ai_fn:
        return None
    try:
        return await asyncio.wait_for(
            ai_fn(prompt=prompt, system_instruction=system_instruction, json_mode=json_mode),
            timeout=10.0,
        )
    except Exception as e:
        logger.debug(f"PartyGames AI fallback triggered: {e}")
        return None


# ── Interactive Views ────────────────────────────────────────────────────────

class TruthOrDareView(discord.ui.View):
    """Persistent-style interactive panel for Truth or Dare."""

    def __init__(self, cog: "PartyGames", mode: str = "funny", target_user: Optional[discord.Member] = None):
        super().__init__(timeout=600)
        self.cog = cog
        self.mode = mode
        self.target_user = target_user
        self._update_mode_button()

    def _update_mode_button(self):
        mode_labels = {"chill": "🌶️ Mode: Chill", "funny": "🌶️ Mode: Funny", "spicy": "🌶️ Mode: Spicy"}
        for child in self.children:
            if isinstance(child, discord.ui.Button) and child.custom_id == "tod_mode_toggle":
                child.label = mode_labels.get(self.mode, "🌶️ Mode: Funny")

    async def _send_prompt(self, interaction: discord.Interaction, choice: str):
        await interaction.response.defer()
        if choice == "random":
            choice = random.choice(["truth", "dare"])

        player = self.target_user or interaction.user
        # Reset target after first click so others can play next
        self.target_user = None

        prompt_text = await self.cog.generate_tod_prompt(choice, self.mode, player.display_name)
        is_truth = choice == "truth"
        mode_badges = {"chill": "🟢 CHILL", "funny": "😂 FUNNY", "spicy": "🌶️ SPICY"}
        embed = discord.Embed(
            title=f"🎭 {'TRUTH' if is_truth else 'DARE'}  |  {mode_badges.get(self.mode, '😂 FUNNY')}",
            description=(
                f"**Player:** {player.mention}\n"
                f"```ansi\n"
                f"\u001b[1;{'32' if is_truth else '33'}m{'TRUTH' if is_truth else 'DARE'} CHALLENGE\u001b[0m\n"
                f"```\n"
                f"> **{prompt_text}**"
            ),
            color=discord.Color.from_rgb(34, 197, 94) if is_truth else discord.Color.from_rgb(249, 115, 22),
        )
        if player.display_avatar:
            embed.set_thumbnail(url=player.display_avatar.url)
        embed.set_footer(text=f"🎮 +5 VC Earned • Requested by {interaction.user.display_name} • Click below for next turn!")

        # Award small social participation VC
        try:
            await db.add_user_vc(interaction.user.id, 5)
        except Exception:
            pass

        next_view = TruthOrDareView(self.cog, mode=self.mode)
        await interaction.followup.send(embed=embed, view=next_view)

    @discord.ui.button(label="🟢 Truth", style=discord.ButtonStyle.success, custom_id="tod_truth")
    async def btn_truth(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._send_prompt(interaction, "truth")

    @discord.ui.button(label="🔥 Dare", style=discord.ButtonStyle.danger, custom_id="tod_dare")
    async def btn_dare(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._send_prompt(interaction, "dare")

    @discord.ui.button(label="🎲 Random", style=discord.ButtonStyle.primary, custom_id="tod_random")
    async def btn_random(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._send_prompt(interaction, "random")

    @discord.ui.button(label="🌶️ Mode: Funny", style=discord.ButtonStyle.secondary, custom_id="tod_mode_toggle")
    async def btn_mode(self, interaction: discord.Interaction, button: discord.ui.Button):
        order = ["chill", "funny", "spicy"]
        self.mode = order[(order.index(self.mode) + 1) % len(order)]
        self._update_mode_button()
        await interaction.response.edit_message(view=self)


class EmojiGuessView(discord.ui.View):
    """Buttons for active Emoji Guess puzzle (Hint, Skip, End)."""

    def __init__(self, cog: "PartyGames", channel_id: int):
        super().__init__(timeout=300)
        self.cog = cog
        self.channel_id = channel_id

    @discord.ui.button(label="💡 Hint", style=discord.ButtonStyle.secondary)
    async def btn_hint(self, interaction: discord.Interaction, button: discord.ui.Button):
        game = self.cog.active_games.get(self.channel_id)
        if not game or game.get("type") != "emoji":
            return await interaction.response.send_message("No active Emoji Guess puzzle in this channel.", ephemeral=True)
        hint_str = _mask_answer_hint(game["answer"])
        await interaction.response.send_message(
            f"💡 **Hint ({game['category']}):** `{hint_str}`",
            ephemeral=False,
        )

    @discord.ui.button(label="⏭️ Skip", style=discord.ButtonStyle.primary)
    async def btn_skip(self, interaction: discord.Interaction, button: discord.ui.Button):
        game = self.cog.active_games.get(self.channel_id)
        if not game or game.get("type") != "emoji":
            return await interaction.response.send_message("No active Emoji Guess puzzle.", ephemeral=True)
        old_ans = game["answer"]
        await interaction.response.send_message(f"⏭️ Skipped! The answer was **{old_ans}**. Loading next puzzle...")
        await self.cog.send_next_emoji_puzzle(interaction.channel)

    @discord.ui.button(label="🛑 End Game", style=discord.ButtonStyle.danger)
    async def btn_stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.stop_channel_game(interaction.channel, ended_by=interaction.user.display_name)


class WordChainView(discord.ui.View):
    """Interactive controls for Word Chain (Reroll Letter + End Game)."""

    def __init__(self, cog: "PartyGames", channel_id: int):
        super().__init__(timeout=600)
        self.cog = cog
        self.channel_id = channel_id

    @discord.ui.button(label="🎲 Reroll Letter", style=discord.ButtonStyle.primary)
    async def btn_reroll(self, interaction: discord.Interaction, button: discord.ui.Button):
        game = self.cog.active_games.get(self.channel_id)
        if not game or game.get("type") != "wordchain":
            return await interaction.response.send_message("No active Word Chain in this channel.", ephemeral=True)
        rerolls_left = game.get("rerolls_left", 0)
        if rerolls_left <= 0:
            return await interaction.response.send_message("❌ No rerolls left this game!", ephemeral=True)

        game["rerolls_left"] = rerolls_left - 1
        new_word = random.choice([w for w in STARTER_WORDS if w != game["current_word"]])
        game["current_word"] = new_word
        game["used_words"].add(new_word)
        game["modifier"] = None
        self.cog._arm_wordchain_fuse(interaction.channel, game)
        await interaction.response.send_message(
            f"🎲 {interaction.user.mention} rerolled the word to **`{new_word.upper()}`**! Next letter: **`{new_word[-1].upper()}`** *(Rerolls left: {game['rerolls_left']})*"
        )

    @discord.ui.button(label="🛑 End Word Chain", style=discord.ButtonStyle.danger)
    async def btn_stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.stop_channel_game(interaction.channel, ended_by=interaction.user.display_name)


class RhymeBattleView(discord.ui.View):
    """Next Word / End buttons for Rhyme Battle."""

    def __init__(self, cog: "PartyGames", channel_id: int):
        super().__init__(timeout=600)
        self.cog = cog
        self.channel_id = channel_id

    @discord.ui.button(label="🔄 Next Rhyme Word", style=discord.ButtonStyle.primary)
    async def btn_next(self, interaction: discord.Interaction, button: discord.ui.Button):
        game = self.cog.active_games.get(self.channel_id)
        if not game or game.get("type") != "rhyme":
            return await interaction.response.send_message("No active Rhyme Battle.", ephemeral=True)
        await interaction.response.defer()
        await self.cog.advance_rhyme_round(interaction.channel)

    @discord.ui.button(label="🛑 End Rhyme Battle", style=discord.ButtonStyle.danger)
    async def btn_stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.stop_channel_game(interaction.channel, ended_by=interaction.user.display_name)


class PartyHubView(discord.ui.View):
    """One-click launcher for all Sweety Party Games."""

    def __init__(self, cog: "PartyGames"):
        super().__init__(timeout=300)
        self.cog = cog

    @discord.ui.button(label="🔗 Word Chain", style=discord.ButtonStyle.primary)
    async def start_wc(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.start_wordchain(interaction.channel, starter=interaction.user)

    @discord.ui.button(label="🎤 Rhyme Battle", style=discord.ButtonStyle.primary)
    async def start_rhyme(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.start_rhyme_battle(interaction.channel, starter=interaction.user)

    @discord.ui.button(label="🎬 Emoji Guess", style=discord.ButtonStyle.success)
    async def start_emoji(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await self.cog.start_emoji_guess(interaction.channel, starter=interaction.user)

    @discord.ui.button(label="🎭 Truth or Dare", style=discord.ButtonStyle.danger, row=0)
    async def start_tod(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🎭 SWEETY ARCADE • TRUTH OR DARE",
            description="Pick your fate below! Switch intensity anytime with **🌶️ Mode**.",
            color=discord.Color.from_rgb(168, 85, 247),
        )
        await interaction.response.send_message(embed=embed, view=TruthOrDareView(self.cog, mode="funny"))

    @discord.ui.button(label="🏆 Leaderboard", style=discord.ButtonStyle.secondary, row=1)
    async def show_lb(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild:
            return await interaction.response.send_message("Run this in a server!", ephemeral=True)
        embed = await self.cog.build_leaderboard_embed(interaction.guild)
        await interaction.response.send_message(embed=embed)


# ── Main Cog ─────────────────────────────────────────────────────────────────

class PartyGames(commands.Cog):
    """Interactive multiplayer server games: Word Chain, Rhyme Battle, Emoji Guess & Truth or Dare."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.active_games: Dict[int, Dict[str, Any]] = {}
        self.rhyme_cache: Dict[str, Set[str]] = {}
        self._table_ready = False

    async def cog_load(self):
        asyncio.create_task(self._ensure_tables())

    async def _ensure_tables(self):
        try:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS party_game_stats (
                    id SERIAL PRIMARY KEY,
                    guild_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    username TEXT,
                    total_points INTEGER DEFAULT 0,
                    best_streak INTEGER DEFAULT 0,
                    games_played INTEGER DEFAULT 0,
                    updated_at REAL DEFAULT 0,
                    UNIQUE(guild_id, user_id)
                );
                """
            )
            self._table_ready = True
        except Exception as e:
            logger.debug(f"Could not ensure party_game_stats table: {e}")

    def has_active_game(self, channel_id: int) -> bool:
        return channel_id in self.active_games

    async def _record_score(self, guild_id: int, user: discord.abc.User, points: int, streak: int = 0):
        if not self._table_ready:
            await self._ensure_tables()
        try:
            now_ts = time.time()
            row = await db.fetchrow(
                "SELECT total_points, best_streak, games_played FROM party_game_stats WHERE guild_id = ? AND user_id = ?",
                str(guild_id), str(user.id)
            )
            if row:
                new_pts = (row.get("total_points") or 0) + points
                new_best = max(row.get("best_streak") or 0, streak)
                new_games = (row.get("games_played") or 0) + 1
                await db.execute(
                    "UPDATE party_game_stats SET username = ?, total_points = ?, best_streak = ?, games_played = ?, updated_at = ? WHERE guild_id = ? AND user_id = ?",
                    user.display_name, new_pts, new_best, new_games, now_ts, str(guild_id), str(user.id)
                )
            else:
                await db.execute(
                    "INSERT INTO party_game_stats (guild_id, user_id, username, total_points, best_streak, games_played, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    str(guild_id), str(user.id), user.display_name, points, streak, 1, now_ts
                )
        except Exception as e:
            logger.debug(f"Failed to record party game score: {e}")

    async def _fetch_rhymes(self, word: str) -> Set[str]:
        """Fetches exact + near rhymes from Datamuse API with in-memory caching."""
        w = word.lower().strip()
        if w in self.rhyme_cache:
            return self.rhyme_cache[w]

        rhymes: Set[str] = set()
        try:
            timeout = aiohttp.ClientTimeout(total=3.0)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                for rel in ("rel_rhy", "rel_nry"):
                    url = f"https://api.datamuse.com/words?{rel}={w}&max=120"
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            for item in data:
                                rw = item.get("word", "").lower().strip()
                                if rw.isalpha() and rw != w:
                                    rhymes.add(rw)
        except Exception as e:
            logger.debug(f"Datamuse rhyme lookup failed for '{w}': {e}")

        if rhymes:
            self.rhyme_cache[w] = rhymes
        return rhymes

    async def generate_tod_prompt(self, choice: str, mode: str, player_name: str) -> str:
        """Generates a fresh Truth or Dare prompt via AI with curated fallback."""
        sys_inst = (
            "You are Sweety, a fun, witty Discord party game host. "
            "Generate ONE short, creative, SFW Truth or Dare prompt for a Discord server chat. "
            "Keep it engaging, playful, and under 25 words. Output ONLY the prompt text, no quotes or labels."
        )
        user_prompt = f"Generate a '{mode}' mode {choice.upper()} prompt for {player_name}."
        ai_text = await _call_bot_ai(self.bot, user_prompt, sys_inst)
        if ai_text and 8 < len(ai_text.strip()) < 220:
            return ai_text.strip().strip('"').strip("'")

        bank = CURATED_TRUTHS if choice == "truth" else CURATED_DARES
        return random.choice(bank.get(mode, bank["funny"]))

    async def _generate_emoji_puzzle(self, used_answers: Set[str]) -> Dict[str, Any]:
        """Picks an unused puzzle from curated list or generates a brand new one via AI."""
        available = [p for p in CURATED_EMOJI_PUZZLES if _normalize_guess(p["answer"]) not in used_answers]
        # 35% chance to ask AI for a fresh puzzle, or 100% if curated list is exhausted
        if not available or random.random() < 0.35:
            sys_inst = (
                "Create a fun Emoji Guessing Puzzle (famous movie, anime, game, song, or celebrity). "
                "Return valid JSON only: {\"emojis\": \"4-5 emojis\", \"answer\": \"Exact Title\", \"category\": \"Movie/Anime/Game/Song\"}"
            )
            avoid = ", ".join(list(used_answers)[-10:]) if used_answers else "none"
            raw = await _call_bot_ai(
                self.bot,
                f"Generate a creative, well-known emoji puzzle. Avoid: {avoid}",
                sys_inst,
                json_mode=True,
            )
            if raw:
                try:
                    parsed = json.loads(raw)
                    if parsed.get("emojis") and parsed.get("answer"):
                        if _normalize_guess(parsed["answer"]) not in used_answers:
                            return {
                                "emojis": parsed["emojis"],
                                "answer": parsed["answer"],
                                "aliases": [],
                                "category": parsed.get("category", "Pop Culture"),
                            }
                except Exception:
                    pass

        if available:
            return random.choice(available)
        return random.choice(CURATED_EMOJI_PUZZLES)

    # ── Word Chain Bomb Fuse & Wildcard Helpers ──────────────────────────────

    def _arm_wordchain_fuse(self, channel: discord.abc.Messageable, game: Dict[str, Any]):
        """Arms a 45s hot-potato fuse using a monotonic token to avoid race leaks."""
        token = game.get("fuse_token", 0) + 1
        game["fuse_token"] = token
        game["last_turn_ts"] = time.time()
        cid = channel.id

        async def _fuse_runner():
            try:
                await asyncio.sleep(33)
                g = self.active_games.get(cid)
                if not g or g.get("type") != "wordchain" or g.get("fuse_token") != token:
                    return
                next_char = g["current_word"][-1].upper()
                await channel.send(f"💣 **12s left!** Keep the chain alive with letter **`{next_char}`**!")

                await asyncio.sleep(12)
                g = self.active_games.get(cid)
                if not g or g.get("type") != "wordchain" or g.get("fuse_token") != token:
                    return
                streak = g.get("streak", 0)
                await channel.send(f"💥 **BOOM! The bomb exploded at a {streak}-word streak!**")
                await self.stop_channel_game(channel, ended_by="💣 Bomb Fuse")
            except Exception as e:
                logger.debug(f"WordChain fuse task ended: {e}")

        asyncio.create_task(_fuse_runner())

    def _roll_wordchain_modifier(self, next_char: str) -> Dict[str, Any]:
        """Picks a fun wildcard challenge for the next Word Chain turn."""
        options = [
            {"type": "min_len", "value": 6, "label": "📏 6+ Letters", "bonus_vc": 30},
            {"type": "double_letter", "value": True, "label": "🔁 Double Letters (e.g. apple, moon)", "bonus_vc": 30},
            {"type": "double_pts", "value": 2, "label": "💎 2x Points Round", "bonus_vc": 25},
            {"type": "speed", "value": 10, "label": "⚡ Speed Bonus (<10s)", "bonus_vc": 25},
        ]
        if next_char.lower() != "e":
            options.append({"type": "no_letter", "value": "e", "label": "🚫 No Letter 'E' Allowed", "bonus_vc": 35})
        return random.choice(options)

    # ── Game Starters ────────────────────────────────────────────────────────

    async def start_wordchain(self, channel: discord.abc.Messageable, starter: discord.abc.User, custom_word: Optional[str] = None):
        cid = channel.id
        if cid in self.active_games:
            gtype = self.active_games[cid]["type"]
            return await channel.send(f"⚠️ A **{gtype.title()}** game is already running here! Type `!stopgame` to end it first.")

        word = custom_word.lower().strip() if (custom_word and custom_word.isalpha() and len(custom_word) >= 2) else random.choice(STARTER_WORDS)
        game = {
            "type": "wordchain",
            "current_word": word,
            "used_words": {word},
            "last_user_id": None,
            "players": set(),
            "streak": 0,
            "scores": {},
            "modifier": None,
            "rerolls_left": 3,
            "fuse_token": 0,
            "last_turn_ts": time.time(),
            "started_at": time.time(),
        }
        self.active_games[cid] = game
        self._arm_wordchain_fuse(channel, game)

        embed = discord.Embed(
            title="🔗 ARCADE • WORD CHAIN (BOMB & WILDCARD EDITION)",
            description=(
                f"```ansi\n"
                f"STARTER WORD: \u001b[1;36m{word.upper()}\u001b[0m   ▶   NEXT LETTER: \u001b[1;33m{word[-1].upper()}\u001b[0m\n"
                f"```\n"
                "💣 **45s Hot-Potato Fuse** — Keep typing before the bomb blows!\n"
                "⚡ **Wildcards** — Random challenges (`6+ Letters`, `No 'E'`, `2x Points`, `Speed`) drop every few words!\n"
                "🧠 **Big Brain (7+ letters):** `+15 VC` • **Clutch (`X/Z/Q/J/K`):** `+25 VC`\n"
                "🔥 **Every 5-word milestone:** `+25 VC`+"
            ),
            color=discord.Color.from_rgb(99, 102, 241),
        )
        embed.set_footer(text=f"🎮 Hosted by {starter.display_name} • 3 Rerolls available")
        await channel.send(embed=embed, view=WordChainView(self, cid))

    async def start_rhyme_battle(self, channel: discord.abc.Messageable, starter: discord.abc.User):
        cid = channel.id
        if cid in self.active_games:
            gtype = self.active_games[cid]["type"]
            return await channel.send(f"⚠️ A **{gtype.title()}** game is already running here! Type `!stopgame` to end it first.")

        target = random.choice(RHYME_TARGETS)
        rhymes = await self._fetch_rhymes(target)
        self.active_games[cid] = {
            "type": "rhyme",
            "target": target,
            "valid_rhymes": rhymes,
            "used_words": {target},
            "used_targets": {target},
            "round": 1,
            "round_hits": 0,
            "scores": {},
            "streaks": {},
            "last_winner": None,
            "started_at": time.time(),
        }

        embed = discord.Embed(
            title="🎤 ARCADE • RHYME BATTLE (ROUND 1)",
            description=(
                f"```ansi\n"
                f"TARGET WORD: \u001b[1;35m{target.upper()}\u001b[0m   |   PROGRESS: 0/8 RHYMES\n"
                f"```\n"
                "• Drop unique rhyming words in chat (**+1 pt & +15 VC** each)\n"
                "• Consecutive hits build your **🔥 Rhyme Streak**\n"
                "• Auto-advances every **8 rhymes** or click **🔄 Next Rhyme Word**"
            ),
            color=discord.Color.from_rgb(236, 72, 153),
        )
        embed.set_footer(text=f"🎮 Hosted by {starter.display_name}")
        await channel.send(embed=embed, view=RhymeBattleView(self, cid))

    async def advance_rhyme_round(self, channel: discord.abc.Messageable):
        cid = channel.id
        game = self.active_games.get(cid)
        if not game or game.get("type") != "rhyme":
            return

        pool = [w for w in RHYME_TARGETS if w not in game["used_targets"]]
        if not pool:
            game["used_targets"].clear()
            pool = RHYME_TARGETS

        new_target = random.choice(pool)
        game["used_targets"].add(new_target)
        game["target"] = new_target
        game["used_words"] = {new_target}
        game["round"] += 1
        game["round_hits"] = 0
        game["advancing"] = False
        game["valid_rhymes"] = await self._fetch_rhymes(new_target)

        embed = discord.Embed(
            title=f"🎤 Rhyme Battle — Round {game['round']}!",
            description=f"New target word: **`{new_target.upper()}`**\nDrop your rhymes in chat!",
            color=discord.Color.magenta(),
        )
        await channel.send(embed=embed, view=RhymeBattleView(self, cid))

    async def start_emoji_guess(self, channel: discord.abc.Messageable, starter: discord.abc.User):
        cid = channel.id
        if cid in self.active_games:
            gtype = self.active_games[cid]["type"]
            return await channel.send(f"⚠️ A **{gtype.title()}** game is already running here! Type `!stopgame` to end it first.")

        self.active_games[cid] = {
            "type": "emoji",
            "round": 0,
            "used_answers": set(),
            "answer": "",
            "aliases": [],
            "category": "",
            "scores": {},
            "current_streak_user": None,
            "current_streak_count": 0,
            "started_at": time.time(),
        }
        await self.send_next_emoji_puzzle(channel, starter_name=starter.display_name)

    async def send_next_emoji_puzzle(self, channel: discord.abc.Messageable, starter_name: Optional[str] = None):
        cid = channel.id
        game = self.active_games.get(cid)
        if not game or game.get("type") != "emoji":
            return

        puzzle = await self._generate_emoji_puzzle(game["used_answers"])
        game["round"] += 1
        game["solved"] = False
        game["answer"] = puzzle["answer"]
        game["aliases"] = puzzle.get("aliases", [])
        game["category"] = puzzle.get("category", "Pop Culture")
        game["used_answers"].add(_normalize_guess(puzzle["answer"]))

        streak_user = game.get("current_streak_user")
        streak_cnt = game.get("current_streak_count", 0)
        streak_line = f" | 🔥 Hot Streak: **{streak_cnt}x**" if streak_user and streak_cnt > 1 else ""
        embed = discord.Embed(
            title=f"🎬 ARCADE • EMOJI GUESS #{game['round']}",
            description=(
                f"**Category:** `{game['category'].upper()}`{streak_line}\n"
                f"┏━━━━━━━━━━━━━━━━━━━━━━┓\n"
                f"# {puzzle['emojis']}\n"
                f"┗━━━━━━━━━━━━━━━━━━━━━━┛\n"
                "Type your answer in chat! First correct guess wins **+50 VC** + streak bonus!"
            ),
            color=discord.Color.from_rgb(245, 158, 11),
        )
        if starter_name:
            embed.set_footer(text=f"🎮 Hosted by {starter_name} • Click 💡 Hint if stuck")
        await channel.send(embed=embed, view=EmojiGuessView(self, cid))

    async def stop_channel_game(self, channel: discord.abc.Messageable, ended_by: str = "Player"):
        cid = channel.id
        game = self.active_games.pop(cid, None)
        if not game:
            return await channel.send("No active party game is running in this channel.")

        scores: Dict[int, Dict[str, Any]] = game.get("scores", {})
        sorted_scores = sorted(scores.items(), key=lambda x: x[1]["points"], reverse=True)

        lines = []
        medals = ["🥇", "🥈", "🥉"]
        for idx, (uid, info) in enumerate(sorted_scores[:10]):
            medal = medals[idx] if idx < 3 else f"**{idx+1}.**"
            lines.append(f"{medal} **{info['name']}** — `{info['points']}` pts")

        board_txt = "\n".join(lines) if lines else "*No points scored this session.*"
        extra = f"\n🔥 Final Chain Streak: **{game['streak']}**" if game["type"] == "wordchain" else ""

        embed = discord.Embed(
            title=f"🏁 {game['type'].title()} Ended!",
            description=f"Ended by **{ended_by}**{extra}\n\n**Session Leaderboard:**\n{board_txt}",
            color=discord.Color.teal(),
        )
        await channel.send(embed=embed)

    # ── Chat Listener for Active Games ───────────────────────────────────────

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        cid = message.channel.id
        game = self.active_games.get(cid)
        if not game:
            return

        content = message.content.strip()
        if not content or content.startswith(("!", "/", "$", ".")):
            return

        # Ignore messages that specifically ping Sweety so she can still chat if asked
        if self.bot.user and self.bot.user in message.mentions:
            return

        gtype = game["type"]

        # ── 1. WORD CHAIN HANDLER ────────────────────────────────────────────
        if gtype == "wordchain":
            # Only consider single-word alphabetical inputs
            if " " in content or not content.isalpha() or len(content) < 2:
                return

            word = content.lower()
            if len(set(word)) <= 1 or not any(v in word for v in "aeiouy"):
                return
            expected_char = game["current_word"][-1].lower()
            if word[0] != expected_char:
                return

            if word in game["used_words"]:
                try:
                    await message.add_reaction("🔁")
                except Exception:
                    pass
                return

            # Enforce alternating turns once 2+ players are active in the chain
            game["players"].add(message.author.id)
            if len(game["players"]) >= 2 and game["last_user_id"] == message.author.id:
                try:
                    await message.add_reaction("⏳")
                    tip = await message.channel.send(f"⏳ {message.author.mention}, wait for another member to take a turn!")
                    await asyncio.sleep(3.5)
                    await tip.delete()
                except Exception:
                    pass
                return

            # Valid word! Evaluate modifiers & quality bonuses
            prev_ts = game.get("last_turn_ts", time.time())
            elapsed = time.time() - prev_ts
            mod = game.get("modifier")

            # Enforce strict wildcard rule if active (except speed/2x which are pure bonuses)
            if mod and mod["type"] == "min_len" and len(word) < mod["value"]:
                try:
                    await message.add_reaction("📏")
                    tip = await message.channel.send(f"📏 {message.author.mention}, Wildcard active: word needs **{mod['value']}+ letters**!")
                    await asyncio.sleep(3.5)
                    await tip.delete()
                except Exception:
                    pass
                return
            if mod and mod["type"] == "no_letter" and mod["value"] in word:
                try:
                    await message.add_reaction("🚫")
                    tip = await message.channel.send(f"🚫 {message.author.mention}, Wildcard active: **no '{mod['value'].upper()}'** allowed!")
                    await asyncio.sleep(3.5)
                    await tip.delete()
                except Exception:
                    pass
                return
            if mod and mod["type"] == "double_letter" and not any(word[i] == word[i + 1] for i in range(len(word) - 1)):
                try:
                    await message.add_reaction("🔁")
                    tip = await message.channel.send(f"🔁 {message.author.mention}, Wildcard active: needs **double letters** (like `apple`, `moon`)!")
                    await asyncio.sleep(3.5)
                    await tip.delete()
                except Exception:
                    pass
                return

            game["current_word"] = word
            game["used_words"].add(word)
            game["last_user_id"] = message.author.id
            game["streak"] += 1
            game["modifier"] = None
            self._arm_wordchain_fuse(message.channel, game)

            pts = 2 if (mod and mod["type"] == "double_pts") else 1
            bonus_vc = 0
            perks = []

            if mod:
                if mod["type"] == "speed":
                    if elapsed <= mod["value"]:
                        bonus_vc += mod["bonus_vc"]
                        perks.append(f"⚡ Speed Clear (+{mod['bonus_vc']} VC)")
                else:
                    bonus_vc += mod["bonus_vc"]
                    perks.append(f"✨ {mod['label']} (+{mod['bonus_vc']} VC)")

            if len(word) >= 7:
                bonus_vc += 15
                perks.append("🧠 Big Brain (+15 VC)")
            if expected_char in ("x", "z", "q", "j", "k"):
                bonus_vc += 25
                perks.append(f"🔥 Clutch '{expected_char.upper()}' (+25 VC)")

            uid = message.author.id
            if uid not in game["scores"]:
                game["scores"][uid] = {"name": message.author.display_name, "points": 0}
            game["scores"][uid]["points"] += pts

            try:
                await message.add_reaction("💎" if mod else ("🧠" if len(word) >= 7 else "✅"))
                if bonus_vc > 0:
                    await db.add_user_vc(uid, bonus_vc)
            except Exception:
                pass

            await self._record_score(message.guild.id, message.author, points=pts, streak=game["streak"])

            if perks:
                await message.channel.send(
                    f"✨ {message.author.mention} played **`{word.upper()}`** — {' • '.join(perks)}! Next: **`{word[-1].upper()}`**"
                )

            # Every 4 words, drop a Wildcard Challenge; every 5 words, award Milestone VC
            if game["streak"] % 5 == 0:
                milestone_vc = 25 + (game["streak"] // 5) * 5
                try:
                    await db.add_user_vc(uid, milestone_vc)
                except Exception:
                    pass
                filled = "🟩" * 5
                await message.channel.send(
                    f"🔥 **{game['streak']}-Word Streak!** `{filled}` {message.author.mention} hit a milestone (**+{milestone_vc} VC**)! Next letter: **`{word[-1].upper()}`**"
                )
            elif game["streak"] >= 3 and game["streak"] % 4 == 0:
                next_mod = self._roll_wordchain_modifier(word[-1])
                game["modifier"] = next_mod
                await message.channel.send(
                    f"⚡ **WILDCARD CHALLENGE!** Next word starting with **`{word[-1].upper()}`**: **{next_mod['label']}** *(+{next_mod['bonus_vc']} VC)*!"
                )

        # ── 2. RHYME BATTLE HANDLER ──────────────────────────────────────────
        elif gtype == "rhyme":
            if " " in content or not content.isalpha() or len(content) < 2:
                return

            word = content.lower()
            target = game["target"]
            if word == target or word in game["used_words"]:
                return

            valid_set: Set[str] = game.get("valid_rhymes", set())
            is_rhyme = word in valid_set
            # Suffix fallback only if API returned empty
            if not valid_set and len(target) >= 3 and word.endswith(target[-2:]):
                is_rhyme = True

            if not is_rhyme:
                return

            game["used_words"].add(word)
            game["round_hits"] += 1

            uid = message.author.id
            if uid not in game["scores"]:
                game["scores"][uid] = {"name": message.author.display_name, "points": 0}
            game["scores"][uid]["points"] += 1

            if game["last_winner"] == uid:
                game["streaks"][uid] = game["streaks"].get(uid, 1) + 1
            else:
                game["streaks"][uid] = 1
            game["last_winner"] = uid
            cur_streak = game["streaks"][uid]

            try:
                await message.add_reaction("🎤")
                await db.add_user_vc(uid, 15)
            except Exception:
                pass

            await self._record_score(message.guild.id, message.author, points=1, streak=cur_streak)

            if game["round_hits"] >= 8 and not game.get("advancing"):
                game["advancing"] = True
                await message.channel.send(
                    f"✨ **8 rhymes found for `{target.upper()}`!** {message.author.mention} closed the round (**Streak: {cur_streak}**, **+15 VC** each)!"
                )
                await asyncio.sleep(1.5)
                if cid in self.active_games and self.active_games[cid].get("type") == "rhyme":
                    await self.advance_rhyme_round(message.channel)

        # ── 3. EMOJI GUESS HANDLER ───────────────────────────────────────────
        elif gtype == "emoji":
            if game.get("solved"):
                return
            guess_norm = _normalize_guess(content)
            if not guess_norm or len(guess_norm) < 2:
                return

            ans_norm = _normalize_guess(game["answer"])
            candidates = [ans_norm] + [_normalize_guess(a) for a in game.get("aliases", [])]

            matched = False
            for cand in candidates:
                if not cand:
                    continue
                if guess_norm == cand:
                    matched = True
                    break
                if len(cand) >= 5 and difflib.SequenceMatcher(None, guess_norm, cand).ratio() >= 0.84:
                    matched = True
                    break

            if not matched:
                return

            game["solved"] = True
            uid = message.author.id
            if game["current_streak_user"] == uid:
                game["current_streak_count"] += 1
            else:
                game["current_streak_user"] = uid
                game["current_streak_count"] = 1

            streak = game["current_streak_count"]
            reward_vc = 50 + min(100, (streak - 1) * 15)

            if uid not in game["scores"]:
                game["scores"][uid] = {"name": message.author.display_name, "points": 0}
            game["scores"][uid]["points"] += 1

            try:
                await message.add_reaction("🏆")
                await db.add_user_vc(uid, reward_vc)
            except Exception:
                pass

            await self._record_score(message.guild.id, message.author, points=1, streak=streak)

            streak_txt = f" • 🔥 **{streak}x Streak!**" if streak > 1 else ""
            await message.channel.send(
                f"🎉 {message.author.mention} guessed it: **`{game['answer']}`**! (**+{reward_vc} VC**{streak_txt})"
            )

            await asyncio.sleep(2.0)
            if cid in self.active_games and self.active_games[cid].get("type") == "emoji":
                await self.send_next_emoji_puzzle(message.channel)

    # ── Commands (Prefix + Slash) ────────────────────────────────────────────

    @commands.hybrid_command(name="party", aliases=["games", "fun", "partyhub"], description="🎉 Open Sweety's No-Bore Party Games Hub")
    async def party_hub(self, ctx: commands.Context):
        embed = discord.Embed(
            title="🕹️ SWEETY ARCADE • PARTY GAMES HUB",
            description=(
                "```ansi\n"
                "\u001b[1;35mPLAYER 1 READY\u001b[0m  •  4 LIVE MODES  •  WIN VC & STREAKS\n"
                "```\n"
                "🔗 **Word Chain** (`!wordchain`) — Keep the letter chain alive!\n"
                "🎤 **Rhyme Battle** (`!rhyme`) — Fast-paced rhyme showdown!\n"
                "🎬 **Emoji Guess** (`!emojiguess`) — Decode emoji movies, anime & songs!\n"
                "🎭 **Truth or Dare** (`!tod`) — Chill, Funny, or Spicy AI challenges!\n\n"
                "👇 **Press a button below to launch instantly!**"
            ),
            color=discord.Color.from_rgb(139, 92, 246),
        )
        embed.set_footer(text="🏆 Check server rankings anytime with !gametop or the Leaderboard button")
        await ctx.send(embed=embed, view=PartyHubView(self))

    @commands.command(name="wordchain", aliases=["wc", "chain"])
    async def cmd_wordchain(self, ctx: commands.Context, starter_word: Optional[str] = None):
        if not ctx.guild:
            return await ctx.send("Please run party games inside a server channel!")
        await self.start_wordchain(ctx.channel, starter=ctx.author, custom_word=starter_word)

    @commands.command(name="rhyme", aliases=["rhymebattle", "rb"])
    async def cmd_rhyme(self, ctx: commands.Context):
        if not ctx.guild:
            return await ctx.send("Please run party games inside a server channel!")
        await self.start_rhyme_battle(ctx.channel, starter=ctx.author)

    @commands.command(name="emojiguess", aliases=["emoji", "emojimovie", "eg"])
    async def cmd_emojiguess(self, ctx: commands.Context):
        if not ctx.guild:
            return await ctx.send("Please run party games inside a server channel!")
        await self.start_emoji_guess(ctx.channel, starter=ctx.author)

    @commands.command(name="tod", aliases=["truthordare"])
    async def cmd_tod(self, ctx: commands.Context, target: Optional[discord.Member] = None, mode: str = "funny"):
        mode_clean = mode.lower().strip()
        if mode_clean not in ("chill", "funny", "spicy"):
            mode_clean = "funny"

        who = target.mention if target else "everyone"
        embed = discord.Embed(
            title="🎭 Sweety's Truth or Dare",
            description=f"Step up, {who}! Choose **Truth**, **Dare**, or **Random** below.",
            color=discord.Color.purple(),
        )
        await ctx.send(embed=embed, view=TruthOrDareView(self, mode=mode_clean, target_user=target))

    @commands.command(name="truth")
    async def cmd_truth(self, ctx: commands.Context, target: Optional[discord.Member] = None, mode: str = "funny"):
        mode_clean = mode.lower().strip() if mode.lower().strip() in ("chill", "funny", "spicy") else "funny"
        player = target or ctx.author
        prompt_text = await self.generate_tod_prompt("truth", mode_clean, player.display_name)
        embed = discord.Embed(
            title=f"🟢 TRUTH • {mode_clean.title()} Mode",
            description=f"{player.mention}\n\n> **{prompt_text}**",
            color=discord.Color.green(),
        )
        await ctx.send(embed=embed, view=TruthOrDareView(self, mode=mode_clean))

    @commands.command(name="dare")
    async def cmd_dare(self, ctx: commands.Context, target: Optional[discord.Member] = None, mode: str = "funny"):
        mode_clean = mode.lower().strip() if mode.lower().strip() in ("chill", "funny", "spicy") else "funny"
        player = target or ctx.author
        prompt_text = await self.generate_tod_prompt("dare", mode_clean, player.display_name)
        embed = discord.Embed(
            title=f"🔥 DARE • {mode_clean.title()} Mode",
            description=f"{player.mention}\n\n> **{prompt_text}**",
            color=discord.Color.orange(),
        )
        await ctx.send(embed=embed, view=TruthOrDareView(self, mode=mode_clean))

    @commands.command(name="stopgame", aliases=["endgame", "quitgame"])
    async def cmd_stopgame(self, ctx: commands.Context):
        await self.stop_channel_game(ctx.channel, ended_by=ctx.author.display_name)

    async def build_leaderboard_embed(self, guild: discord.Guild) -> discord.Embed:
        if not self._table_ready:
            await self._ensure_tables()

        rows = await db.fetch(
            "SELECT user_id, username, total_points, best_streak FROM party_game_stats WHERE guild_id = ? ORDER BY total_points DESC LIMIT 10",
            str(guild.id)
        )
        if not rows:
            return discord.Embed(
                title=f"🏆 {guild.name} — Arcade Leaderboard",
                description="No party game scores yet! Start with `/party`, `!wordchain`, `!rhyme`, or `!emojiguess`.",
                color=discord.Color.gold(),
            )

        medals = ["🥇", "🥈", "🥉"]
        lines = []
        for idx, r in enumerate(rows):
            medal = medals[idx] if idx < 3 else f"**{idx+1}.**"
            name = r.get("username") or f"User {r.get('user_id')}"
            pts = r.get("total_points") or 0
            best = r.get("best_streak") or 0
            lines.append(f"{medal} **{name}** — `{pts}` pts • 🔥 Best Streak: `{best}`")

        return discord.Embed(
            title=f"🏆 {guild.name} — Arcade Leaderboard",
            description="\n".join(lines),
            color=discord.Color.gold(),
        )

    @commands.command(name="gametop", aliases=["partylb", "streaktop"])
    async def cmd_gametop(self, ctx: commands.Context):
        if not ctx.guild:
            return
        embed = await self.build_leaderboard_embed(ctx.guild)
        await ctx.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(PartyGames(bot))
