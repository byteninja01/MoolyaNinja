"use client";

import React from "react";
import { Mic, MicOff, Volume2, Sparkles, CheckCircle2, AlertCircle, Square, Languages, Clock } from "lucide-react";
import { GNANI_10_LANGUAGES } from "@/types/api";

export type OrbState = "idle" | "listening" | "transcribing" | "processing" | "speaking" | "error";

interface VoiceAssistantOrbProps {
  state: OrbState;
  transcript?: string;
  language?: string;
  onLanguageChange?: (lang: string) => void;
  recordingSeconds?: number;
  verdictPreview?: string;
  errorMessage?: string | null;
  onToggleRecording: () => void;
  onStopRecording?: () => void;
}

export function VoiceAssistantOrb({
  state,
  transcript,
  language = "hi-IN",
  onLanguageChange,
  recordingSeconds = 0,
  verdictPreview,
  errorMessage,
  onToggleRecording,
  onStopRecording,
}: VoiceAssistantOrbProps) {
  const isListening = state === "listening";
  const isSpeaking = state === "speaking";
  const isProcessing = state === "transcribing" || state === "processing";

  return (
    <div className="bg-white rounded-card-lg border border-moolya-border p-6 shadow-moolya-card relative overflow-hidden flex flex-col justify-between h-full min-h-[460px]">
      {/* Top Header */}
      <div>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className={`w-2.5 h-2.5 rounded-full ${isListening ? "bg-rose-500 animate-ping" : "bg-moolya-purple animate-pulse"}`} />
            <h3 className="font-extrabold text-moolya-text text-base tracking-tight">
              Moolya Voice Assistant
            </h3>
          </div>
          <span className="text-[11px] font-semibold text-moolya-purple bg-moolya-lavender px-2.5 py-0.5 rounded-full border border-moolya-border">
            Gnani 10-Language Indic AI
          </span>
        </div>

        {/* Language selector and speech rule */}
        <div className="flex items-center justify-between mt-2 pt-2 border-t border-moolya-border/60">
          <div className="flex items-center space-x-1.5 text-xs text-moolya-muted">
            <Languages className="w-3.5 h-3.5 text-moolya-purple" />
            <select
              value={language}
              onChange={(e) => onLanguageChange && onLanguageChange(e.target.value)}
              className="text-xs bg-moolya-bg border border-moolya-border text-moolya-text font-bold rounded-lg px-2 py-1 focus:outline-none"
            >
              {GNANI_10_LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name} ({lang.script})
                </option>
              ))}
            </select>
          </div>
          <span className="text-[10px] text-moolya-muted font-bold flex items-center">
            <Clock className="w-3 h-3 mr-1 text-moolya-purple" />
            Max 10s speech rule
          </span>
        </div>
      </div>

      {/* Center: Interactive Dynamic Orb */}
      <div className="my-6 flex flex-col items-center justify-center relative">
        {/* Outer Glow Circles */}
        <div
          className={`absolute w-44 h-44 rounded-full transition-all duration-700 pointer-events-none ${
            isListening
              ? "bg-rose-400/20 scale-125 animate-ping"
              : isProcessing
              ? "bg-moolya-purple/20 scale-115 animate-orb-pulse"
              : isSpeaking
              ? "bg-emerald-400/20 scale-120 animate-orb-pulse"
              : "bg-moolya-lavender/60 scale-100"
          }`}
        />

        {/* Mid Gradient Ring */}
        <div
          className={`relative w-36 h-36 rounded-full flex items-center justify-center p-1 transition-all duration-500 shadow-md ${
            isListening
              ? "bg-gradient-to-tr from-rose-500 to-amber-400 animate-spin"
              : isProcessing
              ? "bg-gradient-to-tr from-moolya-purple to-moolya-purple-deep animate-spin"
              : isSpeaking
              ? "bg-gradient-to-tr from-emerald-500 to-teal-400"
              : "bg-gradient-to-tr from-moolya-lavender via-white to-moolya-border"
          }`}
          style={{ animationDuration: isProcessing || isListening ? "4s" : "0s" }}
        >
          {/* Inner Core Button */}
          <button
            onClick={onToggleRecording}
            aria-label={isListening ? "Stop listening" : "Start voice input"}
            className={`w-full h-full rounded-full bg-white flex flex-col items-center justify-center transition-transform hover:scale-95 group focus:outline-none ${
              isListening ? "ring-4 ring-rose-200" : ""
            }`}
          >
            {isListening ? (
              <Square className="w-8 h-8 text-rose-600 fill-rose-600 animate-pulse" />
            ) : isSpeaking ? (
              <Volume2 className="w-8 h-8 text-emerald-600 animate-bounce" />
            ) : isProcessing ? (
              <Sparkles className="w-8 h-8 text-moolya-purple animate-spin" />
            ) : (
              <Mic className="w-8 h-8 text-moolya-purple group-hover:scale-110 transition-transform" />
            )}

            <span className="text-[10px] font-bold text-moolya-muted mt-1 uppercase tracking-wider">
              {state === "listening" && "Tap to Stop"}
              {state === "transcribing" && "Transcribing..."}
              {state === "processing" && "Understanding..."}
              {state === "speaking" && "Speaking..."}
              {state === "idle" && "Tap to Speak"}
              {state === "error" && "Retry Voice"}
            </span>
          </button>
        </div>

        {/* Prominent Stop Button & 10s Timer when Listening */}
        {isListening && (
          <div className="w-full max-w-[280px] mt-4 space-y-2">
            {/* Visual countdown progress */}
            <div className="flex items-center justify-between text-xs font-bold text-rose-700">
              <span className="flex items-center">
                <span className="w-2 h-2 rounded-full bg-rose-600 animate-ping mr-1.5" />
                Listening...
              </span>
              <span>{recordingSeconds}s / 10s (Auto-stop)</span>
            </div>
            <div className="w-full h-1.5 bg-rose-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-rose-600 transition-all duration-1000 ease-linear rounded-full"
                style={{ width: `${(recordingSeconds / 10) * 100}%` }}
              />
            </div>

            {/* Explicit Red Stop Button */}
            <button
              onClick={onStopRecording || onToggleRecording}
              className="w-full py-2.5 px-4 rounded-full bg-rose-600 hover:bg-rose-700 text-white font-extrabold text-xs flex items-center justify-center space-x-2 shadow-md transition hover:scale-102"
            >
              <Square className="w-3.5 h-3.5 fill-white" />
              <span>Stop Listening (Done)</span>
            </button>
          </div>
        )}

        {/* Audio Wave Indicator when speaking */}
        {isSpeaking && (
          <div className="flex items-center space-x-1 mt-4 h-5">
            <span className="w-1 h-3 bg-emerald-600 rounded-full animate-wave-pulse" style={{ animationDelay: "0ms" }} />
            <span className="w-1 h-5 bg-emerald-600 rounded-full animate-wave-pulse" style={{ animationDelay: "150ms" }} />
            <span className="w-1 h-4 bg-emerald-600 rounded-full animate-wave-pulse" style={{ animationDelay: "300ms" }} />
            <span className="w-1 h-6 bg-emerald-600 rounded-full animate-wave-pulse" style={{ animationDelay: "450ms" }} />
            <span className="w-1 h-3 bg-emerald-600 rounded-full animate-wave-pulse" style={{ animationDelay: "200ms" }} />
          </div>
        )}
      </div>

      {/* Bottom: Transcript & Conversation Preview */}
      <div className="bg-moolya-bg rounded-2xl border border-moolya-border p-3.5 space-y-2">
        <div className="flex items-center justify-between text-[11px]">
          <span className="font-bold text-moolya-muted uppercase tracking-wider">
            {transcript ? "Recognized Input" : "Voice Status"}
          </span>
          <span className="font-semibold text-moolya-purple">
            {GNANI_10_LANGUAGES.find((l) => l.code === language)?.name || language}
          </span>
        </div>

        {errorMessage ? (
          <div className="text-xs text-rose-600 flex items-center space-x-1.5">
            <AlertCircle className="w-3.5 h-3.5 shrink-0" />
            <span className="line-clamp-2">{errorMessage}</span>
          </div>
        ) : transcript ? (
          <p className="text-xs font-semibold text-moolya-text line-clamp-2 italic">
            "{transcript}"
          </p>
        ) : (
          <p className="text-xs text-moolya-muted line-clamp-2">
            Click the orb, speak for up to 10s: <em>"25 hazaar ke andar gaming aur camera phone..."</em>
          </p>
        )}

        {verdictPreview && (
          <div className="pt-2 border-t border-moolya-border/60 text-[11px] text-moolya-text flex items-start space-x-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
            <span className="line-clamp-2">{verdictPreview}</span>
          </div>
        )}
      </div>
    </div>
  );
}
