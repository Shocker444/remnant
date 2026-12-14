<script lang="ts">
  import { session, formattedTime } from "../stores";

  let changelogstate = $state(false);
  console.log(formattedTime);

  function showchangelog() {
    changelogstate = true;
  }

  let dialogref = $state<HTMLDialogElement>();

  $effect(() => {
    if (changelogstate) {
      dialogref?.showModal();
    } else {
      dialogref?.close();
    }
  });
</script>

<div class="flex items-center justify-between w-full gap-2 sm:gap-4">
  <!-- Brand -->
  <div class="flex items-center gap-2 sm:gap-3">
    <div
      class="w-8 h-8 sm:w-9 sm:h-9 flex items-center justify-center bg-white/10 backdrop-blur-md rounded-lg border border-white/20 shadow-sm shrink-0"
    >
      <span class="text-base sm:text-lg">⚡</span>
    </div>
    <div class="flex flex-col">
      <h1
        class="text-lg sm:text-xl font-bold tracking-tight text-white flex items-center gap-2"
      >
        Remnant
        <span
          class="hidden sm:inline-flex text-[9px] sm:text-[10px] font-mono font-bold text-neutral-400 bg-white/10 px-1.5 py-0.5 rounded border border-white/10"
        >
          REMNANT.v1.1
        </span>
      </h1>
      <p class="hidden md:block text-[10px] text-neutral-400 font-mono tracking-widest uppercase truncate">
        AI Candidate Interviewer Interface
      </p>
    </div>
  </div>

  <!-- Status & Changelog & Logout -->
  <div class="flex items-center gap-2 sm:gap-4 md:gap-6">
    <button
      onclick={showchangelog}
      class="flex items-center justify-center gap-1.5 p-1.5 sm:px-3 sm:py-1.5 rounded-lg border border-white/20 bg-white/5 backdrop-blur-md shadow-[0_4px_12px_rgba(255,255,255,0.02)] hover:bg-white/10 hover:shadow-[0_4px_16px_rgba(255,255,255,0.05)] transition-all text-[10px] font-bold text-white cursor-pointer font-mono"
      aria-label="See what's new"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-linejoin="round"
        class="text-white shrink-0"
      >
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
        <polyline points="14 2 14 8 20 8"></polyline>
        <line x1="16" y1="13" x2="8" y2="13"></line>
        <line x1="16" y1="17" x2="8" y2="17"></line>
        <polyline points="10 9 9 9 8 9"></polyline>
      </svg>
      <span class="hidden md:inline">What's new</span>
    </button>

    <div class="hidden sm:flex flex-col items-end">
      <span class="font-mono text-[10px] sm:text-xs text-neutral-400 font-bold"
        >{$formattedTime}</span
      >
      <span
        class="font-mono text-[9px] sm:text-[10px] text-neutral-500 uppercase tracking-wider font-bold"
      >
        {$session.connected ? "Connected" : "Offline"}
      </span>
    </div>
    
    <div
      class="flex items-center gap-1.5 sm:gap-2 px-2 py-1 sm:px-3 sm:py-1.5 rounded-lg border {$session.connected
        ? 'border-emerald-500/30 bg-emerald-500/10 backdrop-blur-md shadow-sm'
        : 'border-white/20 bg-white/5 backdrop-blur-md shadow-sm'}"
    >
      <span
        class="w-1.5 h-1.5 rounded-full {$session.connected
          ? 'bg-emerald-500'
          : 'bg-zinc-600'}"
      ></span>
      <span
        class="text-[9px] sm:text-[10px] font-bold font-mono {$session.connected
          ? 'text-emerald-400'
          : 'text-neutral-400'}"
      >
        {$session.connected ? "Live" : "Idle"}
      </span>
    </div>

    <!-- Divider -->
    <div class="hidden sm:block w-px h-6 bg-white/10"></div>

    <button onclick={() => window.location.hash = '#/'} class="hidden sm:block text-[10px] font-semibold text-white/50 hover:text-white transition-colors tracking-widest uppercase font-mono">
        LOGOUT
    </button>
  </div>
</div>

<dialog
  bind:this={dialogref}
  onclose={() => (changelogstate = false)}
  class="w-full max-w-3xl p-0 bg-transparent m-auto backdrop:bg-black/60 backdrop:backdrop-blur-sm"
>
  <div
    class="bg-black/90 backdrop-blur-2xl border border-white/20 shadow-2xl rounded-2xl overflow-hidden text-left"
  >
    <!-- Header -->
    <div
      class="px-6 py-4 border-b border-white/10 flex items-center justify-between bg-white/5"
    >
      <div>
        <h3 class="text-xl font-bold text-white flex items-center gap-2">
          Changelog
        </h3>
        <p class="text-sm text-neutral-400 mt-1">Here's what's new in Remnant:</p>
      </div>
      <form method="dialog">
        <button
          aria-label="Close changelog"
          class="text-neutral-400 hover:text-white transition-colors cursor-pointer rounded-md hover:bg-white/10 p-1"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            ><line x1="18" y1="6" x2="6" y2="18"></line><line
              x1="6"
              y1="6"
              x2="18"
              y2="18"
            ></line></svg
          >
        </button>
      </form>
    </div>

    <!-- Body -->
    <div class="px-8 py-6 max-h-[70vh] overflow-y-auto space-y-8">
      <!-- Features -->
      <section>
        <h4 class="text-white font-bold text-lg mb-4 flex items-center gap-2">
          Features (New Additions)
        </h4>
        <ul
          class="space-y-3 text-sm text-neutral-400 list-disc list-outside ml-6 marker:text-white"
        >
          <li>
            <strong class="text-white">Resume Integration:</strong> Added resume
            upload functionality and integrated resume-based personalization into
            the interview prompt.
          </li>
          <li>
            <strong class="text-white">Interactive Sessions:</strong> New interactive
            voice sessions with dynamic job description inputs.
          </li>
          <li>
            <strong class="text-white">Svelte Web UI:</strong> New Svelte web
            UI and integrated time management parameters into the agent's pipeline.
          </li>
          <li>
            <strong class="text-white">Feedback & Controls:</strong> New feedback
            section for honest user feedback and a session termination pop-up.
          </li>
        </ul>
      </section>

      <!-- Improvements -->
      <section>
        <h4 class="text-white font-bold text-lg mb-4 flex items-center gap-2">
          Improvements (Refinements & Enhancements)
        </h4>
        <ul
          class="space-y-3 text-sm text-neutral-400 list-disc list-outside ml-6 marker:text-neutral-500"
        >
          <li>
            <strong class="text-white">Conversational Flow:</strong> Overall conversation
            output and turn-taking (using flux) much more optimized and suited for
            more natural pauses.
          </li>
          <li>
            <strong class="text-white">Agent Logic & Prompting:</strong> Improved
            agent response and context awareness.
          </li>
          <li>
            <strong class="text-white">Speech-to-Text:</strong> Updated and improved
            STT (Speech-to-Text) handling.
          </li>
          <li>
            <strong class="text-white">UI/UX:</strong> Updated the user interface
            and improved effective transitions between states.
          </li>
        </ul>
      </section>

      <!-- Fixes -->
      <section>
        <h4 class="text-white font-bold text-lg mb-4 flex items-center gap-2">
          Fixes (Bug Resolutions)
        </h4>
        <ul
          class="space-y-3 text-sm text-neutral-400 list-disc list-outside ml-6 marker:text-emerald-500"
        >
          <li>
            <strong class="text-white">Time Management:</strong> Synchronized
            frontend and backend session timers to fix time management issues.
          </li>
          <li>
            <strong class="text-white">Prompt injection:</strong> Fixed user prompt
            injection. Agent has full control of the conversation.
          </li>
          <li>
            <strong class="text-white">Responsiveness:</strong> Improved overall
            system and UI responsiveness.
          </li>
        </ul>
      </section>
    </div>
  </div>
</dialog>
