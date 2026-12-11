"use client";

import React, { useState, useEffect } from "react";
import { useDashboard } from "@/context/DashboardContext";
import {
  Gamepad2,
  Link2,
  Mic2,
  Film,
  Flame,
  Trophy,
  Play,
  Square,
  Sparkles,
  Users,
  Zap,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Loader2
} from "lucide-react";

export default function PartyGamesTab() {
  const { backendUrl, token, guilds } = useDashboard();

  const [selectedGuild, setSelectedGuild] = useState<string>(guilds[0]?.id || "");
  const [channels, setChannels] = useState<any[]>([]);
  const [selectedChannel, setSelectedChannel] = useState<string>("");
  const [loadingChannels, setLoadingChannels] = useState<boolean>(false);

  const [activeGames, setActiveGames] = useState<any[]>([]);
  const [leaderboard, setLeaderboard] = useState<any[]>([]);
  const [loadingState, setLoadingState] = useState<boolean>(false);

  const [customWord, setCustomWord] = useState<string>("");
  const [todMode, setTodMode] = useState<"chill" | "funny" | "spicy">("funny");
  const [launching, setLaunching] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<{ text: string; success: boolean } | null>(null);

  useEffect(() => {
    if (guilds.length > 0 && !selectedGuild) {
      setSelectedGuild(guilds[0].id);
    }
  }, [guilds, selectedGuild]);

  useEffect(() => {
    if (!selectedGuild || !token) return;
    const fetchChannels = async () => {
      setLoadingChannels(true);
      try {
        const res = await fetch(`${backendUrl}/api/guilds/${selectedGuild}/channels`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          const list: any[] = Array.isArray(data) ? data : (data.channels || []);
          const textChannels = list.filter((c: any) => c.type === 0 || c.type === 5 || !c.type || c.type === "text" || c.type === "news");
          const finalChannels = textChannels.length > 0 ? textChannels : list;
          setChannels(finalChannels);
          if (finalChannels.length > 0) setSelectedChannel(finalChannels[0].id);
        }
      } catch (err) {
        console.error("Failed to fetch channels for Games UI:", err);
      } finally {
        setLoadingChannels(false);
      }
    };
    fetchChannels();
  }, [selectedGuild, backendUrl, token]);

  const fetchGameState = async () => {
    if (!token || !selectedGuild) return;
    setLoadingState(true);
    try {
      const res = await fetch(`${backendUrl}/api/games/state?guild_id=${selectedGuild}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setActiveGames(data.active_games || []);
        setLeaderboard(data.leaderboard || []);
      }
    } catch (err) {
      console.error("Failed to fetch games state:", err);
    } finally {
      setLoadingState(false);
    }
  };

  useEffect(() => {
    fetchGameState();
    const interval = setInterval(fetchGameState, 10000);
    return () => clearInterval(interval);
  }, [selectedGuild, token, backendUrl]);

  const launchGame = async (gameType: string) => {
    if (!selectedGuild || !selectedChannel) {
      setStatusMsg({ text: "Select a server and text channel first.", success: false });
      return;
    }
    setLaunching(gameType);
    setStatusMsg(null);
    try {
      const res = await fetch(`${backendUrl}/api/games/start`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          guild_id: selectedGuild,
          channel_id: selectedChannel,
          game_type: gameType,
          starter_word: gameType === "wordchain" && customWord.trim() ? customWord.trim() : undefined,
          mode: todMode
        })
      });
      const data = await res.json();
      if (res.ok && data.success) {
        setStatusMsg({ text: data.message, success: true });
        setCustomWord("");
        fetchGameState();
      } else {
        setStatusMsg({ text: data.detail || "Could not launch game.", success: false });
      }
    } catch {
      setStatusMsg({ text: "Network error launching game.", success: false });
    } finally {
      setLaunching(null);
    }
  };

  const stopGame = async (channelId: string) => {
    setLaunching(`stop_${channelId}`);
    try {
      const res = await fetch(`${backendUrl}/api/games/stop`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          guild_id: selectedGuild,
          channel_id: channelId,
          game_type: "stop"
        })
      });
      const data = await res.json();
      if (res.ok && data.success) {
        setStatusMsg({ text: data.message, success: true });
        fetchGameState();
      }
    } catch {
      setStatusMsg({ text: "Network error stopping game.", success: false });
    } finally {
      setLaunching(null);
    }
  };

  const gameCards = [
    {
      id: "wordchain",
      title: "Word Chain",
      badge: "STREAK MODE",
      desc: "Members chain words by last letter. +25 VC milestone every 5 words!",
      icon: Link2,
      gradient: "from-indigo-600/20 via-blue-600/10 to-zinc-950",
      border: "border-indigo-500/30 hover:border-indigo-400/60",
      accent: "text-indigo-400",
      btn: "bg-indigo-600 hover:bg-indigo-500 shadow-indigo-600/25"
    },
    {
      id: "rhyme",
      title: "Rhyme Battle",
      badge: "FAST PACE",
      desc: "Drop unique rhymes for the target word. +15 VC per hit & streak combos!",
      icon: Mic2,
      gradient: "from-pink-600/20 via-fuchsia-600/10 to-zinc-950",
      border: "border-pink-500/30 hover:border-pink-400/60",
      accent: "text-pink-400",
      btn: "bg-pink-600 hover:bg-pink-500 shadow-pink-600/25"
    },
    {
      id: "emojiguess",
      title: "Emoji Guess",
      badge: "AI + CURATED",
      desc: "Decode emoji movies, anime, songs & legends. +50 VC + streak multiplier!",
      icon: Film,
      gradient: "from-amber-600/20 via-orange-600/10 to-zinc-950",
      border: "border-amber-500/30 hover:border-amber-400/60",
      accent: "text-amber-400",
      btn: "bg-amber-600 hover:bg-amber-500 shadow-amber-600/25"
    },
    {
      id: "tod",
      title: "Truth or Dare",
      badge: "SOCIAL CHAOS",
      desc: "Interactive Chill, Funny & Spicy AI challenges with instant buttons!",
      icon: Flame,
      gradient: "from-purple-600/20 via-rose-600/10 to-zinc-950",
      border: "border-purple-500/30 hover:border-purple-400/60",
      accent: "text-purple-400",
      btn: "bg-purple-600 hover:bg-purple-500 shadow-purple-600/25"
    }
  ];

  return (
    <div className="space-y-6">
      {/* Arcade Header */}
      <div className="p-6 bg-gradient-to-r from-purple-900/30 via-indigo-900/20 to-pink-900/20 rounded-2xl border border-purple-500/25 backdrop-blur-md flex flex-col md:flex-row md:items-center justify-between gap-4 relative overflow-hidden">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-purple-500/20 rounded-2xl border border-purple-400/40 text-purple-300 shadow-lg shadow-purple-500/20">
            <Gamepad2 className="h-6 w-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-extrabold tracking-tight text-zinc-100">Sweety Arcade Arena</h2>
              <span className="px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-300">
                Live Multiplayer
              </span>
            </div>
            <p className="text-xs text-zinc-400 mt-0.5">
              Launch interactive games directly into any Discord channel and monitor live streaks.
            </p>
          </div>
        </div>

        {/* Target Server & Channel Bar */}
        <div className="flex flex-wrap items-center gap-2.5">
          <select
            value={selectedGuild}
            onChange={(e) => setSelectedGuild(e.target.value)}
            className="px-3 py-2 bg-zinc-950/80 rounded-xl border border-zinc-800 text-xs text-zinc-200 focus:outline-none focus:border-purple-500"
          >
            {guilds.map((g) => (
              <option key={g.id} value={g.id}>
                {g.name}
              </option>
            ))}
          </select>

          <select
            value={selectedChannel}
            onChange={(e) => setSelectedChannel(e.target.value)}
            disabled={loadingChannels || channels.length === 0}
            className="px-3 py-2 bg-zinc-950/80 rounded-xl border border-zinc-800 text-xs text-zinc-200 focus:outline-none focus:border-purple-500 disabled:opacity-50"
          >
            {channels.map((c) => (
              <option key={c.id} value={c.id}>
                #{c.name}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={fetchGameState}
            className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded-xl border border-zinc-800 text-zinc-300 transition cursor-pointer"
            title="Refresh Arcade Status"
          >
            <RefreshCw className={`h-4 w-4 ${loadingState ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {statusMsg && (
        <div
          className={`p-3.5 rounded-xl border text-xs flex items-center gap-2 ${
            statusMsg.success
              ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
              : "bg-red-500/10 border-red-500/30 text-red-300"
          }`}
        >
          {statusMsg.success ? <CheckCircle2 className="h-4 w-4 shrink-0" /> : <AlertCircle className="h-4 w-4 shrink-0" />}
          <span>{statusMsg.text}</span>
        </div>
      )}

      {/* 4 Game Launcher Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {gameCards.map((card) => {
          const Icon = card.icon;
          const isBusy = launching === card.id;
          return (
            <div
              key={card.id}
              className={`p-5 rounded-2xl bg-gradient-to-br ${card.gradient} border ${card.border} transition-all duration-200 flex flex-col justify-between gap-4`}
            >
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <div className={`p-2 rounded-xl bg-zinc-950/70 border border-zinc-800 ${card.accent}`}>
                      <Icon className="h-5 w-5" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-zinc-100">{card.title}</h3>
                      <span className={`text-[10px] font-bold tracking-wider uppercase ${card.accent}`}>
                        {card.badge}
                      </span>
                    </div>
                  </div>
                </div>
                <p className="text-xs text-zinc-400 leading-relaxed">{card.desc}</p>

                {card.id === "wordchain" && (
                  <input
                    type="text"
                    value={customWord}
                    onChange={(e) => setCustomWord(e.target.value)}
                    placeholder="Optional starter word (e.g. dragon)"
                    className="w-full px-3 py-1.5 bg-zinc-950/70 rounded-xl border border-zinc-800 text-xs text-zinc-200 focus:outline-none focus:border-indigo-500"
                  />
                )}

                {card.id === "tod" && (
                  <div className="flex items-center gap-2">
                    {(["chill", "funny", "spicy"] as const).map((m) => (
                      <button
                        key={m}
                        type="button"
                        onClick={() => setTodMode(m)}
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold capitalize border transition cursor-pointer ${
                          todMode === m
                            ? "bg-purple-500/25 border-purple-400 text-purple-200"
                            : "bg-zinc-950/60 border-zinc-800 text-zinc-400 hover:text-zinc-200"
                        }`}
                      >
                        {m}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              <button
                type="button"
                disabled={!!launching}
                onClick={() => launchGame(card.id)}
                className={`w-full py-2.5 px-4 rounded-xl text-xs font-bold text-white flex items-center justify-center gap-2 shadow-lg transition cursor-pointer disabled:opacity-50 ${card.btn}`}
              >
                {isBusy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                <span>{isBusy ? "Launching..." : `Launch ${card.title} in Channel`}</span>
              </button>
            </div>
          );
        })}
      </div>

      {/* Bottom Row: Active Sessions + Leaderboard */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Live Active Games */}
        <div className="p-5 rounded-2xl glass-card space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-300 flex items-center gap-2">
              <Zap className="h-4 w-4 text-emerald-400" />
              Active Channel Sessions
            </h3>
            <span className="text-[11px] text-zinc-500">{activeGames.length} running</span>
          </div>

          {activeGames.length === 0 ? (
            <div className="py-8 text-center text-xs text-zinc-500 border border-dashed border-zinc-800 rounded-xl">
              No active games in this server right now. Launch one above!
            </div>
          ) : (
            <div className="space-y-2.5">
              {activeGames.map((g) => (
                <div
                  key={g.channel_id}
                  className="p-3.5 bg-zinc-900/70 rounded-xl border border-zinc-800 flex items-center justify-between gap-3"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-zinc-100 uppercase">{g.type}</span>
                      <span className="text-[11px] text-purple-300">#{g.channel_name}</span>
                    </div>
                    <p className="text-[11px] text-zinc-400 mt-0.5">
                      {g.current_word ? `Word: ${g.current_word.toUpperCase()} • ` : ""}
                      {g.streak ? `Streak: ${g.streak} • ` : ""}
                      Players: {g.players_count}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => stopGame(g.channel_id)}
                    className="px-3 py-1.5 bg-red-500/15 hover:bg-red-500/25 border border-red-500/30 text-red-300 rounded-lg text-[11px] font-semibold flex items-center gap-1 cursor-pointer"
                  >
                    <Square className="h-3 w-3" />
                    <span>Stop</span>
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Arcade Leaderboard */}
        <div className="p-5 rounded-2xl glass-card space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-300 flex items-center gap-2">
              <Trophy className="h-4 w-4 text-amber-400" />
              Server Streak Leaderboard
            </h3>
            <span className="text-[11px] text-zinc-500">Top 10</span>
          </div>

          {leaderboard.length === 0 ? (
            <div className="py-8 text-center text-xs text-zinc-500 border border-dashed border-zinc-800 rounded-xl">
              No scores recorded yet. Play a round to claim #1!
            </div>
          ) : (
            <div className="space-y-2">
              {leaderboard.map((row, idx) => (
                <div
                  key={row.user_id || idx}
                  className="px-3.5 py-2.5 bg-zinc-900/60 rounded-xl border border-zinc-800/80 flex items-center justify-between"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-xs font-extrabold text-amber-400 w-5">
                      {idx === 0 ? "🥇" : idx === 1 ? "🥈" : idx === 2 ? "🥉" : `#${idx + 1}`}
                    </span>
                    <span className="text-xs font-semibold text-zinc-200">{row.username || row.user_id}</span>
                  </div>
                  <div className="flex items-center gap-3 text-[11px]">
                    <span className="text-purple-300 font-bold">{row.total_points} pts</span>
                    <span className="text-amber-300/90 font-semibold">🔥 {row.best_streak}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
