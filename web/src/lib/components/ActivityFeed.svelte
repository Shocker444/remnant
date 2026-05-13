<script lang="ts">
  import { activities } from "../stores";
  import { formatTime } from "../utils";

  const iconMap: Record<string, string> = {
    stt: "🎤",
    agent: "🤖",
    tts: "🔊",
    tool: "🔧",
  };

  const colorMap: Record<string, { bg: string; label: string }> = {
    stt: { bg: "bg-cyan-500/10 backdrop-blur-md border border-cyan-500/20 shadow-sm", label: "text-cyan-400" },
    agent: { bg: "bg-purple-500/10 backdrop-blur-md border border-purple-500/20 shadow-sm", label: "text-purple-400" },
    tts: { bg: "bg-orange-500/10 backdrop-blur-md border border-orange-500/20 shadow-sm", label: "text-orange-400" },
    tool: { bg: "bg-emerald-500/10 backdrop-blur-md border border-emerald-500/20 shadow-sm", label: "text-emerald-400" },
  };
</script>

<div class="h-full flex flex-col relative w-full">
  <!-- Clear button -->
  {#if $activities.length > 0}
    <button
      onclick={() => activities.clear()}
      class="absolute top-[-35px] right-4 text-[10px] uppercase tracking-wider text-neutral-500 hover:text-red-400 transition-colors z-20 cursor-pointer"
    >
      Clear
    </button>
  {/if}

  <div class="flex-grow overflow-y-auto p-5 space-y-5 w-full">
    {#if $activities.length === 0}
      <div
        class="h-full flex flex-col items-center justify-center text-neutral-600 gap-3 py-20"
      >
        <div class="text-3xl text-neutral-700">⚡</div>
        <div class="text-[10px] font-mono uppercase tracking-widest">
          Awaiting events...
        </div>
      </div>
    {:else}
      {#each $activities as item (item.id)}
        <div class="flex items-start gap-4 animate-slideIn w-full">
          <!-- Timestamp -->
          <div class="hidden sm:block w-12 pt-0.5 text-right flex-shrink-0">
            <span class="font-mono text-[10px] text-neutral-500"
              >{formatTime(item.timestamp)}</span
            >
          </div>

          <!-- Icon -->
          <div
            class="w-8 h-8 rounded-lg flex items-center justify-center text-sm flex-shrink-0 {colorMap[
              item.type
            ]?.bg}"
          >
            {iconMap[item.type] || "📋"}
          </div>

          <!-- Content -->
          <div class="flex-1 min-w-0 pt-0.5">
            <div class="flex items-center gap-2 mb-1">
              <span
                class="text-[10px] font-bold uppercase tracking-wider {colorMap[
                  item.type
                ]?.label}"
              >
                {item.label}
              </span>
              <span class="sm:hidden font-mono text-[9px] text-neutral-500"
                >{formatTime(item.timestamp)}</span
              >
            </div>

            <div
              class="text-sm text-neutral-300 leading-relaxed break-words font-medium"
            >
              {item.text}
            </div>

            {#if item.args}
              <div
                class="mt-2 rounded-xl bg-white/5 backdrop-blur-md border border-white/10 shadow-[0_2px_8px_rgb(0,0,0,0.2)] overflow-hidden max-w-full"
              >
                <div
                  class="px-3 py-1.5 border-b border-white/10 text-[9px] font-mono font-bold text-neutral-400 uppercase"
                >
                  Arguments
                </div>
                <pre
                  class="p-3 font-mono text-[10px] text-emerald-400 overflow-x-auto custom-scrollbar whitespace-pre-wrap break-all">{JSON.stringify(
                    item.args,
                    null,
                    2,
                  )}</pre>
              </div>
            {/if}
          </div>
        </div>
      {/each}
    {/if}
  </div>
</div>

<style>
  @keyframes slideIn {
    from {
      opacity: 0;
      transform: translateY(8px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .animate-slideIn {
    animation: slideIn 0.25s ease-out;
  }

  .custom-scrollbar::-webkit-scrollbar {
    height: 4px;
    background: transparent;
  }
  .custom-scrollbar::-webkit-scrollbar-thumb {
    background: #333;
    border-radius: 2px;
  }
</style>
