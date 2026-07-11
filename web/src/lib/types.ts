// Server event types
export type ServerEvent =
  | { type: "stt_chunk"; timestamp: number; text: string }
  | { type: "stt_output"; timestamp: number; text: string }
  | { type: "agent_trigger"; timestamp: number; text: string}
  | { type: "agent_chunk"; timestamp: number; text: string }
  | {
      type: "tool_call";
      timestamp: number;
      tool_name: string;
      args: Record<string, unknown>;
    }
  | { type: "tool_return";
      timestamp: number; 
      tool_name: string; 
      result: string 
      args: Record<string, unknown>;
    }

  | { type: "agent_end"; timestamp: number; text: string }
  | { type: "tts_chunk"; audio_data: string; timestamp: number }
  | { type: "interrupt"; timestamp: number };

// Session state
export interface SessionState {
  id: string | null;
  createdAt: string | null;
  connected: boolean;
  recording: boolean;
  status: "ready" | "connecting" | "listening" | "error" | "disconnected" | "completed";
  startTime: number | null;
  duration: number | null;
  remainingTime: number | null;
  elapsed: number;
}

// Pipeline turn state
export interface TurnState {
  active: boolean;
  turnStartTs: number | null;
  sttStartTs: number | null;
  sttEndTs: number | null;
  agentTriggerTs: number | null;
  agentStartTs: number | null;
  agentEndTs: number | null;
  ttsStartTs: number | null;
  ttsEndTs: number | null;
  interruptTs: number | null;
  transcript: string;
  response: string;
}

// Latency statistics
export interface LatencyStats {
  turns: number;
  stt: number[];
  agent: number[];
  tts: number[];
  total: number[];
}

// Activity feed item
export interface ActivityItem {
  id: string;
  type: "stt" | "agent" | "tts" | "tool";
  label: string;
  text: string;
  args?: Record<string, unknown>;
  timestamp: Date;
}

// Console log entry
export interface LogEntry {
  id: string;
  message: string;
  timestamp: Date;
}

export interface JobDesc {
  id: string;
  title: string;
  description: string;
}

export interface Resume {
  fileName: string;
  fileBase64: string;
}

export interface EvaluationData {
    score: string;
    evaluation: {
        requirement_match: {
            must_have_requirements: Record<string, any>;
            good_to_have_requirements: Record<string, any>;
            additional_screening_criteria: any;
        };
        qualitative_assessment: Record<string, any>;
        final_recommendation: string;
        summary_of_key_factors: string[];
    };
}