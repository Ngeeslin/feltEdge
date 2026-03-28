import {
  AssistantRuntimeProvider,
  useLocalRuntime,
  type ChatModelAdapter,
  type ChatModelRunOptions,
  ThreadPrimitive,
  ComposerPrimitive,
  MessagePrimitive,
} from "@assistant-ui/react";
import { triggerMyTurn } from "../services/backendApi";
import type { GameState, Recommendation } from "../types/game";

function formatRecommendation(rec: Recommendation): string {
  const parts = [
    `**${rec.action.toUpperCase()}**${rec.amount ? ` $${rec.amount}` : ""} — ${Math.round(rec.confidence * 100)}% confidence`,
    "",
    `Win: ${rec.winProbability}% | Pot odds: ${rec.potOdds}%`,
    "",
    rec.reasoning,
  ];

  if (rec.agentTrace) {
    parts.push(
      "",
      "---",
      "**Hand:** " + (rec.agentTrace.handAnalysis || "N/A"),
      "**Odds:** " + (rec.agentTrace.potOddsAnalysis || "N/A"),
      "**Read:** " + (rec.agentTrace.opponentProfile || "N/A"),
    );
  }

  return parts.join("\n");
}

function speakRecommendation(rec: Recommendation) {
  if (!("speechSynthesis" in window)) return;
  const text = `${rec.action}${rec.amount ? ` to ${rec.amount}` : ""}, ${Math.round(rec.confidence * 100)}% confidence`;
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = 1.1;
  utterance.volume = 0.4;
  speechSynthesis.speak(utterance);
}

function MyMessage() {
  return (
    <MessagePrimitive.Root>
      <div className="chat-message user mb-3">
        <MessagePrimitive.Content />
      </div>
    </MessagePrimitive.Root>
  );
}

function AssistantMessage() {
  return (
    <MessagePrimitive.Root>
      <div className="chat-message assistant mb-3">
        <MessagePrimitive.Content />
      </div>
    </MessagePrimitive.Root>
  );
}

function MyThread() {
  return (
    <ThreadPrimitive.Root className="flex flex-col h-full">
      <ThreadPrimitive.Viewport className="flex-1 overflow-y-auto p-4 scroll-styled">
        <ThreadPrimitive.Messages
          components={{
            UserMessage: MyMessage,
            AssistantMessage: AssistantMessage,
          }}
        />
      </ThreadPrimitive.Viewport>
      <div style={{ borderTop: "1px solid var(--noir-border-subtle)" }} className="p-3">
        <ComposerPrimitive.Root className="flex gap-2">
          <ComposerPrimitive.Input
            placeholder="Ask about strategy..."
            className="flex-1 px-4 py-2.5 rounded-10 text-sm focus:outline-none"
            style={{
              background: "var(--noir-card)",
              border: "1px solid var(--noir-border)",
              color: "var(--text-primary)",
              borderRadius: 10,
              fontFamily: "DM Sans, sans-serif",
            }}
          />
          <ComposerPrimitive.Send className="btn btn-gold" style={{ padding: "10px 16px", fontSize: 13 }}>
            Ask
          </ComposerPrimitive.Send>
        </ComposerPrimitive.Root>
      </div>
    </ThreadPrimitive.Root>
  );
}

const SUGGESTIONS = ["What should I do?", "Analyze my hand", "Read opponents", "Pot odds?"];

function StrategyChatInner({ gameState }: { gameState: GameState }) {
  const adapter: ChatModelAdapter = {
    async run({ messages }: ChatModelRunOptions) {
      const lastMessage = messages[messages.length - 1];
      const userText =
        lastMessage?.role === "user"
          ? lastMessage.content
              .filter((c): c is { type: "text"; text: string } => c.type === "text")
              .map((c) => c.text)
              .join(" ")
          : undefined;

      try {
        const raw = await triggerMyTurn(gameState, userText);
        // Map snake_case backend response to camelCase frontend type
        const rec: Recommendation = {
          action: raw.action,
          amount: raw.amount,
          confidence: raw.confidence ?? 0,
          potOdds: raw.pot_odds ?? raw.potOdds ?? 0,
          winProbability: raw.win_probability ?? raw.winProbability ?? 0,
          reasoning: raw.reasoning ?? "",
          agentTrace: {
            handAnalysis: raw.agent_trace?.handAnalysis ?? raw.agent_trace?.hand_analysis ?? "",
            potOddsAnalysis: raw.agent_trace?.potOddsAnalysis ?? raw.agent_trace?.pot_odds_analysis ?? "",
            opponentProfile: raw.agent_trace?.opponentProfile ?? raw.agent_trace?.opponent_profile ?? "",
            finalStrategy: raw.agent_trace?.finalStrategy ?? raw.agent_trace?.final_strategy ?? "",
          },
        };
        const text = formatRecommendation(rec);
        speakRecommendation(rec);
        return { content: [{ type: "text" as const, text }] };
      } catch (err) {
        return {
          content: [
            {
              type: "text" as const,
              text: `Error: ${err instanceof Error ? err.message : "Unknown error"}`,
            },
          ],
        };
      }
    },
  };

  const runtime = useLocalRuntime(adapter);

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <MyThread />
    </AssistantRuntimeProvider>
  );
}

export default function StrategyModal({
  open,
  onClose,
  gameState,
}: {
  open: boolean;
  onClose: () => void;
  gameState: GameState;
}) {
  if (!open) return null;

  return (
    <div className="strategy-overlay" onClick={onClose}>
      <div className="strategy-modal panel" onClick={(e) => e.stopPropagation()}>
        <div className="panel-header">
          <h3>Strategy</h3>
          <button
            onClick={onClose}
            className="cursor-pointer"
            style={{
              background: "none",
              border: "none",
              color: "var(--text-muted)",
              fontSize: 18,
              lineHeight: 1,
              fontFamily: "DM Sans",
            }}
          >
            &times;
          </button>
        </div>
        <div className="flex-1 min-h-0">
          <StrategyChatInner gameState={gameState} />
        </div>
        <div className="px-4 py-3 flex gap-2 flex-wrap" style={{ borderTop: "1px solid var(--noir-border-subtle)" }}>
          {SUGGESTIONS.map((s) => (
            <button key={s} className="suggestion-pill">
              {s}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
