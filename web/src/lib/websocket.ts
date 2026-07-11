import type { ServerEvent } from "./types";
import {
    session,
    currentTurn,
    latencyStats,
    waterfallData,
    activities,
    logs,
    jobDescStore,
    resumeStore,
    evaluationStore
} from "./stores";

import { createAudioCapture, createAudioPlayback } from "./audio";
import { get, type Writable } from "svelte/store";

export interface VoiceSession {
    start: (durationMins?: number) => Promise<void>;
    stop: () => void;
    visualizerStore: Writable<{ ctx: AudioContext | null; node: GainNode | null }>;
}

export function createVoiceSession(): VoiceSession {
    let ws: WebSocket | null = null;
    let ttsFinishTimeout: ReturnType<typeof setTimeout> | null = null;
    let sessionUnsubscribe: (() => void) | null = null;

    const audioCapture = createAudioCapture()
    const audioPlayback = createAudioPlayback()
    const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

    function handleEvent(event: ServerEvent) {
        const turn = get(currentTurn);
        console.log("Handling event:", event.type);
        switch (event.type) {
            case "stt_chunk":
                if (!turn.active) {
                    const prevTurn = get(currentTurn);
                    if (prevTurn.turnStartTs) {
                        waterfallData.set({ ...prevTurn });
                    }
                    let new_turn = get(currentTurn)
                    console.log("Turn started", new_turn);
                    currentTurn.startTurn(event.timestamp);
                }
                currentTurn.sttStart(event.timestamp);
                currentTurn.sttChunk(event.text);
                break;

            case "stt_output":
                currentTurn.sttEnd(event.timestamp, event.text);
                activities.add("stt", "Transcription", event.text);
                break;

            case "agent_trigger":
                currentTurn.agentTrigger(event.timestamp);
                break;

            case "agent_chunk":
                currentTurn.agentChunk(event.timestamp);
                break;

            case "agent_end":
                currentTurn.agentEnd(event.timestamp, event.text);
                activities.add("agent", "Agent Response", event.text);
                break;

            case "tool_call":
                activities.add(
                    "tool",
                    `Tool called: ${event.tool_name}`,
                    "Called with arguments:",
                    event.args
                );
                logs.log(`Tool call: ${event.tool_name}`);
                break;

            case "tool_return":
                activities.add(
                    "tool",
                    `Tool: ${event.tool_name}`,
                    "Called with arguments:",
                    event.args
                );
                logs.log(`Tool call: ${event.tool_name}`);
                break;

            case "interrupt":
                currentTurn.interrupt(event.timestamp);
                const t = get(currentTurn);
                if (t.interruptTs && t.ttsStartTs) {
                    audioPlayback.stop();
                }
                break;

            case "tts_chunk":
                // console.log("Current turn state:", currentTurnstate);
                currentTurn.ttsChunk(event.timestamp)
                audioPlayback.push(event.audio_data)

                if (ttsFinishTimeout) clearTimeout(ttsFinishTimeout);
                ttsFinishTimeout = setTimeout(async () => {
                    const t = get(currentTurn);
                    console.log(t)
                    if (t.active && t.sttEndTs && t.ttsEndTs) {
                        finishTurn();
                        try {
                            const currentSession = get(session);

                            console.log(currentSession)
                            const response = await fetch(`${API_URL}/interview`,{
                                method: "POST",
                                headers: {
                                    "Content-Type": "application/json",
                                },
                                body: JSON.stringify({
                                    id: currentSession.id,
                                    created_at: currentSession.createdAt,
                                    messages: [{"role": "user", "content": t.transcript},
                                                {"role": "agent", "content": t.response}
                                            ]
                                        }),
                                    });
                            if (!response.ok) throw new Error();
                        } catch (err: any) {
                           let errmsg = err.message || "Failed to save messages";
                           logs.log(`Error: ${errmsg}`);
                        }
                    }
                }, 300);
                break;

        }
    }



    function finishTurn() {
        const turn = get(currentTurn);
        waterfallData.set({ ...turn });
        latencyStats.recordTurn(turn);
        currentTurn.finishTurn();
    }

    async function start(durationMins: number = 10): Promise<void> {

        session.reset();
        currentTurn.reset();
        latencyStats.reset();
        waterfallData.set(null);
        activities.clear();
        logs.clear();
        evaluationStore.resetEvaluationData();

        session.setStatus("connecting");

        try {
            logs.log("Setting up interview...");
            const jobDesc = get(jobDescStore);
            const resume = get(resumeStore);
            const currentSession = get(session);

            const setupResponse = await fetch(`${API_URL}/setup_interview`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    interview_id: currentSession.id,
                    job_description: jobDesc.description || "",
                    resume_base64: resume.fileBase64 || "",
                    duration: durationMins || 10,
                })
            });
            if (!setupResponse.ok) throw new Error("Failed to set up interview");
            logs.log("Interview setup complete.");
        } catch (err) {
            logs.log(`Setup error: ${err instanceof Error ? err.message : "Unknown error"}`);
            session.setStatus("error");
            return;
        }

        // connect websocket
        const wsUrl = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws";
        ws = new WebSocket(wsUrl);

        console.log("WebSocket connecting...", ws);


        ws.binaryType = "arraybuffer";

        console.log(ws.binaryType)

        ws.onopen = async () => {

            try {
                session.connect(durationMins);
                const currentSession = get(session);
                
                if (ws && ws.readyState == WebSocket.OPEN) {
                    ws.send(JSON.stringify({
                        type: "init",
                        interview_id: currentSession.id,
                        time_left: currentSession.remainingTime || 0,
                    }));
                }

                // Subscribe to session updates to send reactive time to the backend
                let lastRemaining = currentSession.remainingTime;
                sessionUnsubscribe = session.subscribe(async ($s) => {
                    if (ws && ws.readyState === WebSocket.OPEN && lastRemaining !== $s.remainingTime) {
                        lastRemaining = $s.remainingTime;
                        if ($s.remainingTime !== null && $s.remainingTime <= 0) {
                            console.log("Time left is 0, stopping session");
                            stop();
                            return;
                        }
                        ws.send(JSON.stringify({
                            type: "time_update",
                            duration: $s.duration || 0,
                            time_left: $s.remainingTime || 0,
                        }));
                    }
                });

                logs.log("Session started.");
                // console.log("WebSocket connected.");
                try {
                    await audioCapture.start((chunk) => {
                        if (ws && ws.readyState == WebSocket.OPEN) {
                            ws.send(chunk);
                        }
                    });
                    logs.log("Audio capture started.");
                } catch (err) {
                    // console.error(err);
                    logs.log(
                        `Error: ${err instanceof Error ? err.message : "Unknown error"}`
                    );
                    session.setStatus("error");
                    stop();
                }
            } catch (err) {
                // console.error(err);
                logs.log(
                    `Error: ${err instanceof Error ? err.message : "Unknown error"}`
                );
                session.setStatus("error");
                stop();
            }
        };

        ws.onmessage = async (event) => {
            // console.log("WebSocket message received:", event);
            const eventData: ServerEvent = JSON.parse(event.data)
            // console.log("Parsed event data:", eventData);
            handleEvent(eventData);
        };

        ws.onclose = () => {
            session.disconnect();
            logs.log("WebSocket disconnected");
            // console.log("websocket closed");
        };

        ws.onerror = () => {
            // console.error(e);
            logs.log("WebSocket error");
            session.setStatus("error");
        };
    }

    function stop(): void {
        logs.log("Session ended");

        if (ttsFinishTimeout) {
            clearTimeout(ttsFinishTimeout);
            ttsFinishTimeout = null;
        }

        audioCapture.stop()
        audioPlayback.stop()

        if (ws) {
            ws.close();
            ws = null;
            // console.log("WebSocket closed");
        }

        if (sessionUnsubscribe) {
            sessionUnsubscribe();
            sessionUnsubscribe = null;
        }

        session.reset();
    }

    return { start, stop, visualizerStore: audioPlayback.visualizerStore }

}
