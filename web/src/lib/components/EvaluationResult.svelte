<script lang="ts">
  import { evaluationStore, session } from "../stores";
  import { fade, fly, slide } from "svelte/transition";

  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

  // ═══════════ Phase management ═══════════
  // idle = show "Analyze Results" button
  // analyzing = show log animation while API call runs
  // complete = show final results
  type Phase = "idle" | "analyzing" | "complete" | "error";
  let phase = $state<Phase>("idle");
  let errorMessage = $state("");

  // When evaluationStore gets real data, jump to complete
  $effect(() => {
    if (
      $evaluationStore &&
      $evaluationStore.evaluation.final_recommendation
    ) {
      phase = "complete";
    }
  });

  // ═══════════ Analysis log animation ═══════════
  const analysisSteps = [
    { icon: "📡", text: "Retrieving interview transcript..." },
    { icon: "🔍", text: "Parsing candidate responses..." },
    { icon: "📋", text: "Loading job requirements..." },
    { icon: "⚙️", text: "Matching technical skills against requirements..." },
    { icon: "🧠", text: "Evaluating experience & qualifications..." },
    { icon: "💬", text: "Analyzing communication patterns..." },
    { icon: "📊", text: "Computing requirement fulfillment score..." },
    { icon: "📝", text: "Generating qualitative assessment..." },
    { icon: "🎯", text: "Formulating final recommendation..." },
    { icon: "✨", text: "Compiling evaluation report..." },
  ];

  let visibleSteps = $state<number>(0);
  let completedSteps = $state<Set<number>>(new Set());
  let analysisComplete = $state(false);
  let stepTimers: ReturnType<typeof setTimeout>[] = [];

  function startLogAnimation() {
    visibleSteps = 0;
    completedSteps = new Set();
    analysisComplete = false;
    stepTimers = [];

    // Stagger log lines appearing
    analysisSteps.forEach((_, i) => {
      const showDelay = i * 800 + 300; // each step appears 800ms apart
      const completeDelay = showDelay + 500 + Math.random() * 400; // completes 500-900ms after appearing

      const showTimer = setTimeout(() => {
        visibleSteps = i + 1;
      }, showDelay);

      const completeTimer = setTimeout(() => {
        completedSteps = new Set([...completedSteps, i]);
      }, completeDelay);

      stepTimers.push(showTimer, completeTimer);
    });
  }

  function stopLogAnimation() {
    stepTimers.forEach(clearTimeout);
    stepTimers = [];
  }

  async function startAnalysis() {
    phase = "analyzing";
    startLogAnimation();

    try {
      const currentSession = $session;
      const res = await fetch(`${API_URL}/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          interview_id: currentSession.id,
        }),
      });

      if (!res.ok) {
        throw new Error("Failed to evaluate interview");
      }

      const data = await res.json();
      console.log("Evaluation Result:", data);

      // Ensure at least most steps are visible before showing results
      const minDelay = Math.max(0, analysisSteps.length * 800 - 500);
      await new Promise((resolve) => setTimeout(resolve, Math.min(minDelay, 3000)));

      // Mark all steps as complete and show the final "done" state
      visibleSteps = analysisSteps.length;
      completedSteps = new Set(analysisSteps.map((_, i) => i));
      analysisComplete = true;

      // Brief pause for the "complete" state to be visible
      await new Promise((resolve) => setTimeout(resolve, 800));

      evaluationStore.setEvaluationData(data);
      session.setStatus("completed");
      // phase will be set to "complete" by the $effect above
    } catch (err: any) {
      stopLogAnimation();
      errorMessage = err.message || "Something went wrong";
      phase = "error";
    }
  }

  // ═══════════ Results display logic (same as before) ═══════════
  let scoreFraction = $derived(
    $evaluationStore?.score ? $evaluationStore.score.split("/") : ["0", "1"],
  );
  let scoreNum = $derived(Number(scoreFraction[0]));
  let scoreTotal = $derived(Number(scoreFraction[1]));
  let scorePercentage = $derived(
    scoreTotal > 0 ? Math.round((scoreNum / scoreTotal) * 100) : 0,
  );

  let verdict = $derived(
    scorePercentage >= 80
      ? { emoji: "🌟", label: "Excellent Match", tone: "warm" }
      : scorePercentage >= 60
        ? { emoji: "👍", label: "Good Fit", tone: "neutral" }
        : scorePercentage >= 40
          ? { emoji: "🤔", label: "Partial Match", tone: "caution" }
          : { emoji: "💭", label: "Needs Review", tone: "cool" },
  );

  let toneColors = $derived({
    warm: {
      bg: "bg-amber-900/20",
      border: "border-amber-700/30",
      accent: "#f59e0b",
      text: "text-amber-200",
      pill: "bg-amber-500/15 text-amber-300 border-amber-500/25",
      bar: "bg-gradient-to-r from-amber-500 to-emerald-400",
    },
    neutral: {
      bg: "bg-teal-900/15",
      border: "border-teal-700/25",
      accent: "#14b8a6",
      text: "text-teal-200",
      pill: "bg-teal-500/15 text-teal-300 border-teal-500/25",
      bar: "bg-gradient-to-r from-teal-400 to-sky-400",
    },
    caution: {
      bg: "bg-orange-900/15",
      border: "border-orange-700/25",
      accent: "#f97316",
      text: "text-orange-200",
      pill: "bg-orange-500/15 text-orange-300 border-orange-500/25",
      bar: "bg-gradient-to-r from-orange-400 to-amber-300",
    },
    cool: {
      bg: "bg-slate-800/30",
      border: "border-slate-600/25",
      accent: "#94a3b8",
      text: "text-slate-300",
      pill: "bg-slate-500/15 text-slate-300 border-slate-500/25",
      bar: "bg-gradient-to-r from-slate-400 to-slate-300",
    },
  });

  let colors = $derived(toneColors[verdict.tone as keyof typeof toneColors]);

  let recStyle = $derived(() => {
    const rec = $evaluationStore?.evaluation?.final_recommendation || "";
    const lower = rec.toLowerCase();
    if (lower.includes("strong hire"))
      return "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
    if (lower.includes("no hire"))
      return "bg-red-500/15 text-red-300 border-red-500/30";
    if (lower.includes("hire"))
      return "bg-sky-500/15 text-sky-300 border-sky-500/30";
    return "bg-neutral-500/15 text-neutral-300 border-neutral-500/30";
  });

  function formatKey(key: string) {
    return key.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());
  }

  function flattenRequirements(
    reqMatch: Record<string, any>,
  ): { label: string; met: boolean | string }[] {
    const items: { label: string; met: boolean | string }[] = [];

    const mustHave = reqMatch?.must_have_requirements || {};
    const goodToHave = reqMatch?.good_to_have_requirements || {};

    function walk(obj: any, prefix: string) {
      if (obj && typeof obj === "object" && !Array.isArray(obj)) {
        for (const [k, v] of Object.entries(obj)) {
          if (typeof v === "boolean") {
            items.push({
              label: `${prefix ? prefix + " — " : ""}${formatKey(k)}`,
              met: v,
            });
          } else if (typeof v === "object" && v !== null) {
            walk(v, prefix ? `${prefix} › ${formatKey(k)}` : formatKey(k));
          } else if (typeof v === "string") {
            items.push({
              label: `${prefix ? prefix + " — " : ""}${formatKey(k)}`,
              met: v,
            });
          }
        }
      }
    }

    walk(mustHave, "Must Have");
    walk(goodToHave, "Nice to Have");

    return items;
  }

  let requirements = $derived(
    $evaluationStore
      ? flattenRequirements($evaluationStore.evaluation.requirement_match)
      : [],
  );

  let showRequirements = $state(true);
  let showQualitative = $state(true);
</script>

<!-- ═══════════════════════════════════════════════════
     PHASE 1: Idle — "Analyze Results" button
     ═══════════════════════════════════════════════════ -->
{#if phase === "idle"}
  <div
    in:fade={{ duration: 500 }}
    class="w-full flex flex-col items-center justify-center gap-8 min-h-[450px] max-w-2xl mx-auto"
  >
    <!-- Session ended illustration -->
    <div class="relative">
      <div class="w-24 h-24 rounded-3xl bg-white/[0.04] border border-white/[0.08] flex items-center justify-center idle-float">
        <span class="text-4xl">🎙️</span>
      </div>
      <!-- Subtle completion ring -->
      <div class="absolute -top-1 -right-1 w-6 h-6 rounded-full bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center">
        <svg class="w-3 h-3 text-emerald-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">
          <polyline points="20 6 9 17 4 12"></polyline>
        </svg>
      </div>
    </div>

    <div class="flex flex-col items-center gap-3 text-center px-6">
      <h2 class="text-2xl md:text-3xl font-bold text-white/90 tracking-tight">
        Interview Complete
      </h2>
      <p class="text-sm text-white/40 font-medium leading-relaxed max-w-md">
        The session has ended. When you're ready, we'll analyze the conversation
        against the job requirements and generate a detailed evaluation.
      </p>
    </div>

    <button
      onclick={startAnalysis}
      class="group relative px-8 py-4 rounded-2xl bg-white/[0.06] border border-white/[0.12] hover:bg-white/[0.1] hover:border-white/[0.2] transition-all duration-300 cursor-pointer active:scale-[0.97]"
    >
      <div class="flex items-center gap-3">
        <svg class="w-5 h-5 text-white/60 group-hover:text-white/90 transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"></path>
          <rect x="9" y="3" width="6" height="4" rx="2"></rect>
          <path d="m9 14 2 2 4-4"></path>
        </svg>
        <span class="text-base font-semibold text-white/80 group-hover:text-white transition-colors">
          Analyze Results
        </span>
      </div>
      <!-- Subtle glow on hover -->
      <div class="absolute inset-0 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
        style="box-shadow: 0 0 30px rgba(255, 255, 255, 0.04)"
      ></div>
    </button>
  </div>

<!-- ═══════════════════════════════════════════════════
     PHASE 2: Analyzing — animated log viewer
     ═══════════════════════════════════════════════════ -->
{:else if phase === "analyzing"}
  <div
    in:fade={{ duration: 400 }}
    class="w-full max-w-2xl mx-auto flex flex-col gap-5"
  >
    <!-- Header -->
    <div
      in:fly={{ y: 15, duration: 500, delay: 100 }}
      class="flex items-center gap-4 px-1"
    >
      <div class="w-10 h-10 rounded-xl bg-white/[0.04] border border-white/[0.08] flex items-center justify-center">
        {#if analysisComplete}
          <svg class="w-5 h-5 text-emerald-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
            <polyline points="20 6 9 17 4 12"></polyline>
          </svg>
        {:else}
          <div class="w-4 h-4 border-2 border-white/20 border-t-white/60 rounded-full log-spinner"></div>
        {/if}
      </div>
      <div class="flex flex-col gap-0.5">
        <h2 class="text-lg font-bold text-white/85 tracking-tight">
          {analysisComplete ? "Analysis Complete" : "Analyzing Interview..."}
        </h2>
        <p class="text-xs text-white/35 font-medium">
          {analysisComplete ? "Preparing your results" : "This may take a moment"}
        </p>
      </div>
    </div>

    <!-- Log container — terminal-inspired -->
    <div
      in:fly={{ y: 20, duration: 500, delay: 200 }}
      class="rounded-2xl border border-white/[0.07] bg-[#0a0a0c] overflow-hidden"
    >
      <!-- Terminal title bar -->
      <div class="flex items-center gap-2 px-5 py-3 border-b border-white/[0.05] bg-white/[0.02]">
        <span class="w-2.5 h-2.5 rounded-full bg-red-500/40"></span>
        <span class="w-2.5 h-2.5 rounded-full bg-amber-500/40"></span>
        <span class="w-2.5 h-2.5 rounded-full bg-emerald-500/40"></span>
        <span class="text-[10px] text-white/20 font-mono ml-2 tracking-wider">evaluation_engine</span>
      </div>

      <!-- Log lines -->
      <div class="p-5 flex flex-col gap-0.5 font-mono text-[13px] min-h-[320px]">
        {#each analysisSteps as step, i}
          {#if i < visibleSteps}
            <div
              in:fly={{ x: -10, duration: 300 }}
              class="flex items-center gap-3 py-1.5 px-2 rounded-lg transition-colors duration-300 {!completedSteps.has(i) ? 'bg-white/[0.02]' : ''}"
            >
              <!-- Status indicator -->
              <span class="w-5 flex-shrink-0 flex justify-center">
                {#if completedSteps.has(i)}
                  <svg
                    in:fade={{ duration: 200 }}
                    class="w-3.5 h-3.5 text-emerald-400/70"
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"
                  >
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                {:else}
                  <div class="w-1.5 h-1.5 rounded-full bg-amber-400/60 step-pulse"></div>
                {/if}
              </span>

              <!-- Icon & text -->
              <span class="text-sm leading-none">{step.icon}</span>
              <span
                class="transition-colors duration-500 {completedSteps.has(i) ? 'text-white/50' : 'text-white/70'}"
              >
                {step.text}
              </span>

              <!-- Done label -->
              {#if completedSteps.has(i)}
                <span
                  in:fade={{ duration: 200 }}
                  class="ml-auto text-[10px] text-emerald-500/50 font-semibold tracking-wider"
                >done</span>
              {/if}
            </div>
          {/if}
        {/each}

        <!-- Cursor blink when not complete -->
        {#if !analysisComplete}
          <div class="flex items-center gap-2 py-1.5 px-2 mt-1">
            <span class="w-5"></span>
            <span class="w-2 h-4 bg-white/30 cursor-blink"></span>
          </div>
        {:else}
          <!-- Final success line -->
          <div
            in:fly={{ y: 5, duration: 300 }}
            class="flex items-center gap-3 py-2.5 px-2 mt-3 rounded-xl bg-emerald-500/[0.06] border border-emerald-500/10"
          >
            <span class="w-5 flex-shrink-0 flex justify-center">
              <span class="text-sm">✨</span>
            </span>
            <span class="text-emerald-300/80 font-semibold">
              Evaluation complete — loading results...
            </span>
          </div>
        {/if}
      </div>
    </div>
  </div>

<!-- ═══════════════════════════════════════════════════
     PHASE: Error
     ═══════════════════════════════════════════════════ -->
{:else if phase === "error"}
  <div
    in:fade={{ duration: 400 }}
    class="w-full flex flex-col items-center justify-center gap-6 min-h-[350px] max-w-lg mx-auto text-center"
  >
    <div class="w-16 h-16 rounded-2xl bg-red-500/10 border border-red-500/20 flex items-center justify-center">
      <span class="text-2xl">⚠️</span>
    </div>
    <div class="flex flex-col gap-2">
      <h3 class="text-lg font-bold text-white/80">Analysis Failed</h3>
      <p class="text-sm text-white/40 leading-relaxed">{errorMessage}</p>
    </div>
    <button
      onclick={() => { phase = "idle"; errorMessage = ""; }}
      class="px-6 py-3 rounded-xl bg-white/[0.06] border border-white/[0.1] hover:bg-white/[0.1] transition-all text-sm font-semibold text-white/70 hover:text-white cursor-pointer"
    >
      Try Again
    </button>
  </div>

<!-- ═══════════════════════════════════════════════════
     PHASE 3: Complete — full results display
     ═══════════════════════════════════════════════════ -->
{:else if phase === "complete"}
  <div
    in:fade={{ duration: 500, delay: 150 }}
    class="w-full flex flex-col gap-5 max-w-4xl mx-auto pb-12"
  >
    <!-- ═══════════ Hero: Personal & Warm ═══════════ -->
    <div
      in:fly={{ y: 20, duration: 600, delay: 200 }}
      class={`relative rounded-3xl p-8 md:p-10 ${colors.bg} border ${colors.border} overflow-hidden`}
    >
      <!-- Soft organic shapes, not neon glows -->
      <div
        class="absolute top-0 right-0 w-72 h-72 rounded-full opacity-30 blur-[80px] pointer-events-none"
        style="background: {colors.accent};"
      ></div>
      <div
        class="absolute bottom-0 left-0 w-48 h-48 rounded-full opacity-15 blur-[60px] pointer-events-none"
        style="background: {colors.accent};"
      ></div>

      <div class="relative z-10 flex flex-col gap-6">
        <!-- Greeting -->
        <div class="flex flex-col gap-2">
          <span class="text-3xl leading-none">{verdict.emoji}</span>
          <h1
            class="text-2xl md:text-3xl font-bold text-white/95 tracking-tight leading-snug"
          >
            Here's how things look.
          </h1>
          <p class="text-sm text-white/50 font-medium leading-relaxed max-w-lg">
            We've reviewed the candidate's profile against the job requirements.
            Below is a breakdown of the match.
          </p>
        </div>

        <!-- Score & Recommendation Row -->
        <div class="flex flex-wrap items-end gap-6">
          <!-- Score block — human-friendly fraction -->
          <div class="flex flex-col gap-1.5">
            <span
              class="text-[10px] uppercase tracking-[0.15em] text-white/35 font-semibold"
              >Match Score</span
            >
            <div class="flex items-baseline gap-2">
              <span
                class="text-5xl font-extrabold text-white tabular-nums tracking-tighter"
                >{scoreNum}</span
              >
              <span class="text-lg text-white/30 font-medium"
                >/ {scoreTotal}</span
              >
            </div>
            <!-- Progress bar — feels tactile -->
            <div class="w-48 h-2 rounded-full bg-white/5 overflow-hidden mt-1">
              <div
                class={`h-full rounded-full ${colors.bar} transition-all duration-1000 ease-out`}
                style="width: {scorePercentage}%"
              ></div>
            </div>
          </div>

          <!-- Verdict pill -->
          <div class="flex flex-col gap-1.5">
            <span
              class="text-[10px] uppercase tracking-[0.15em] text-white/35 font-semibold"
              >Verdict</span
            >
            <span
              class={`inline-flex items-center px-4 py-2 rounded-xl border text-sm font-semibold ${recStyle()}`}
            >
              {$evaluationStore.evaluation.final_recommendation || "Pending"}
            </span>
          </div>

          <!-- Quick label -->
          <div class="flex flex-col gap-1.5">
            <span
              class="text-[10px] uppercase tracking-[0.15em] text-white/35 font-semibold"
              >Impression</span
            >
            <span class={`text-sm font-semibold ${colors.text}`}
              >{verdict.label}</span
            >
          </div>
        </div>
      </div>
    </div>

    <!-- ═══════════ Requirements Checklist ═══════════ -->
    {#if requirements.length > 0}
      <div
        in:fly={{ y: 20, duration: 600, delay: 350 }}
        class="rounded-2xl border border-white/[0.07] bg-white/[0.025] overflow-hidden"
      >
        <!-- Section header — collapsible -->
        <button
          onclick={() => (showRequirements = !showRequirements)}
          class="w-full flex items-center justify-between px-7 py-5 hover:bg-white/[0.02] transition-colors cursor-pointer"
        >
          <div class="flex items-center gap-3">
            <span class="text-base">📋</span>
            <h2 class="text-base font-bold text-white/90 tracking-tight">
              Requirement Checklist
            </h2>
            <span class="text-xs text-white/30 font-medium ml-1">
              {requirements.filter((r) => r.met === true).length} of {requirements.filter(
                (r) => typeof r.met === "boolean",
              ).length} met
            </span>
          </div>
          <svg
            class="w-4 h-4 text-white/30 transition-transform duration-300"
            class:rotate-180={showRequirements}
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
          >
            <polyline points="6 9 12 15 18 9"></polyline>
          </svg>
        </button>

        {#if showRequirements}
          <div transition:slide={{ duration: 300 }} class="px-7 pb-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
              {#each requirements as req, i}
                <div
                  in:fly={{ x: -8, duration: 300, delay: 50 + i * 30 }}
                  class="flex items-start gap-3 py-2.5 px-3 rounded-xl hover:bg-white/[0.025] transition-colors group"
                >
                  {#if typeof req.met === "boolean"}
                    {#if req.met}
                      <span
                        class="w-5 h-5 rounded-lg bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center flex-shrink-0 mt-0.5"
                      >
                        <svg
                          class="w-3 h-3 text-emerald-400"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="3"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        >
                          <polyline points="20 6 9 17 4 12"></polyline>
                        </svg>
                      </span>
                    {:else}
                      <span
                        class="w-5 h-5 rounded-lg bg-red-500/10 border border-red-500/25 flex items-center justify-center flex-shrink-0 mt-0.5"
                      >
                        <svg
                          class="w-3 h-3 text-red-400"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="3"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        >
                          <line x1="18" y1="6" x2="6" y2="18"></line>
                          <line x1="6" y1="6" x2="18" y2="18"></line>
                        </svg>
                      </span>
                    {/if}
                  {:else}
                    <span
                      class="w-5 h-5 rounded-lg bg-sky-500/10 border border-sky-500/25 flex items-center justify-center flex-shrink-0 mt-0.5"
                    >
                      <span class="text-[10px] text-sky-400">ℹ</span>
                    </span>
                  {/if}
                  <div class="flex flex-col gap-0.5 min-w-0">
                    <span
                      class="text-[13px] text-white/75 font-medium leading-snug group-hover:text-white/90 transition-colors"
                    >
                      {req.label}
                    </span>
                    {#if typeof req.met === "string"}
                      <span class="text-[11px] text-white/35 leading-relaxed"
                        >{req.met}</span
                      >
                    {/if}
                  </div>
                </div>
              {/each}
            </div>
          </div>
        {/if}
      </div>
    {/if}

    <!-- ═══════════ Key Factors — the "Why" ═══════════ -->
    {#if ($evaluationStore.evaluation.summary_of_key_factors || []).length > 0}
      <div
        in:fly={{ y: 20, duration: 600, delay: 450 }}
        class="rounded-2xl border border-white/[0.07] bg-white/[0.025] p-7"
      >
        <div class="flex items-center gap-3 mb-5">
          <span class="text-base">💡</span>
          <h2 class="text-base font-bold text-white/90 tracking-tight">
            Key Takeaways
          </h2>
        </div>

        <div class="flex flex-col gap-3">
          {#each $evaluationStore.evaluation.summary_of_key_factors as factor, i}
            <div
              in:fly={{ x: -10, duration: 400, delay: 100 + i * 60 }}
              class="flex items-start gap-3.5 group"
            >
              <span
                class="text-white/15 text-sm font-mono mt-0.5 select-none tabular-nums w-5 text-right flex-shrink-0"
                >{i + 1}</span
              >
              <p
                class="text-[13px] text-white/60 leading-relaxed font-medium group-hover:text-white/80 transition-colors"
              >
                {factor}
              </p>
            </div>
          {/each}
        </div>
      </div>
    {/if}

    <!-- ═══════════ Qualitative Assessment ═══════════ -->
    {#if Object.keys($evaluationStore.evaluation.qualitative_assessment || {}).length > 0}
      <div
        in:fly={{ y: 20, duration: 600, delay: 550 }}
        class="rounded-2xl border border-white/[0.07] bg-white/[0.025] overflow-hidden"
      >
        <button
          onclick={() => (showQualitative = !showQualitative)}
          class="w-full flex items-center justify-between px-7 py-5 hover:bg-white/[0.02] transition-colors cursor-pointer"
        >
          <div class="flex items-center gap-3">
            <span class="text-base">📝</span>
            <h2 class="text-base font-bold text-white/90 tracking-tight">
              Detailed Notes
            </h2>
          </div>
          <svg
            class="w-4 h-4 text-white/30 transition-transform duration-300"
            class:rotate-180={showQualitative}
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
          >
            <polyline points="6 9 12 15 18 9"></polyline>
          </svg>
        </button>

        {#if showQualitative}
          <div transition:slide={{ duration: 300 }} class="px-7 pb-7">
            <div class="flex flex-col gap-5">
              {#each Object.entries($evaluationStore.evaluation.qualitative_assessment) as [key, val], i}
                <div
                  in:fly={{ y: 10, duration: 400, delay: 80 + i * 50 }}
                  class="flex flex-col gap-2"
                >
                  <span
                    class="text-[11px] font-bold text-white/30 uppercase tracking-[0.12em]"
                  >
                    {formatKey(key)}
                  </span>
                  <div
                    class="text-[13px] text-white/55 leading-relaxed font-medium pl-0.5"
                  >
                    {#if typeof val === "object" && val !== null}
                      {#if Array.isArray(val)}
                        <ul class="list-disc list-inside flex flex-col gap-1">
                          {#each val as item}
                            <li>
                              {typeof item === "string"
                                ? item
                                : JSON.stringify(item)}
                            </li>
                          {/each}
                        </ul>
                      {:else}
                        {#each Object.entries(val) as [subKey, subVal]}
                          <div
                            class="py-1.5 border-b border-white/[0.04] last:border-0"
                          >
                            <span
                              class="text-white/40 text-[11px] font-semibold"
                              >{formatKey(subKey)}:
                            </span>
                            <span class="text-white/55"
                              >{typeof subVal === "string"
                                ? subVal
                                : JSON.stringify(subVal)}</span
                            >
                          </div>
                        {/each}
                      {/if}
                    {:else}
                      {val}
                    {/if}
                  </div>
                </div>
              {/each}
            </div>
          </div>
        {/if}
      </div>
    {/if}

    <!-- ═══════════ Additional Screening ═══════════ -->
    {#if $evaluationStore.evaluation.requirement_match?.additional_screening_criteria}
      {@const screening =
        $evaluationStore.evaluation.requirement_match
          .additional_screening_criteria}
      {#if (typeof screening === "string" && screening.length > 0) || (typeof screening === "object" && Object.keys(screening).length > 0)}
        <div
          in:fly={{ y: 20, duration: 600, delay: 650 }}
          class="rounded-2xl border border-white/[0.07] bg-white/[0.025] p-7"
        >
          <div class="flex items-center gap-3 mb-4">
            <span class="text-base">🔍</span>
            <h2 class="text-base font-bold text-white/90 tracking-tight">
              Screening Notes
            </h2>
          </div>
          <div class="text-[13px] text-white/50 leading-relaxed font-medium">
            {#if typeof screening === "string"}
              {screening}
            {:else if typeof screening === "object"}
              {#each Object.entries(screening) as [k, v]}
                <div class="flex items-start gap-3 py-1.5">
                  <span class="text-white/30 text-[11px] font-semibold shrink-0"
                    >{formatKey(k)}:</span
                  >
                  <span
                    >{typeof v === "boolean" ? (v ? "✓ Yes" : "✗ No") : v}</span
                  >
                </div>
              {/each}
            {/if}
          </div>
        </div>
      {/if}
    {/if}
  </div>
{/if}

<style>
  /* Idle phase float animation */
  .idle-float {
    animation: idle-float 3s ease-in-out infinite;
  }

  @keyframes idle-float {
    0%,
    100% {
      transform: translateY(0);
    }
    50% {
      transform: translateY(-6px);
    }
  }

  /* Log spinner */
  .log-spinner {
    animation: log-spin 0.8s linear infinite;
  }

  @keyframes log-spin {
    to {
      transform: rotate(360deg);
    }
  }

  /* Step pulse dot */
  .step-pulse {
    animation: step-pulse 1.2s ease-in-out infinite;
  }

  @keyframes step-pulse {
    0%,
    100% {
      opacity: 0.3;
      transform: scale(1);
    }
    50% {
      opacity: 1;
      transform: scale(1.3);
    }
  }

  /* Terminal cursor blink */
  .cursor-blink {
    animation: cursor-blink 1s step-end infinite;
  }

  @keyframes cursor-blink {
    0%,
    100% {
      opacity: 1;
    }
    50% {
      opacity: 0;
    }
  }
</style>
