<script lang="ts">
    import {
        Controls,
        ActivityFeed,
        Header,
        AudioVisualizer,
        Feedback,
        EvaluationResult,
    } from "./lib/components";
    import { session } from "./lib/stores";
    import { createVoiceSession } from "./lib/websocket";
    import { fade } from 'svelte/transition';

    const voiceSession = createVoiceSession();
    const visualizerState = voiceSession.visualizerStore;
</script>

<div
    in:fade={{ duration: 600 }}
    class="min-h-screen bg-black text-white font-sans selection:bg-white/20 relative overflow-hidden"
>
    <!-- Subtle Background for Glassmorphism -->
    <div class="fixed inset-0 z-0 pointer-events-none">
        <div
            class="absolute top-[10%] right-[10%] w-[600px] h-[600px] bg-[#2b6ed9]/[0.05] rounded-full filter blur-[120px]"
        ></div>
        <div
            class="absolute bottom-[-10%] left-[-10%] w-[500px] h-[500px] bg-blue-500/[0.04] rounded-full filter blur-[120px]"
        ></div>
    </div>

    <!-- Header -->
    <header
        class="border-b border-white/10 bg-black/60 backdrop-blur-2xl sticky top-0 z-50 animate-dropdown-enter"
        style="animation-delay: 500ms;"
    >
        <div class="max-w-[1600px] w-full mx-auto px-4 sm:px-6 md:px-12 py-4">
            <Header />
        </div>
    </header>

    <!-- Main Content -->
    <main
        class="relative z-10 max-w-[1600px] w-full mx-auto px-6 md:px-12 py-6 mt-4"
    >
        {#if $session.status === 'disconnected' || $session.status === 'completed'}
            <div class="animate-dropdown-enter" style="animation-delay: 200ms;">
                <EvaluationResult />
            </div>
        {:else}
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-12 xl:gap-16 items-start">
                <!-- LEFT COLUMN: Setup (4 cols) -->
                <div class="lg:col-span-4 flex flex-col gap-12 lg:sticky lg:top-32 animate-dropdown-enter" style="animation-delay: 750ms;">
                    <!-- Control Panel -->
                    <section class="flex flex-col gap-6">
                        <div>
                            <h2
                                class="text-3xl font-extrabold tracking-tight text-white mb-2"
                            >
                                Interview Setup
                            </h2>
                            <p
                                class="text-sm text-neutral-400 font-medium leading-relaxed"
                            >
                                Configure the parameters for your AI interview session.
                            </p>
                        </div>
                        <Controls
                            onStart={(duration: number) => {
                                voiceSession.start(duration);
                            }}
                            onStop={() => {
                                voiceSession.stop();
                            }}
                        />
                    </section>

                    <hr class="border-white/10" />

                    <!-- Feedback Section -->
                    <section class="flex flex-col gap-6">
                        <div>
                            <h2
                                class="text-xl font-bold tracking-tight text-white mb-1"
                            >
                                Feedback
                            </h2>
                            <p class="text-xs text-neutral-400 font-medium">
                                Help us improve the interviewer.
                            </p>
                        </div>
                        <Feedback />
                    </section>
                </div>

                <!-- RIGHT COLUMN: Live Session (8 cols) -->
                <div class="lg:col-span-8 flex flex-col gap-10 animate-dropdown-enter" style="animation-delay: 350ms;">
                    <!-- Audio Visualizer (Hero Block) -->
                    <div
                        class="relative bg-white/5 backdrop-blur-xl rounded-[2rem] overflow-hidden shadow-2xl h-[250px] md:h-[420px] border border-white/10"
                    >
                        <AudioVisualizer
                            audioContext={$visualizerState.ctx}
                            sourceNode={$visualizerState.node}
                        />
                        <div class="absolute top-5 left-5">
                            <span
                                class="px-3 py-1.5 bg-black/40 backdrop-blur-md border border-white/10 rounded-full text-[10px] font-bold text-white uppercase tracking-widest shadow-sm"
                            >
                                Live Audio
                            </span>
                        </div>
                    </div>

                    <!-- Feed -->
                    <div class="flex flex-col gap-3">
                        <h3
                            class="text-[10px] font-bold uppercase tracking-widest text-neutral-500"
                        >
                            Interaction Log
                        </h3>
                        <div
                            class="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl h-[300px] md:h-[400px] overflow-hidden shadow-2xl"
                        >
                            <ActivityFeed />
                        </div>
                    </div>
                </div>
            </div>
        {/if}
    </main>
</div>
