<script lang="ts">
  import { session, jobDescStore, resumeStore } from "../stores";
  import { get } from "svelte/store";

  let errorMsg = $state("");
  let durationValue = $state(10);
  let durationError = $state("");
  let showConfirmModel = $state(false);
  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

  function handleJdChange(e: Event) {
    const target = e.target as HTMLTextAreaElement;
    jobDescStore.setJobDesc(target.value);
    if (target.value.trim()) {
      errorMsg = "";
    }
  }

  async function handleFileChange(e: Event) {
    const target = e.target as HTMLInputElement;
    const file = target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = () => {
        const base64String = (reader.result as string).split(",")[1];
        resumeStore.setResume(base64String, file.name);
      };
      reader.readAsDataURL(file);
    } else {
      resumeStore.reset();
    }
  }

  interface Props {
    onStart: (duration: number) => void;
    onStop: () => void;
  }

  let { onStart, onStop }: Props = $props();

  let isStarting = $state(false);

  async function handleInitialize() {
    if (isStarting) return;
    isStarting = true;

    if (!$jobDescStore.description.trim()) {
      errorMsg = "Please insert a job description before starting.";
      isStarting = false;
      return;
    }

    if (durationValue < 5) {
      durationError = "Duration cannot be less than 5 minutes.";
      isStarting = false;
      return;
    }
    errorMsg = "";

    try {
      const sessionId = crypto.randomUUID();
      const sessionDate = new Date().toISOString();
      session.setId(sessionId, sessionDate);

      const newsess = get(session);

      
      const response = await fetch(`${API_URL}/interview`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          id: sessionId,
          job_description: $jobDescStore.description,
          duration: durationValue,
          created_at: sessionDate
        }),
      });
      if (!response.ok) throw new Error();
      console.log(newsess)
      onStart(durationValue);
    } catch (error: any){
      errorMsg = error.message || "Failed to start the session";
    } finally {
      isStarting = false;
    }
  }



  function handleConfirm() {
    if ($session.remainingTime && $session.remainingTime > 0) {
      showConfirmModel = true;
    } else {
      onStop();
    }
  }

  // Reference to the native HTML element
  let dialogRef = $state<HTMLDialogElement>();

  // This effect watches the state and tells the browser to
  // move the element into the "Top Layer" via showModal()
  $effect(() => {
    if (showConfirmModel) {
      dialogRef?.showModal();
    } else {
      dialogRef?.close();
    }
  });

  const statusConfig = {
    ready: {
      dot: "bg-cyan-500",
      text: "System Ready",
      textColor: "text-cyan-400",
    },
    connecting: {
      dot: "bg-amber-400 animate-pulse",
      text: "Connecting...",
      textColor: "text-amber-400",
    },
    listening: {
      dot: "bg-red-500 animate-pulse",
      text: "Microphone Active",
      textColor: "text-red-400",
    },
    error: {
      dot: "bg-red-600",
      text: "System Error",
      textColor: "text-red-400",
    },
    disconnected: {
      dot: "bg-zinc-600",
      text: "Disconnected",
      textColor: "text-zinc-500",
    },
    completed: {
      dot: "bg-green-500",
      text: "Completed",
      textColor: "text-green-400",
    }
  };

  let config = $derived(
    statusConfig[$session.status] || statusConfig.disconnected,
  );
</script>

<div class="flex flex-col gap-3">
  <!-- Duration Input -->
  <div class="flex flex-col gap-2">
    <label
      for="duration-input"
      class="text-[10px] font-mono text-neutral-400 uppercase font-bold"
      >Session Duration (Minutes)</label
    >
    <input
      type="number"
      id="duration-input"
      class="w-full p-2.5 bg-white/5 backdrop-blur-md border border-white/10 shadow-inner rounded-xl text-xs text-white focus:outline-none focus:border-white/40 focus:ring-1 focus:ring-white/40 transition-all disabled:opacity-50 disabled:cursor-not-allowed font-mono"
      placeholder="e.g., 10"
      bind:value={durationValue}
      min="5"
      max="60"
      disabled={$session.connected}
    />
    {#if durationValue}
      <span class="text-[10px] text-red-400 font-mono">{durationError}</span>
    {/if}
  </div>

  <!-- Job Description Input -->
  <div class="flex flex-col gap-2">
    <label for="jd-input" class="text-[10px] font-mono text-neutral-400 uppercase font-bold"
      >Target Job Description</label
    >
    <textarea
      id="jd-input"
      class="w-full h-24 p-2.5 bg-white/5 backdrop-blur-md border {errorMsg
        ? 'border-red-500/50'
        : 'border-white/10'} shadow-inner rounded-xl text-xs text-white resize-none focus:outline-none focus:border-white/40 focus:ring-1 focus:ring-white/40 transition-all disabled:opacity-50 disabled:cursor-not-allowed placeholder:text-neutral-600 font-mono"
      placeholder="Paste the job description here..."
      value={$jobDescStore.description}
      oninput={handleJdChange}
      disabled={$session.connected}
    ></textarea>
    {#if errorMsg}
      <span class="text-[10px] text-red-400 font-mono">{errorMsg}</span>
    {/if}
  </div>

  <!-- Resume File Input -->
  <div class="flex flex-col gap-2">
    <label
      for="resume-input"
      class="text-[10px] font-mono text-neutral-400 uppercase font-bold"
      >Upload Resume for more personalized responses (Optional/PDF)</label
    >
    <div class="flex items-center gap-2">
      <input
        type="file"
        id="resume-input"
        accept="application/pdf"
        onchange={handleFileChange}
        disabled={$session.connected}
        class="w-full text-xs text-neutral-500 font-mono file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border file:border-white/10 file:shadow-sm file:text-xs file:font-bold file:bg-white/10 file:backdrop-blur-md file:text-white hover:file:bg-white/20 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
      />
    </div>
  </div>

  <!-- Buttons -->
  <div class="flex flex-col sm:flex-row gap-3">
    <button
      onclick={handleInitialize}
      disabled={$session.connected}
      class="flex-1 py-3 px-4 text-xs font-bold uppercase tracking-wider bg-white text-black rounded-xl shadow-[0_4px_16px_rgba(255,255,255,0.15)] border border-white/20
             flex items-center justify-center gap-2 transition-all duration-300
             hover:bg-neutral-200 hover:shadow-[0_4px_24px_rgba(255,255,255,0.2)] hover:-translate-y-0.5
             disabled:opacity-20 disabled:cursor-not-allowed disabled:hover:translate-y-0 disabled:bg-neutral-800 disabled:text-neutral-500 disabled:border-transparent disabled:shadow-none"
    >
      <svg
        class="w-3.5 h-3.5"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
      >
        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
        <line x1="12" y1="19" x2="12" y2="23"></line>
        <line x1="8" y1="23" x2="16" y2="23"></line>
      </svg>
      Initialize
    </button>

    <button
      onclick={handleConfirm}
      disabled={!$session.connected}
      class="flex-1 py-2.5 px-4 text-xs font-bold uppercase tracking-wider bg-zinc-800 text-zinc-400 rounded-lg
             border border-zinc-700 transition-all duration-150
             hover:bg-red-950 hover:text-red-400 hover:border-red-900
             disabled:opacity-30 disabled:cursor-not-allowed disabled:hover:bg-zinc-800 disabled:hover:text-zinc-400 disabled:hover:border-zinc-700"
    >
      Terminate
    </button>
  </div>

  <!-- Status Row -->
  <div
    class="flex items-center justify-between py-2.5 px-4 bg-white/5 backdrop-blur-md rounded-xl border border-white/10 shadow-sm"
  >
    <span class="text-[10px] font-mono font-bold text-neutral-400 uppercase">Status</span>
    <div class="flex items-center gap-2">
      <span class="w-1.5 h-1.5 rounded-full {config.dot}"></span>
      <span class="text-xs font-mono {config.textColor}">{config.text}</span>
    </div>
  </div>

  {#if $session.connected}
    <div
      class="py-2.5 px-3 bg-white/5 backdrop-blur-md border border-white/10 rounded-xl text-[10px] font-bold text-neutral-400 text-center font-mono shadow-inner"
    >
      Listening for audio input
    </div>
  {/if}
</div>

<dialog
  bind:this={dialogRef}
  onclose={() => (showConfirmModel = false)}
  class="m-auto w-[90vw] max-w-[400px] p-0 bg-transparent backdrop:bg-black/80 backdrop:backdrop-blur-md rounded-2xl"
>
  <div class="bg-[#111] backdrop-blur-2xl border border-white/20 p-6 shadow-2xl rounded-2xl text-center">
    <h3 class="mt-0 text-lg font-bold text-white mb-2">End Session Early?</h3>
    <p class="text-neutral-400 text-sm mb-6">
      You still have time remaining. Are you sure you want to end the session?
    </p>

    <div class="flex justify-around gap-3">
      <button
        type="button"
        class="flex-1 py-2.5 px-4 rounded-xl border border-white/20 bg-white/5 backdrop-blur-md text-white font-bold shadow-sm transition-all hover:-translate-y-0.5 hover:bg-white/10"
        onclick={() => (showConfirmModel = false)}
      >
        Keep Going
      </button>

      <button
        type="button"
        class="flex-1 py-2.5 px-4 rounded-xl bg-white text-black font-bold shadow-lg transition-all hover:-translate-y-0.5 hover:bg-neutral-200"
        onclick={() => {
          showConfirmModel = false;
          onStop();
        }}
      >
        Yes, End Session
      </button>
    </div>
  </div>
</dialog>
